"""Tests for opinion-dynamics metrics (spec §8.2)."""

import math

import pytest
from src.analytics.metrics import (
    convergence_index,
    max_entropy,
    polarization_index,
    shannon_entropy,
)


class TestConvergenceIndex:
    def test_total_consensus_is_one(self):
        # All agents identical at t => zero variance => IC = 1.
        assert convergence_index([1, 5, 10, 3], [7, 7, 7, 7]) == 1.0

    def test_no_change_is_zero(self):
        v = [1, 5, 10, 3]
        assert convergence_index(v, v) == 0.0

    def test_divergence_from_a_common_start_is_undefined(self):
        assert convergence_index([0.5, 0.5, 0.5], [0.1, 0.9, 0.2]) is None

    def test_common_opinion_kept_is_a_consensus(self):
        assert convergence_index([0.5, 0.5, 0.5], [0.9, 0.9, 0.9]) == 1.0

    def test_camps_moving_apart_is_negative(self):
        assert convergence_index([0.5, -0.5], [0.9, -0.9]) < 0


class TestPolarizationIndex:
    def test_two_equal_convinced_camps_is_the_maximum(self):
        assert polarization_index([0.9] * 6 + [-0.9] * 6) == 1.0
        assert polarization_index([1.0] * 6 + [-1.0] * 6) == 1.0

    def test_single_camp_is_zero_whatever_the_convictions(self):
        assert polarization_index([0.9] * 12) == 0.0
        assert polarization_index([0.1, 0.4, 0.9, 1.0]) == 0.0

    def test_depends_on_the_size_of_the_camps(self):
        # Sarle's bimodality coefficient gave 0.98 for 10 against 2.
        values = [polarization_index([0.9] * (12 - k) + [-0.9] * k) for k in range(7)]
        assert values == sorted(values)
        assert values[2] == pytest.approx(0.556, abs=1e-3)

    def test_weak_convictions_polarize_less(self):
        weak, strong = [0.2] * 6 + [-0.2] * 6, [0.8] * 6 + [-0.8] * 6
        assert polarization_index(weak) < polarization_index(strong) < 1.0

    def test_abstentions_lower_it(self):
        assert polarization_index([0.9] * 4 + [-0.9] * 4 + [0.0] * 4) == pytest.approx(4 / 9)

    def test_empty_round(self):
        assert polarization_index([]) == 0.0


class TestShannonEntropy:
    def test_empty_is_zero(self):
        assert shannon_entropy([]) == 0.0

    def test_all_same_bin_is_zero(self):
        assert shannon_entropy([5, 5, 5, 5]) == 0.0

    def test_uniform_spread_approaches_max(self):
        convictions = list(range(1, 11))  # one per bin
        assert math.isclose(shannon_entropy(convictions), max_entropy(10), rel_tol=1e-9)
