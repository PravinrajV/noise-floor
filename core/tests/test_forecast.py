import numpy as np
import pytest

from noise_floor.forecast import base_rate, brier, pick, team_forecast


def test_base_rate_laplace_smoothing():
    np.testing.assert_allclose(base_rate([3, 1, 0]), [4 / 7, 2 / 7, 1 / 7])


def test_base_rate_no_observations_is_uniform():
    np.testing.assert_allclose(base_rate([0, 0, 0]), [1 / 3, 1 / 3, 1 / 3])


def test_base_rate_no_classes_is_empty():
    assert base_rate([]).size == 0


def test_team_forecast_uses_base_as_prior():
    np.testing.assert_allclose(team_forecast([2, 1], [0.25, 0.75]), [0.5, 0.5])
    np.testing.assert_allclose(team_forecast([0, 0], [0.25, 0.75]), [0.25, 0.75])


def test_team_forecast_custom_alpha():
    np.testing.assert_allclose(team_forecast([3, 1], [0.25, 0.75], alpha=4), [0.5, 0.5])


@pytest.mark.parametrize("probs, expected", [([0.1, 0.7, 0.2], 1), ([0.4, 0.4, 0.2], 0), ([0.1, 0.4, 0.4], 1)])
def test_pick_is_first_maximum(probs, expected):
    assert pick(probs) == expected


def test_pick_empty_raises():
    with pytest.raises(ValueError):
        pick([])


def test_brier_is_multiclass_sum_of_squares():
    assert brier([0.2, 0.5, 0.3], 1) == pytest.approx(0.38)
    assert brier([0, 1, 0], 1) == 0.0


def test_brier_does_not_modify_probabilities():
    probs = np.array([0.2, 0.5, 0.3])
    brier(probs, 1)
    np.testing.assert_array_equal(probs, [0.2, 0.5, 0.3])