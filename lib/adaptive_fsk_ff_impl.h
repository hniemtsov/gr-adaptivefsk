/* -*- c++ -*- */
/*
 * Copyright 2026 Adaptive FSK contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_IMPL_H
#define INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_IMPL_H

#include <gnuradio/adaptivefsk/adaptive_fsk_ff.h>

namespace gr {
namespace adaptivefsk {

class adaptive_fsk_ff_impl : public adaptive_fsk_ff
{
public:
    explicit adaptive_fsk_ff_impl(const detector_config& config);

    bool start() override;
    int work(int noutput_items,
             gr_vector_const_void_star& input_items,
             gr_vector_void_star& output_items) override;

private:
    adaptive_fsk_detector d_detector;
};

} // namespace adaptivefsk
} // namespace gr

#endif /* INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_IMPL_H */
