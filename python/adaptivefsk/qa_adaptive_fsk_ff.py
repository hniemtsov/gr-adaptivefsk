#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright 2026 Adaptive FSK contributors.
#
# SPDX-License-Identifier: GPL-3.0-or-later
#

import os

import gnuradio
from gnuradio import blocks, gr, gr_unittest

# CTest points at the build tree even when a previous install is present.
build_package_dir = os.environ.get("ADAPTIVEFSK_TEST_PACKAGE_DIR")
if build_package_dir:
    gnuradio.__path__.insert(0, build_package_dir)

from gnuradio.adaptivefsk import adaptive_fsk_ff


class TestAdaptiveFskFf(gr_unittest.TestCase):
    def check_passthrough(self, samples):
        graph = gr.top_block()
        source = blocks.vector_source_f(samples, False)
        sink = blocks.vector_sink_f()
        graph.connect(source, adaptive_fsk_ff(), sink)
        graph.run()
        self.assertEqual(tuple(sink.data()), samples)

    def test_known_samples(self):
        self.check_passthrough((0.0, 1.5, -2.25, 3.125, -0.5))

    def test_empty_input(self):
        self.check_passthrough(())


if __name__ == "__main__":
    gr_unittest.run(TestAdaptiveFskFf)
