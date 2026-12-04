/*
 * Copyright 2026 Adaptive FSK contributors.
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_DETECTOR_H
#define INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_DETECTOR_H

#include <gnuradio/adaptivefsk/api.h>
#include <array>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace gr {
namespace adaptivefsk {

using matrix2 = std::array<std::array<double, 2>, 2>;

struct detector_config
{
    double sample_rate = 10000.0;
    std::vector<std::vector<double>> transition_matrix = {
        { 1.0 - 1.0 / 90.0, 1.0 / 180.0, 1.0 / 180.0 },
        { 1.0 / 180.0, 1.0 - 1.0 / 90.0, 1.0 / 180.0 },
        { 1.0 / 180.0, 1.0 / 180.0, 1.0 - 1.0 / 90.0 },
    };
    double noise_std = 0.10;
    double initial_f1 = 1320.0;
    double initial_f2 = 2480.0;
    std::vector<std::vector<double>> initial_covariance = {
        { 0.12 * 0.12, 0.0 },
        { 0.0, 0.12 * 0.12 },
    };
    matrix2 frequency_bounds = { { { 500.0, 1950.0 }, { 2050.0, 3800.0 } } };
    int grid_points = 65;
    std::vector<std::int64_t> refine_at = { 270, 540, 1080, 1620 };
};

struct detector_estimate
{
    // Tone 1 (bit 1), tone 2 (bit 0), silence.
    std::array<double, 3> mode_probability{};
    std::array<double, 2> a_mean{};
    matrix2 K{};
    std::array<double, 2> frequency{};
    std::array<double, 2> frequency_std{};
    double signal = 0.0;
    double signal_std = 0.0;
    double state_level = 0.0;
};

/*! Joint frequency-grid and conditional Gaussian filter for real FSK samples. */
class ADAPTIVEFSK_API adaptive_fsk_detector
{
public:
    explicit adaptive_fsk_detector(detector_config config = {});

    void reset();
    void update(double observation);
    detector_estimate estimate() const;
    const matrix2& frequency_bounds() const { return d_bounds; }

private:
    struct gaussian_state
    {
        std::array<double, 2> mean;
        // Symmetric covariance stored as P00, P01, P11.
        std::array<double, 3> covariance;
    };

    struct observation_update
    {
        gaussian_state state;
        double log_likelihood;
    };

    struct hypothesis
    {
        std::array<double, 2> frequency;
        std::array<double, 2> a;
        std::array<gaussian_state, 2> tone;
        std::array<double, 3> log_alpha;
        double log_weight;
    };

    inline static constexpr gaussian_state reset_prior{ { 0.5, -0.5 },
                                                        { 1.0, 0.0, 1.0 } };

    observation_update observe(const gaussian_state& prior, double observation) const;
    void initialize_grid(const matrix2& bounds);
    void update_grid(double observation);
    void normalize_weights();
    matrix2 proposed_refined_bounds() const;

    detector_config d_config;
    double d_noise_variance = 0.0;
    std::array<std::array<double, 3>, 3> d_log_transition{};
    std::array<double, 2> d_a0{};
    matrix2 d_prior_cholesky{};
    matrix2 d_bounds{};
    std::array<std::vector<double>, 2> d_axes;
    std::vector<hypothesis> d_grid;
    std::vector<double> d_observations;
    std::int64_t d_samples_processed = 0;
};

} // namespace adaptivefsk
} // namespace gr

#endif /* INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_DETECTOR_H */
