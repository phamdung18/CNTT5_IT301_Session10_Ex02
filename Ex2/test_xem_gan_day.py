import pytest

from xem_gan_day import RecentlyViewed


def test_view_normalizes_and_keeps_newest_first():
    history = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04"):
        history.view(product)
    assert history.items() == ["SP04", "SP03", "SP02"]


def test_view_again_moves_existing_product_to_front_without_duplicate():
    history = RecentlyViewed(3)
    for product in ("SP01", "SP02", "SP03"):
        history.view(product)
    history.view(" sp02 ")
    assert history.items() == ["SP02", "SP03", "SP01"]


def test_blank_product_is_ignored():
    history = RecentlyViewed(3)
    history.view("SP01")
    history.view("   ")
    history.view("")
    assert history.items() == ["SP01"]


def test_limit_one_keeps_only_latest_product():
    history = RecentlyViewed(1)
    history.view("SP01")
    history.view("SP02")
    assert history.items() == ["SP02"]


def test_decreasing_limit_keeps_newest_and_increasing_preserves_items():
    history = RecentlyViewed(4)
    for product in ("A", "B", "C", "D"):
        history.view(product)
    history.set_limit(2)
    assert history.items() == ["D", "C"]
    history.set_limit(3)
    history.view("E")
    assert history.items() == ["E", "D", "C"]


def test_invalid_limits_raise_and_do_not_change_existing_history():
    for invalid in (0, -1, 2.5, "3"):
        with pytest.raises(ValueError, match="Giới hạn phải là số nguyên dương"):
            RecentlyViewed(invalid)

    history = RecentlyViewed(3)
    history.view("A")
    with pytest.raises(ValueError, match="Giới hạn phải là số nguyên dương"):
        history.set_limit(0)
    assert history.items() == ["A"]
    history.view("B")
    assert history.items() == ["B", "A"]


def test_clear_empties_history_and_keeps_current_limit():
    history = RecentlyViewed(2)
    history.view("A")
    history.view("B")
    history.clear()
    history.view("C")
    assert history.items() == ["C"]


def test_many_views_with_small_limit():
    history = RecentlyViewed(20)
    for index in range(200_000):
        history.view(f"SP{index % 25}")
    assert len(history.items()) == 20
    assert history.items()[0] == "SP24"
