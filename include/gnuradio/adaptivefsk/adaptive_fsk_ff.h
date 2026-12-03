/* -*- c++ -*- */
/*
 * Copyright 2026 Adaptive FSK contributors.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_H
#define INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_H

#include <gnuradio/adaptivefsk/api.h>
#include <gnuradio/sync_block.h>

namespace gr {
namespace adaptivefsk {

/*!
 * \brief Copy a stream of float samples to the output.
 * \ingroup adaptivefsk
 */
class ADAPTIVEFSK_API adaptive_fsk_ff : virtual public gr::sync_block
{
public:
    using sptr = std::shared_ptr<adaptive_fsk_ff>;

    /*! \brief Create an instance of the adaptive FSK block. */
    static sptr make();
};

} // namespace adaptivefsk
} // namespace gr

#endif /* INCLUDED_ADAPTIVEFSK_ADAPTIVE_FSK_FF_H */
