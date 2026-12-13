# Phân tích và thiết kế `RecentlyViewed`

## 1. Input/Output

| Phương thức | Đầu vào | Giá trị trả về và xử lý |
|---|---|---|
| `RecentlyViewed(limit=20)` | `limit` phải là `int` dương | Tạo lịch sử rỗng. Sai kiểu, bằng 0 hoặc âm: `ValueError("Giới hạn phải là số nguyên dương")`. |
| `view(product)` | Mã sản phẩm dạng `str` | Chuẩn hóa bằng `strip().upper()`, ghi mã ở đầu; trả về `None`. Mã rỗng sau chuẩn hóa bị bỏ qua. |
| `items()` | Không có | Trả `list` mã sản phẩm, mới nhất trước; lịch sử rỗng trả `[]`. |
| `set_limit(limit)` | `int` dương | Đổi giới hạn, giữ các mã mới nhất; trả về `None`. Giá trị sai báo đúng `ValueError` và không đổi dữ liệu. |
| `clear()` | Không có | Xóa toàn bộ lịch sử, giữ giới hạn hiện tại; trả về `None`. |

Trong triển khai, đầu vào `view` không phải chuỗi được xem như mã rỗng và bỏ
qua. Trường hợp hợp lệ theo đề là chuỗi mã sản phẩm.

## 2. Thiết kế deque

Quy ước: **bên trái là mới nhất**, bên phải là cũ nhất.

- Sản phẩm mới dùng `appendleft(code)`.
- `deque(maxlen=N)` khi đầy sẽ tự loại phần tử ở bên phải khi thêm bên trái.
- Vì bên phải chính là cũ nhất nên phần tử bị loại đúng là sản phẩm cũ nhất.
- `items()` chuyển deque sang list nên giữ đúng thứ tự mới nhất trước.

Nếu thêm sản phẩm mới bằng `append` trong quy ước này, `maxlen` sẽ loại phía
trái là sản phẩm mới nhất, tức là sai. Đây là lỗi thêm nhầm phía khi dùng
`maxlen`.

## 3. Các bước của `view`

1. Chuẩn hóa mã bằng bỏ khoảng trắng đầu/cuối và đổi thành chữ hoa.
2. Nếu mã rỗng, kết thúc, không làm thay đổi deque.
3. Dùng `remove(code)` để xóa lần xuất hiện cũ nếu có.
4. Dùng `appendleft(code)` để đưa mã lên đầu. Nhờ bước 3, danh sách không có mã trùng.

Với giới hạn 3, lần lượt xem `SP01`, `sp02`, ` SP03 `, `SP04`:

```text
[]
[SP01]
[SP02, SP01]
[SP03, SP02, SP01]
[SP04, SP03, SP02]   # SP01 bị maxlen loại ở bên phải
```

Xem tiếp `SP02`: xóa `SP02` ở vị trí giữa rồi thêm vào trái:

```text
[SP02, SP04, SP03]
```

## 4. Đổi giới hạn

`deque.maxlen` không thể thay đổi sau khi deque được tạo. Vì vậy `set_limit`
kiểm tra giới hạn trước, rồi tạo một deque mới với `maxlen=limit`, lấy tối đa
`limit` phần tử từ đầu deque cũ (phía mới nhất), và gán lại thuộc tính.

Nếu giảm từ 4 xuống 2 với `[D, C, B, A]`, kết quả là `[D, C]`. Nếu tăng giới
hạn, các phần tử hiện có được giữ nguyên; các lượt xem sau có thể làm danh sách
dài thêm tới giới hạn mới. Kiểm tra lỗi diễn ra trước mọi thay đổi nên giới
hạn và dữ liệu vẫn nguyên vẹn khi truyền giá trị sai.

## 5. So sánh chi phí tìm mã và list

`deque.remove(code)` tìm tuần tự từ đầu đến khi gặp mã, nên cần tối đa N phép
so sánh, tức `O(N)`. Với giới hạn 20 và 200.000 lượt xem, mỗi lượt chỉ quét
tối đa 20 phần tử; tổng số phép so sánh bị chặn ở khoảng 4 triệu, phù hợp với
kiểm thử thời gian.

Với `list` và `insert(0, code)`, việc chèn ở đầu phải dịch chuyển toàn bộ phần
tử, tốn `O(N)` mỗi lượt; xóa một phần tử ở giữa cũng tốn `O(N)`. `deque` có
`appendleft`/`popleft` là `O(1)`, chỉ còn bước tìm và xóa mã trùng là `O(N)`.
Vì N nhỏ, giải pháp dùng deque vừa đáp ứng thứ tự vừa giữ bộ nhớ gọn.

## 6. Bộ dữ liệu thử

| # | Đầu vào | Kết quả tính tay | Kết quả chạy thật |
|---:|---|---|---|
| 1 | `RecentlyViewed(3)`; `view("SP01")`, `view("sp02")`, `view(" SP03 ")`, `view("SP04")` | `['SP04', 'SP03', 'SP02']` | `['SP04', 'SP03', 'SP02']` |
| 2 | `RecentlyViewed(3)`; xem `SP01`, `SP02`, `SP03`, rồi `" SP02 "` | `['SP02', 'SP03', 'SP01']`, không trùng | `['SP02', 'SP03', 'SP01']` |
| 3 | `RecentlyViewed(3)`; xem `SP01`, `"   "`, `""` | `['SP01']` | `['SP01']` |
| 4 | `RecentlyViewed(1)`; xem `A`, `B` | `['B']` | `['B']` |
| 5 | Giới hạn 4, xem `A,B,C,D`, giảm còn 2 | `['D', 'C']` | `['D', 'C']` |
| 6 | Sau #5 tăng lên 3, xem `E` | `['E', 'D', 'C']` | `['E', 'D', 'C']` |
| 7 | Tạo/đổi với `0,-1,2.5,"3"` | `ValueError` mỗi lần; dữ liệu cũ nguyên vẹn | `ValueError` mỗi lần; dữ liệu cũ nguyên vẹn |
| 8 | 200.000 lượt xem, giới hạn 20 | Độ dài `20`, mã đầu là `SP24` | Độ dài `20`, mã đầu là `SP24` |

## 7. Độ phức tạp

Gọi N là giới hạn hiện tại:

| Thao tác | Thời gian | Giải thích |
|---|---:|---|
| `view` | `O(N)` | `remove` tìm tuyến tính; thêm ở đầu là `O(1)`. |
| `items` | `O(N)` | Tạo list từ tối đa N phần tử. |
| `set_limit` | `O(min(N, limit))` | Sao chép các mã mới nhất sang deque mới. |

Mỗi cấu trúc lưu tối đa N mã nên bộ nhớ là `O(N)`. Trong bài, N mặc định là
20 và có thể nhỏ, do đó `O(N)` cho bước loại mã trùng là chấp nhận được; đổi
lại việc thêm đầu và tự loại mã cũ của deque là hiệu quả và đúng hướng dữ liệu.
