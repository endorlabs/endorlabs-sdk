"""RouteResult collection protocol for relationship accessors."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from endorlabs.core.exceptions import AmbiguousError, RouteNotApplicableError
from endorlabs.operations.routes import RouteResult, unwrap_route_list


@dataclass
class _Row:
    uuid: str


def test_unwrap_route_list() -> None:
    rows = [_Row("a"), _Row("b")]
    result = RouteResult(edge_used="test.edge", values=rows)
    assert unwrap_route_list(result) == rows
    assert unwrap_route_list(RouteResult(edge_used="empty")) == []


def test_route_result_first_prefers_value() -> None:
    row = _Row("value")
    alt = _Row("values0")
    result = RouteResult(edge_used="test.edge", value=row, values=[alt])
    assert result.first() is row
    assert list(result) == [alt]


def test_route_result_single_deprecated_alias_for_first() -> None:
    row = _Row("value")
    result = RouteResult(edge_used="test.edge", value=row)
    with pytest.warns(DeprecationWarning, match="first"):
        assert result.single is row


def test_route_result_exactly_one_unique_value() -> None:
    row = _Row("only")
    result = RouteResult(edge_used="test.edge", value=row)
    assert result.exactly_one() is row


def test_route_result_exactly_one_accepts_value_with_matching_values() -> None:
    """Package-match stitches set value= and values=[same]; treat as singleton."""
    row = _Row("only")
    result = RouteResult(edge_used="test.edge", value=row, values=[row])
    assert result.exactly_one() is row


def test_route_result_exactly_one_rejects_value_with_extra_values() -> None:
    row = _Row("a")
    other = _Row("b")
    result = RouteResult(edge_used="test.edge", value=row, values=[row, other])
    with pytest.raises(AmbiguousError, match="additional distinct"):
        result.exactly_one()


def test_route_result_exactly_one_rejects_multiple() -> None:
    rows = [_Row("a"), _Row("b")]
    result = RouteResult(edge_used="test.edge", values=rows)
    with pytest.raises(AmbiguousError, match="exactly one"):
        result.exactly_one()


def test_route_result_exactly_one_rejects_truncated() -> None:
    result = RouteResult(edge_used="test.edge", values=[_Row("a")], truncated=True)
    with pytest.raises(RouteNotApplicableError, match="truncated"):
        result.exactly_one()


def test_route_result_exactly_one_rejects_max_pages_singleton() -> None:
    """A single visible row under a page budget is not proven unique."""
    from endorlabs.operations.routes import _truncated_when_max_pages

    assert _truncated_when_max_pages(1) is True
    assert _truncated_when_max_pages(None) is False
    result = RouteResult(
        edge_used="test.edge",
        values=[_Row("only")],
        truncated=_truncated_when_max_pages(1),
    )
    with pytest.raises(RouteNotApplicableError, match="truncated"):
        result.exactly_one()


def test_route_result_exactly_one_rejects_warnings() -> None:
    result = RouteResult(
        edge_used="test.edge",
        values=[_Row("a")],
        warnings=["ambiguous package match"],
    )
    with pytest.raises(RouteNotApplicableError, match="warnings"):
        result.exactly_one()


def test_route_result_first_allows_multiple() -> None:
    rows = [_Row("a"), _Row("b")]
    result = RouteResult(edge_used="test.edge", values=rows)
    assert result.first() is rows[0]


def test_route_result_iterates_values() -> None:
    rows = [_Row("a"), _Row("b")]
    result = RouteResult(edge_used="test.edge", values=rows)
    assert list(result) == rows
    assert len(result) == 2
    assert result


def test_route_result_iterates_single_value() -> None:
    row = _Row("only")
    result = RouteResult(edge_used="test.edge", value=row)
    assert list(result) == [row]
    assert len(result) == 1
    assert result


def test_route_result_list_equals_values() -> None:
    rows = [_Row("a"), _Row("b")]
    result = RouteResult(edge_used="test.edge", values=rows)
    assert list(result) == result.values


def test_route_result_empty_is_falsy() -> None:
    result = RouteResult(edge_used="test.edge")
    assert list(result) == []
    assert len(result) == 0
    assert not result
