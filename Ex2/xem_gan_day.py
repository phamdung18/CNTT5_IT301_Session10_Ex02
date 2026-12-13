"""Lưu các sản phẩm khách vừa xem, mới nhất được đặt ở đầu deque."""

from collections import deque
from itertools import islice
import sys


class RecentlyViewed:
    def __init__(self, limit=20):
        self._validate_limit(limit)
        self._limit = limit
        # Bên trái là mới nhất; maxlen sẽ loại phần tử bên phải (cũ nhất).
        self._items = deque(maxlen=limit)

    @staticmethod
    def _validate_limit(limit):
        if type(limit) is not int or limit <= 0:
            raise ValueError("Giới hạn phải là số nguyên dương")

    @staticmethod
    def _normalize(product):
        if not isinstance(product, str):
            return ""
        return product.strip().upper()

    def view(self, product):
        """Ghi nhận một lượt xem; mã rỗng hoặc chỉ có khoảng trắng bị bỏ qua."""
        code = self._normalize(product)
        if not code:
            return

        # remove duyệt tối đa N phần tử; N nhỏ nên mỗi lượt vẫn rất nhanh.
        # Nếu đã có mã, xóa bản cũ rồi đưa một bản duy nhất lên đầu.
        try:
            self._items.remove(code)
        except ValueError:
            pass
        self._items.appendleft(code)

    def items(self):
        """Trả về danh sách mã, mới nhất trước."""
        return list(self._items)

    def set_limit(self, limit):
        """Đổi giới hạn và giữ lại các mã mới nhất có thể giữ."""
        self._validate_limit(limit)

        # deque không cho đổi maxlen; tạo deque mới từ phía mới nhất.
        kept = islice(self._items, limit)
        self._items = deque(kept, maxlen=limit)
        self._limit = limit

    def clear(self):
        """Xóa toàn bộ lịch sử xem, giữ nguyên giới hạn hiện tại."""
        self._items.clear()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    recently_viewed = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        recently_viewed.view(product)
        print(f"Xem {product!r:<9} -> {recently_viewed.items()}")

    recently_viewed.set_limit(2)
    print("Giới hạn 2:", recently_viewed.items())
    recently_viewed.set_limit(5)
    recently_viewed.view("SP09")
    print("Giới hạn 5, xem SP09:", recently_viewed.items())
