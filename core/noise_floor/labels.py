"""Review labels based on the observed outcome counts."""

import numpy as np


def review_label(occurrence_counts, pick_index) -> str:
    """Label a pick, or return not_tested for too few occurrences or a tie."""
    counts = np.asarray(occurrence_counts)
    if counts.sum() < 2:
        return "not_tested"
    mode = counts.max()
    if np.count_nonzero(counts == mode) != 1:
        return "not_tested"
    return "consistent" if int(np.argmax(counts)) == pick_index else "inconsistent"