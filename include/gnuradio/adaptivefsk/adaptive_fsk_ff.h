/* -*- c++ -*- */
/*
 * Copyright 2026 Adaptive FSK contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_H
#define INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_H

#include <gnuradio/adaptivefsk/adaptive_fsk_detector.h>
#include <gnuradio/adaptivefsk/api.h>
#include <gnuradio/sync_block.h>

namespace gr {
namespace adaptivefsk {

/*!
 * \brief Estimate two-tone FSK state, frequencies, and filtered signal.
 *
 * All eight float outputs are synchronous with the input. In port order:
 * filtered signal, tone 1 probability, tone 2 probability, silence probability,
 * detected level, tone 1 frequency (Hz), tone 2 frequency (Hz), observation.
 * \ingroup adaptivefsk
 */
class ADAPTIVEFSK_API adaptive_fsk_ff : virtual public gr::sync_block
{
public:
    using sptr = std::shared_ptr<adaptive_fsk_ff>;

    /*! \brief Create an instance of the adaptive FSK block. */
    static sptr make(const detector_config& config = {});
};

} // namespace adaptivefsk
} // namespace gr

#endif /* INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_H */
