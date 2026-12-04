#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright 2026 Adaptive FSK contributors.
#
# SPDX-License-Identifier: GPL-3.0-or-later
#

from dataclasses import replace
import importlib.util
import os
from pathlib import Path
import sys
from unittest.mock import patch

import gnuradio
from gnuradio import blocks, gr, gr_unittest
import numpy as np
from scipy.special import logsumexp

# CTest points at the build tree even when a previous install is present.
build_package_dir = os.environ.get("ADAPTIVEFSK_TEST_PACKAGE_DIR")
if build_package_dir:
    gnuradio.__path__.insert(0, build_package_dir)

from gnuradio.adaptivefsk import adaptive_fsk_detector, adaptive_fsk_ff, detector_config


def load_reference():
    path = Path(os.environ.get(
        "ADAPTIVEFSK_REFERENCE_PY", Path.home() / "dev/pyimp/2fsk/adaptive_fsk.py"
    ))
    if not path.is_file():
        raise FileNotFoundError(f"Set ADAPTIVEFSK_REFERENCE_PY to the Python reference. Missing {path}")
    spec = importlib.util.spec_from_file_location("adaptive_fsk_reference", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    with patch.object(sys, "dont_write_bytecode", True):
        spec.loader.exec_module(module)
    return module


def make_observations(reference, sample_rate=10_000, frequencies=(1200, 2600), noise_std=0.1):
    simulation = reference.generate_signal(
        fs=sample_rate, frequencies=frequencies, segments=6,
    )
    noise = np.random.default_rng(20261129).standard_normal(len(simulation["clean"]))
    # Both implementations receive exactly the same single-precision values.
    return (simulation["clean"] + noise_std * noise).astype(np.float32)


def run_reference_with_matrices(reference, samples, config, noise_std, transition, covariance):
    class ConfiguredBank(reference.AdaptiveFSK):
        def __init__(self, config, noise_std, bounds=None):
            super().__init__(config, noise_std, bounds)
            # The Python constructor only exposes a dwell and isotropic prior.
            # Supply the full matrices before the reference's first update.
            self.pi = np.asarray(transition)
            with np.errstate(divide="ignore"):
                self.log_pi = np.log(self.pi)
            self.K0 = np.asarray(covariance)
            delta = self.a - self.a0
            solved = np.linalg.solve(self.K0, delta.T).T
            log_prior = -0.5 * np.sum(delta * solved, axis=1)
            quadrature = []
            for axis in self.frequency_axes:
                weights = 4 * np.pi / config.sample_rate * np.sin(
                    2 * np.pi * axis / config.sample_rate
                ) * (axis[1] - axis[0])
                weights[[0, -1]] *= 0.5
                quadrature.append(weights)
            log_prior += np.log(np.outer(*quadrature).ravel())
            self.log_weights = log_prior - logsumexp(log_prior)

    with patch.object(reference, "AdaptiveFSK", ConfiguredBank):
        return reference.run_filter(samples, config, noise_std)


class TestAdaptiveFskFf(gr_unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = load_reference()

    def make_flowgraph(self, samples, config=None):
        graph = gr.top_block()
        source = blocks.vector_source_f(list(samples), False)
        detector = adaptive_fsk_ff() if config is None else adaptive_fsk_ff(config)
        sinks = [blocks.vector_sink_f() for _ in range(8)]
        graph.connect(source, detector)
        for port, sink in enumerate(sinks):
            graph.connect((detector, port), sink)
        return graph, source, detector, sinks

    def run_detector(self, samples, config=None, chunk_size=256):
        graph, _, detector, sinks = self.make_flowgraph(samples, config)
        detector.set_max_noutput_items(chunk_size)
        graph.run()
        return [np.asarray(sink.data(), dtype=np.float32) for sink in sinks]

    def assert_outputs(self, actual, expected, samples):
        self.assertEqual([len(stream) for stream in actual], [len(samples)] * 8)
        np.testing.assert_allclose(
            actual[:4],
            [expected["signal"], *expected["mode_probability"].T],
            rtol=5e-7, atol=2e-7,
        )
        levels = np.array([1, -1, 0])
        np.testing.assert_array_equal(actual[4], levels[np.argmax(expected["mode_probability"], axis=1)])
        np.testing.assert_allclose(actual[5:7], expected["frequency"].T, rtol=0, atol=5e-4)
        np.testing.assert_array_equal(actual[7], samples)
        np.testing.assert_allclose(np.sum(actual[1:4], axis=0), 1, rtol=0, atol=2e-7)
        self.assertTrue(np.all(actual[5] < actual[6]))

    def assert_internal_estimates(self, actual, expected):
        for key in ("a_mean", "K", "mode_probability", "signal", "signal_std", "frequency", "frequency_std"):
            with self.subTest(estimate=key):
                np.testing.assert_allclose(getattr(actual, key), expected[key], rtol=2e-9, atol=2e-10)

    def test_known_samples(self):
        samples = make_observations(self.reference)
        actual = self.run_detector(samples)
        expected = self.reference.run_filter(samples, self.reference.Config(), 0.10)
        self.assert_outputs(actual, expected, samples)
        self.assertEqual(set(actual[4]), {-1.0, 0.0, 1.0})
        self.assertTrue(expected["refinements"], "The test must exercise grid replay")

    def test_custom_config_and_chunk_sizes(self):
        rate, noise_std = 8000, 0.18
        bounds = ((300, 1500), (1600, 3700))
        transition = ((0.83, 0.05, 0.12), (0.12, 0.78, 0.10), (0.09, 0.06, 0.85))
        covariance = ((0.016, -0.003), (-0.003, 0.011))
        python_config = replace(
            self.reference.Config(), sample_rate=rate, frequency_bounds=bounds,
            initial_frequencies=(1050, 2150), grid_points=21, refine_at=(),
        )
        config = detector_config(
            sample_rate=rate, frequency_bounds=bounds, initial_f1=1050, initial_f2=2150,
            noise_std=noise_std, transition_matrix=transition, initial_covariance=covariance,
            grid_points=21, refine_at=(),
        )
        samples = make_observations(self.reference, rate, (1000, 2300), noise_std)
        expected = run_reference_with_matrices(
            self.reference, samples, python_config, noise_std, transition, covariance,
        )
        one_at_a_time = self.run_detector(samples, config, chunk_size=1)
        self.assert_outputs(one_at_a_time, expected, samples)
        np.testing.assert_array_equal(
            one_at_a_time, self.run_detector(samples, config, chunk_size=111),
        )

        detector = adaptive_fsk_detector(config)
        self.assert_internal_estimates(detector.estimate(), expected["initial"])
        for i, sample in enumerate(samples):
            detector.update(float(sample))
            if i in (0, 54, 150, len(samples) - 1):
                self.assert_internal_estimates(
                    detector.estimate(), {key: expected[key][i] for key in expected["initial"]},
                )

    def test_refinement_and_reset(self):
        python_config = replace(self.reference.Config(), grid_points=33, refine_at=(180,))
        config = detector_config(grid_points=33, refine_at=[180])
        samples = make_observations(self.reference)[:220]
        expected = self.reference.run_filter(samples, python_config, 0.10)
        self.assertTrue(expected["refinements"])

        detector = adaptive_fsk_detector(config)
        for sample in samples:
            detector.update(float(sample))
        self.assert_internal_estimates(
            detector.estimate(), {key: expected[key][-1] for key in expected["initial"]},
        )
        np.testing.assert_allclose(
            detector.frequency_bounds, expected["refinements"][-1]["new_bounds"],
            rtol=0, atol=1e-9,
        )
        detector.reset()
        np.testing.assert_array_equal(detector.frequency_bounds, python_config.frequency_bounds)
        self.assert_internal_estimates(detector.estimate(), expected["initial"])

        graph, source, detector, sinks = self.make_flowgraph(samples, config)
        detector.set_max_noutput_items(23)
        graph.run()
        saved = [sink.data() for sink in sinks]
        self.assert_outputs([np.asarray(stream) for stream in saved], expected, samples)
        source.rewind()
        for sink in sinks:
            sink.reset()
        detector.set_max_noutput_items(13)
        graph.run()
        np.testing.assert_array_equal([sink.data() for sink in sinks], saved)

    def test_impossible_tones(self):
        transition = ((0, 0, 1),) * 3
        samples = np.asarray([0.0, -0.25, 0.5], dtype=np.float32)
        config = detector_config(transition_matrix=transition, grid_points=5)
        actual = self.run_detector(samples, config)
        np.testing.assert_array_equal(actual[:3], np.zeros((3, len(samples))))
        np.testing.assert_array_equal(actual[3], np.ones(len(samples)))
        np.testing.assert_array_equal(actual[4], np.zeros(len(samples)))
        for frequency in actual[5:7]:
            np.testing.assert_array_equal(frequency, np.full_like(frequency, frequency[0]))

    def test_empty_input(self):
        self.assertEqual([len(stream) for stream in self.run_detector(())], [0] * 8)

    def test_invalid_configuration(self):
        matrix_cases = (
            ([], "three rows"),
            ([[1, 0], [0, 1], [0, 0]], "three columns"),
            ([[0.8, 0.1, 0.0]] * 3, "sum to one"),
            ([[1, -0.1, 0.1]] * 3, "in \\[0, 1\\]"),
            ([[1, 0, float("nan")]] * 3, "finite"),
        )
        for matrix, message in matrix_cases:
            with self.subTest(matrix=matrix), self.assertRaisesRegex(ValueError, message):
                adaptive_fsk_ff(detector_config(transition_matrix=matrix))
        cases = (
            ({"sample_rate": 0}, "Sample rate"),
            ({"sample_rate": 7000}, "Frequency bands"),
            ({"initial_f1": 2600}, "initial frequency"),
            ({"frequency_bounds": ((300, 2200), (2100, 3800))}, "ordered and disjoint"),
            ({"noise_std": -0.1}, "standard deviation"),
            ({"noise_std": float("inf")}, "finite variance"),
            ({"initial_covariance": ((1,), (0, 1))}, "2x2"),
            ({"initial_covariance": ((1, 0), (0.1, 1))}, "symmetric positive definite"),
            ({"initial_covariance": ((1, 1), (1, 1))}, "symmetric positive definite"),
            ({"grid_points": 4}, "five points"),
            ({"refine_at": (0,)}, "positive"),
        )
        for parameters, message in cases:
            with self.subTest(parameters=parameters), self.assertRaisesRegex(ValueError, message):
                adaptive_fsk_ff(detector_config(**parameters))
        detector = adaptive_fsk_detector()
        with self.assertRaisesRegex(ValueError, "Observation must be finite"):
            detector.update(float("nan"))


if __name__ == "__main__":
    gr_unittest.run(TestAdaptiveFskFf)
