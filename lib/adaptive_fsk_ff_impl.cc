/* -*- c++ -*- */
/*
 * Copyright 2026 Adaptive FSK contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include "adaptive_fsk_ff_impl.h"
#include <gnuradio/io_signature.h>
#include <array>

namespace gr {
namespace adaptivefsk {

adaptive_fsk_ff::sptr adaptive_fsk_ff::make(const detector_config& config)
{
    return gnuradio::make_block_sptr<adaptive_fsk_ff_impl>(config);
}

adaptive_fsk_ff_impl::adaptive_fsk_ff_impl(const detector_config& config)
    : gr::sync_block("adaptive_fsk_ff",
                     gr::io_signature::make(1, 1, sizeof(float)),
                     gr::io_signature::make(8, 8, sizeof(float))),
      d_detector(config)
{
}

bool adaptive_fsk_ff_impl::start()
{
    d_detector.reset();
    return true;
}

int adaptive_fsk_ff_impl::work(int noutput_items,
                               gr_vector_const_void_star& input_items,
                               gr_vector_void_star& output_items)
{
    const auto* in = static_cast<const float*>(input_items[0]);
    std::array<float*, 8> out{};
    for (std::size_t port = 0; port < out.size(); ++port)
        out[port] = static_cast<float*>(output_items[port]);

    for (int i = 0; i < noutput_items; ++i) {
        d_detector.update(in[i]);
        const auto estimate = d_detector.estimate();
        out[0][i] = static_cast<float>(estimate.signal);
        out[1][i] = static_cast<float>(estimate.mode_probability[0]);
        out[2][i] = static_cast<float>(estimate.mode_probability[1]);
        out[3][i] = static_cast<float>(estimate.mode_probability[2]);
        out[4][i] = static_cast<float>(estimate.state_level);
        out[5][i] = static_cast<float>(estimate.frequency[0]);
        out[6][i] = static_cast<float>(estimate.frequency[1]);
        out[7][i] = in[i];
    }
    return noutput_items;
}

} // namespace adaptivefsk
} // namespace gr
