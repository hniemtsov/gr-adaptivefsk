/* -*- c++ -*- */
/*
 * Copyright 2026 Adaptive FSK contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include "adaptive_fsk_ff_impl.h"
#include <gnuradio/io_signature.h>
#include <algorithm>

namespace gr {
namespace adaptivefsk {

adaptive_fsk_ff::sptr adaptive_fsk_ff::make()
{
    return gnuradio::make_block_sptr<adaptive_fsk_ff_impl>();
}

adaptive_fsk_ff_impl::adaptive_fsk_ff_impl()
    : gr::sync_block("adaptive_fsk_ff",
                     gr::io_signature::make(1, 1, sizeof(float)),
                     gr::io_signature::make(1, 1, sizeof(float)))
{
}

int adaptive_fsk_ff_impl::work(int noutput_items,
                               gr_vector_const_void_star& input_items,
                               gr_vector_void_star& output_items)
{
    const auto* in = static_cast<const float*>(input_items[0]);
    auto* out = static_cast<float*>(output_items[0]);
    std::copy_n(in, noutput_items, out);
    return noutput_items;
}

} // namespace adaptivefsk
} // namespace gr
