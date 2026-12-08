import pytest

from noise_floor.labels import review_label


@pytest.mark.parametrize("counts", [[], [0, 0], [1, 0], [1, 1], [2, 2, 1]])
def test_review_label_not_tested(counts):
    assert review_label(counts, 0) == "not_tested"


def test_review_label_consistent_when_pick_is_unique_mode():
    assert review_label([1, 3, 0], 1) == "consistent"


def test_review_label_inconsistent_when_pick_is_not_mode():
    assert review_label([1, 3, 0], 0) == "inconsistent"