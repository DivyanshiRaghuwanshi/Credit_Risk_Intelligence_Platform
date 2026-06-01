from __future__ import annotations

import pytest

from app import _p_value_from_z, ensure_safe_where_clause


def test_p_value_from_z_greater_directionality() -> None:
    low = _p_value_from_z(2.0, "greater")
    high = _p_value_from_z(-2.0, "greater")
    assert low < 0.05
    assert high > 0.90


def test_p_value_from_z_two_sided_symmetry() -> None:
    p1 = _p_value_from_z(1.5, "two-sided")
    p2 = _p_value_from_z(-1.5, "two-sided")
    assert abs(p1 - p2) < 1e-9


def test_where_clause_safety_allows_basic_boolean_logic() -> None:
    ensure_safe_where_clause('"POS_SK_DPD_MAX" >= 30 AND "CC_UTILISATION_MAX" >= 0.95')


@pytest.mark.parametrize(
    "bad_clause",
    [
        '1=1; DROP TABLE "application_train"',
        '"AMT_CREDIT" > 0 UNION SELECT 1',
        'SELECT 1',
        '"X" = 1 -- comment',
    ],
)
def test_where_clause_safety_blocks_unsafe_tokens(bad_clause: str) -> None:
    with pytest.raises(ValueError):
        ensure_safe_where_clause(bad_clause)

