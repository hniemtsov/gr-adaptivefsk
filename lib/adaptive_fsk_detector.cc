/*
 * Copyright 2026 Hennadii Niemtsov.
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

// Equation references are in docs/adaptive_signal_recognition_gaussian_reset.md.

#include <gnuradio/adaptivefsk/adaptive_fsk_detector.h>
#include <algorithm>
#include <cmath>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <utility>

namespace gr {
namespace adaptivefsk {
namespace {

constexpr double pi = 3.14159265358979323846;
constexpr double log_zero = -std::numeric_limits<double>::infinity();

double frequency_to_a(double frequency, double sample_rate)
{
    return 2.0 * std::cos(2.0 * pi * (frequency / sample_rate));
}

double normal_logpdf(double value, double mean, double variance)
{
    const double delta = value - mean;
    return -0.5 * (std::log(2.0 * pi * variance) + delta * delta / variance);
}
// analog of np.logaddexp from numpy
double log_add(double first, double second)
{ 
    const double maximum = std::max(first, second);
    if (maximum == log_zero)
        return log_zero;
    return maximum + std::log1p(std::exp(std::min(first, second) - maximum));
}

double log_sum(const std::array<double, 3>& values)
{
    const double maximum = *std::max_element(values.begin(), values.end());
    if (maximum == log_zero)
        return log_zero;
    double total = 0.0;
    for (const double value : values)
        total += std::exp(value - maximum);
    return maximum + std::log(total);
}

} // namespace

adaptive_fsk_detector::adaptive_fsk_detector(detector_config config)
    : d_config(std::move(config))
{
    if (!std::isfinite(d_config.sample_rate) || d_config.sample_rate <= 0.0)
        throw std::invalid_argument("Sample rate must be positive and finite");
    d_noise_variance = d_config.noise_std * d_config.noise_std;
    if (d_config.noise_std <= 0.0 || d_noise_variance <= 0.0 ||
        !std::isfinite(d_noise_variance))
        throw std::invalid_argument("Noise standard deviation must give a positive, finite variance");
////-Begin:
    const auto& transition = d_config.transition_matrix;
    if (transition.size() != 3)
        throw std::invalid_argument("Transition matrix must have three rows");
    for (std::size_t previous = 0; previous < 3; ++previous) {
        const auto& row = transition[previous];
        if (row.size() != 3)
            throw std::invalid_argument("Transition matrix must have three columns");
        for (std::size_t current = 0; current < 3; ++current) {
            const double probability = row[current];
            if (!std::isfinite(probability) || probability < 0.0 || probability > 1.0)
                throw std::invalid_argument("Transition probabilities must be finite and in [0, 1]");
            d_log_transition[previous][current] =
                probability == 0.0 ? log_zero : std::log(probability);
        }
        if (std::abs(std::accumulate(row.begin(), row.end(), 0.0) - 1.0) > 1e-12)
            throw std::invalid_argument("Each transition matrix row must sum to one");
    }
////-End
    const auto& covariance = d_config.initial_covariance;
    if (covariance.size() != 2 || covariance[0].size() != 2 ||
        covariance[1].size() != 2)
        throw std::invalid_argument("Initial coefficient covariance K must be 2x2");
    for (const auto& row : covariance)
        for (const double value : row)
            if (!std::isfinite(value))
                throw std::invalid_argument("Initial coefficient covariance K must be finite");
    if (covariance[0][1] != covariance[1][0] || covariance[0][0] <= 0.0)
        throw std::invalid_argument("Initial coefficient covariance K must be symmetric positive definite");
    const double l00 = std::sqrt(covariance[0][0]);
    const double l10 = covariance[1][0] / l00;
    const double diagonal = covariance[1][1] - l10 * l10;
    if (diagonal <= 0.0)
        throw std::invalid_argument("Initial coefficient covariance K must be symmetric positive definite");
    d_prior_cholesky = { { { l00, 0.0 }, { l10, std::sqrt(diagonal) } } };

    const std::array<double, 2> initial_frequency{ d_config.initial_f1,
                                                   d_config.initial_f2 };
    for (std::size_t tone = 0; tone < 2; ++tone) {
        const auto [lo, hi] = d_config.frequency_bounds[tone];
        if (!(0.0 < lo && lo < hi && hi < d_config.sample_rate / 2.0))
            throw std::invalid_argument("Frequency bands must lie inside (0, sample rate / 2)");
        const double frequency = initial_frequency[tone];
        if (!(lo < frequency && frequency < hi))
            throw std::invalid_argument("Each initial frequency must lie strictly inside its band");
        d_a0[tone] = frequency_to_a(frequency, d_config.sample_rate);
    }
    if (d_config.frequency_bounds[0][1] >= d_config.frequency_bounds[1][0])
        throw std::invalid_argument("Frequency bands must be ordered and disjoint");

    if (d_config.grid_points < 5)
        throw std::invalid_argument("Grid needs at least five points per axis");
    const auto size = static_cast<std::size_t>(d_config.grid_points);
    if (size > d_grid.max_size() / size)
        throw std::invalid_argument("Frequency grid is too large");
    auto& refine_at = d_config.refine_at;
    if (std::any_of(refine_at.begin(), refine_at.end(), [](auto sample) { return sample < 1; }))
        throw std::invalid_argument("Refinement sample indices must be positive");
    std::sort(refine_at.begin(), refine_at.end());
    reset();
}

void adaptive_fsk_detector::reset()
{
    d_samples_processed = 0;
    d_observations.clear();
    initialize_grid(d_config.frequency_bounds);
}

void adaptive_fsk_detector::initialize_grid(const matrix2& bounds)
{
    d_bounds = bounds;
    const auto size = static_cast<std::size_t>(d_config.grid_points);
    std::array<std::vector<double>, 2> coefficients;
    std::array<std::vector<double>, 2> log_quadrature;
    for (std::size_t tone = 0; tone < 2; ++tone) {
        const auto [lo, hi] = bounds[tone];
        const double step = (hi - lo) / static_cast<double>(size - 1);
        auto& axis = d_axes[tone];
        axis.resize(size);
        coefficients[tone].resize(size);
        log_quadrature[tone].resize(size);
        for (std::size_t i = 0; i < size; ++i) {
            const double frequency = i == size - 1 ? hi : lo + static_cast<double>(i) * step;
            axis[i] = frequency;
            coefficients[tone][i] = frequency_to_a(frequency, d_config.sample_rate);
        }
        // Uniform Hz grid, Gaussian prior in coefficient coordinates.
        const double spacing = axis[1] - axis[0];
        for (std::size_t i = 0; i < size; ++i) {
            const double trapezoid = i == 0 || i == size - 1 ? 0.5 : 1.0;
            const double jacobian = 4.0 * pi / d_config.sample_rate *
                                    std::sin(2.0 * pi * (axis[i] / d_config.sample_rate));
            log_quadrature[tone][i] = std::log(trapezoid * jacobian * spacing);
        }
    }

    const double log_alpha0 = std::log(1.0 / 3.0);
    d_grid.clear();
    d_grid.reserve(size * size);
    for (std::size_t i = 0; i < size; ++i) {
        const double a1 = coefficients[0][i];
        const double z1 = (a1 - d_a0[0]) / d_prior_cholesky[0][0];
        for (std::size_t j = 0; j < size; ++j) {
            const double a2 = coefficients[1][j];
            // Solve L z = a - a0 so z^T z gives the Gaussian quadratic form.
            const double z2 = (a2 - d_a0[1] - d_prior_cholesky[1][0] * z1) /
                              d_prior_cholesky[1][1];
            const double log_prior = -0.5 * (z1 * z1 + z2 * z2);
            d_grid.push_back({ { d_axes[0][i], d_axes[1][j] },
                               { a1, a2 },
                               { reset_prior, reset_prior },
                               { log_alpha0, log_alpha0, log_alpha0 },
                               log_prior + log_quadrature[0][i] + log_quadrature[1][j] });
        }
    }
    normalize_weights();
}

adaptive_fsk_detector::observation_update
adaptive_fsk_detector::observe(const gaussian_state& prior, double observation) const
{
    const auto [m0, m1] = prior.mean;
    const auto [p00, p01, p11] = prior.covariance;  // P-
    const double innovation = observation - m0;     // epsilon from eq. (27)
    const double variance = d_noise_variance + p00; // S=R+HPH' from eq. (27)
    if (variance <= 0.0 || !std::isfinite(variance))
        throw std::runtime_error("Invalid innovation covariance");
    const double k0 = p00 / variance;
    const double k1 = p01 / variance;
    const double h0 = 1.0 - k0;
    // Joseph covariance update with H = (1, 0).
    return { { { m0 + k0 * innovation, m1 + k1 * innovation }, // Z+ from eq. (29)
               { h0 * h0 * p00 + k0 * k0 * d_noise_variance,   // P+
                 h0 * (p01 - k1 * p00) + k0 * k1 * d_noise_variance,
                 p11 - 2.0 * k1 * p01 + k1 * k1 * p00 + k1 * k1 * d_noise_variance } },
             normal_logpdf(observation, m0, variance) }; // ell(a) from eq. (27)
}

void adaptive_fsk_detector::update_grid(double observation)
{
    const auto restart = observe(reset_prior, observation); // ell_New
    const double log_silence = normal_logpdf(observation, 0.0, d_noise_variance);
    for (auto& point : d_grid) {
        std::array<double, 3> log_mass;
        for (std::size_t tone = 0; tone < 2; ++tone) {
            auto& state = point.tone[tone];
            const double a = point.a[tone];
            const auto [m0, m1] = state.mean;
            const auto [p00, p01, p11] = state.covariance;
            const auto continuation = observe( // eq. (23)
                { { a * m0 - m1, m0 }, { a * a * p00 - 2.0 * a * p01 + p11,
                                          a * p00 - p01, p00 } },
                observation); // ell_Cont

            const std::size_t other = 1 - tone;
            const double log_c = point.log_alpha[tone] + d_log_transition[tone][tone] +
                                 continuation.log_likelihood; // eq. (33) 
            const double log_n = log_add(point.log_alpha[other] +
                                             d_log_transition[other][tone],
                                         point.log_alpha[2] + d_log_transition[2][tone]) +
                                 restart.log_likelihood;
            log_mass[tone] = log_add(log_c, log_n); // U(a) from eq. (33)
            if (!std::isfinite(log_mass[tone])) {
                state = reset_prior;
                continue;
            }
            const double bc = std::exp(log_c - log_mass[tone]);
            const double bn = std::exp(log_n - log_mass[tone]);
            const auto& mc = continuation.state.mean;
            const auto& mn = restart.state.mean;
            const double dm0 = mc[0] - mn[0];
            const double dm1 = mc[1] - mn[1];
            const std::array<double, 3> between{ dm0 * dm0, dm0 * dm1, dm1 * dm1 };
            for (std::size_t i = 0; i < state.mean.size(); ++i)
                state.mean[i] = bc * mc[i] + bn * mn[i]; // eq. (35) so it is mean of mixture
            for (std::size_t i = 0; i < state.covariance.size(); ++i)
                state.covariance[i] = bc * continuation.state.covariance[i] +
                                      bn * restart.state.covariance[i] +
                                      (bc * bn) * between[i]; // eq. (35) so it is cov of mixture
        }
        // U_3(a) eq. (33)
        log_mass[2] = log_silence + log_sum({ point.log_alpha[0] + d_log_transition[0][2],
                                            point.log_alpha[1] + d_log_transition[1][2],
                                            point.log_alpha[2] + d_log_transition[2][2] }); 
        const double log_likelihood = log_sum(log_mass); // D(a) eq. (33)
        for (std::size_t mode = 0; mode < 3; ++mode)
            point.log_alpha[mode] = log_mass[mode] - log_likelihood; // eq. (33): U(a)/D(a)
        point.log_weight += log_likelihood; // numerator in eq. (36)
    }
    normalize_weights();
}

void adaptive_fsk_detector::normalize_weights()
{
    double maximum = log_zero;
    for (const auto& point : d_grid)
        maximum = std::max(maximum, point.log_weight);
    if (!std::isfinite(maximum))
        throw std::runtime_error("No finite probability mass on the frequency grid");
    double total = 0.0;
    for (const auto& point : d_grid)
        total += std::exp(point.log_weight - maximum);
    const double normalizer = maximum + std::log(total);
    for (auto& point : d_grid)
        point.log_weight -= normalizer;
}

matrix2 adaptive_fsk_detector::proposed_refined_bounds() const
{
    const auto size = d_axes[0].size();
    std::array<std::vector<double>, 2> marginal{ std::vector<double>(size),
                                                 std::vector<double>(size) };
    for (std::size_t i = 0; i < size; ++i) {
        for (std::size_t j = 0; j < size; ++j) {
            const double weight = std::exp(d_grid[i * size + j].log_weight);
            marginal[0][i] += weight;
            marginal[1][j] += weight;
        }
    }

    matrix2 result = d_bounds;
    constexpr double tail = 1e-6;
    for (std::size_t tone = 0; tone < 2; ++tone) {
        const auto& axis = d_axes[tone];
        auto& cdf = marginal[tone];
        std::partial_sum(cdf.begin(), cdf.end(), cdf.begin());
        const auto quantile = [&](double probability) {
            const auto index = std::lower_bound(cdf.begin(), cdf.end(), probability) - cdf.begin();
            return axis[std::min(static_cast<std::size_t>(index), size - 1)];
        };
        const double step = axis[1] - axis[0];
        const double lo = std::max(d_bounds[tone][0], quantile(tail) - 4.0 * step);
        const double hi = std::min(d_bounds[tone][1], quantile(1.0 - tail) + 4.0 * step);
        const double width = hi - lo;
        if (width < 0.8 * (axis.back() - axis.front()) && width >= 4.0 * step)
            result[tone] = { lo, hi };
    }
    return result;
}

void adaptive_fsk_detector::update(double observation)
{
    if (!std::isfinite(observation))
        throw std::invalid_argument("Observation must be finite");
    update_grid(observation);
    ++d_samples_processed;
    const auto& refine_at = d_config.refine_at;
    if (refine_at.empty() || d_samples_processed > refine_at.back())
        return;

    d_observations.push_back(observation);
    if (std::binary_search(refine_at.begin(), refine_at.end(), d_samples_processed)) {
        const auto bounds = proposed_refined_bounds();
        if (bounds != d_bounds) {
            // Rebuild from the original prior and replay each observation once.
            initialize_grid(bounds);
            for (const double past_observation : d_observations)
                update_grid(past_observation);
        }
    }
    if (d_samples_processed == refine_at.back())
        std::vector<double>().swap(d_observations);
}

detector_estimate adaptive_fsk_detector::estimate() const
{
    detector_estimate result;
    double signal_second = 0.0;
    for (const auto& point : d_grid) {
        const double weight = std::exp(point.log_weight); // W_m(a)
        for (std::size_t tone = 0; tone < 2; ++tone) {
            const double joint_mode = weight * std::exp(point.log_alpha[tone]); // last in eq. (31): W_m(theta, a) = W_m(a)*P(theta|a)
            const double mean = point.tone[tone].mean[0]; // H*Z = m0
            result.mode_probability[tone] += joint_mode;  // eq. (48): eliminates "a" from joint mode to get probability of mode only
            result.a_mean[tone] += weight * point.a[tone]; // used in eq.(50) 
            result.signal += joint_mode * mean;             // eq. (B.3)
            signal_second += joint_mode * (point.tone[tone].covariance[0] + mean * mean); // eq. (B.3)
        }
        result.mode_probability[2] += weight * std::exp(point.log_alpha[2]); // eq. (48), silence
    }

    for (std::size_t tone = 0; tone < 2; ++tone) {
        const double a_half = std::clamp(result.a_mean[tone] / 2.0, -1.0, 1.0);
        result.frequency[tone] = d_config.sample_rate * std::acos(a_half) / (2.0 * pi); //eq. (50)
    }
///--Begin: optional but used in qa scripts to verify    
    std::array<double, 2> frequency_variance{};
    for (const auto& point : d_grid) {
        const double weight = std::exp(point.log_weight);
        const double da1 = point.a[0] - result.a_mean[0];
        const double da2 = point.a[1] - result.a_mean[1];
        result.K[0][0] += (da1 * weight) * da1;
        result.K[0][1] += (da1 * weight) * da2;
        result.K[1][1] += (da2 * weight) * da2;
        for (std::size_t tone = 0; tone < 2; ++tone) {
            const double df = point.frequency[tone] - result.frequency[tone];
            frequency_variance[tone] += weight * (df * df);
        }
    }
    result.K[1][0] = result.K[0][1];
    for (std::size_t tone = 0; tone < 2; ++tone)
        result.frequency_std[tone] = std::sqrt(frequency_variance[tone]);
    result.signal_std = std::sqrt(std::max(0.0, signal_second - result.signal * result.signal));
///--End
    constexpr std::array<double, 3> levels{ 1.0, -1.0, 0.0 };
    const auto& mode = result.mode_probability;
    result.state_level = levels[static_cast<std::size_t>(
        std::max_element(mode.begin(), mode.end()) - mode.begin())];
    return result;
}

} // namespace adaptivefsk
} // namespace gr
