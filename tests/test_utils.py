import sys

from django.utils.translation import override
from djmoney.models.fields import MoneyField
from djmoney.money import Money

from unfold.utils import (
    display_for_field,
    display_for_label,
    prettify_json,
    prettify_traceback,
)


def test_display_for_field_money():
    """Test that display_for_field correctly formats MoneyField values."""

    # Test with USD currency
    money_value = Money(100, "USD")
    result = display_for_field(money_value, MoneyField(), empty_value_display="-")
    assert result == "$100.00"

    # Test with EUR currency
    money_value_eur = Money(50, "EUR")
    result_eur = display_for_field(
        money_value_eur, MoneyField(), empty_value_display="-"
    )
    assert result_eur == "€50.00"

    # Test with None value
    result_none = display_for_field(None, MoneyField(), empty_value_display="-")
    assert result_none == "-"

    with override("de"):
        # Test with USD currency
        money_value = Money(100, "USD")
        result = display_for_field(money_value, MoneyField(), empty_value_display="-")
        assert result == "100,00\xa0$"

        # Test with EUR currency
        money_value_eur = Money(50, "EUR")
        result_eur = display_for_field(
            money_value_eur, MoneyField(), empty_value_display="-"
        )
        assert result_eur == "50,00\xa0€"

        # Test with None value
        result_none = display_for_field(None, MoneyField(), empty_value_display="-")
        assert result_none == "-"


def test_utils_prettify_json():
    json_value = {"key": "value"}
    result = prettify_json(json_value, None)
    assert '<div class="highlight">' in result


def test_utils_prettify_json_pygments_not_installed(monkeypatch):
    monkeypatch.setitem(sys.modules, "pygments", None)
    result = prettify_json(None, None)
    assert result is None


def test_utils_prettify_traceback():
    traceback = 'Traceback (most recent call last):\n  File "test_utils.py", line 1, in <module>\n    assert 0\nAssertionError'
    result = prettify_traceback(traceback)
    assert '<div class="highlight">' in result


def test_utils_prettify_traceback_pygments_not_installed(monkeypatch):
    monkeypatch.setitem(sys.modules, "pygments", None)
    result = prettify_traceback(None)
    assert result is None


def test_display_for_label_tuple_preserves_caption():
    label_map = {"active": "success"}

    matched = display_for_label(("active", "Currently active"), "-", label_map)
    assert "Currently active" in matched
    assert "bg-green-100 text-green-700" in matched

    unmatched = display_for_label(("pending", "Awaiting approval"), "-", label_map)
    assert "Awaiting approval" in unmatched
    assert "pending" not in unmatched
    assert "bg-base-500/8 text-base-700" in unmatched


def test_display_for_label_single_element_tuple():
    label_map = {"active": "success"}

    matched = display_for_label(("active",), "-", label_map)
    assert "active" in matched
    assert "bg-green-100 text-green-700" in matched

    unmatched = display_for_label(("pending",), "-", label_map)
    assert "pending" in unmatched
    assert "bg-base-500/8 text-base-700" in unmatched


def test_display_for_label_scalar_value():
    label_map = {"active": "success"}

    matched = display_for_label("active", "-", label_map)
    assert "active" in matched
    assert "bg-green-100 text-green-700" in matched

    unmatched = display_for_label("pending", "-", label_map)
    assert "pending" in unmatched
    assert "bg-base-500/8 text-base-700" in unmatched


def test_display_for_label_multiple_and_empty():
    multiple = display_for_label(["First", "Second"], "-", True)
    assert "First" in multiple
    assert "Second" in multiple
    assert multiple.count("<span") == 2

    multiple_tuple = display_for_label(("Alpha", "Beta"), "-", True)
    assert "Alpha" in multiple_tuple
    assert "Beta" in multiple_tuple
    assert multiple_tuple.count("<span") == 2

    assert display_for_label((), "-", {"active": "success"}).strip() == "-"
    assert display_for_label("", "-", {"active": "success"}).strip() == "-"
    assert display_for_label(None, "-", {"active": "success"}).strip() == "-"
