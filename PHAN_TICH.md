# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Input / Output

Mọi chuỗi (`customer`, `code`) đều được `normalize` (bỏ khoảng trắng hai đầu, in hoa) trước khi dùng, nên `kh001` = `KH001`, ` xanh50` = `XANH50`.

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_code` | `code`: `str`; `max_uses`: `int` | `str`: `Đã thêm mã XANH50 (2 lượt)` | Bẫy 4: mã đã có (kể cả viết khác kiểu như `" xanh50"`) → `Mã đã tồn tại: XANH50`, **không** ghi đè số lượt. Số lượt < 1 → `Số lượt không hợp lệ: 0`, không tạo mã. |
| `use` | `customer`: `str`; `code`: `str` | `str`: `Áp dụng XANH50 cho KH001 (còn 1 lượt)`; đồng thời trừ 1 lượt và ghi nhận (khách, mã) | Bẫy 1: khách dùng lại cùng mã → `KH001 đã dùng mã XANH50`, không trừ lượt (dùng mã khác vẫn được). Bẫy 2: hết lượt → `Mã XANH50 đã hết lượt`, số lượt không âm. Bẫy 3: `kh001` + `xanh50` cùng khách/mã với `KH001` + `XANH50`. Mã không có → `Mã không tồn tại: TET2026`. Mọi nhánh từ chối không đổi dữ liệu. |
| `remaining` | `code`: `str` | `int`: số lượt còn lại (≥ 0) | Mã không có → `-1` (kể cả khi viết khác kiểu vẫn được chuẩn hóa trước khi tra). Hết lượt → `0`. |

## 2. Chạy tay use của kịch bản

Ba lệnh `add_code` tạo trạng thái ban đầu: `add_code("XANH50", 2)` thêm mã (lượt còn = 2); `add_code("xanh50 ", 5)` báo mã đã tồn tại, giữ nguyên 2; `add_code("SANBAY", 0)` bị từ chối, không tạo mã. Trạng thái: `_left = {XANH50: 2}`, `_used = {}`.

(Đoạn chạy thử trong tệp có **5** lệnh `use`, dù đề nói sáu; mình chạy tay đủ cả 5.)

| Lệnh | Lượt còn lại XANH50 | Các cặp (khách, mã) đã dùng | Thông báo |
|---|---|---|---|
| (sau 3 lệnh add_code) | 2 | { } | |
| `use("KH001", "XANH50")` | 1 | {(KH001, XANH50)} | Áp dụng XANH50 cho KH001 (còn 1 lượt) |
| `use("kh001", " xanh50")` → chuẩn hóa thành (KH001, XANH50), đã có trong tập | 1 (không đổi) | {(KH001, XANH50)} | KH001 đã dùng mã XANH50 |
| `use("KH002", "XANH50")` | 0 | {(KH001, XANH50), (KH002, XANH50)} | Áp dụng XANH50 cho KH002 (còn 0 lượt) |
| `use("KH003", "XANH50")` → chưa dùng nhưng hết lượt | 0 (không đổi) | {(KH001, XANH50), (KH002, XANH50)} | Mã XANH50 đã hết lượt |
| `use("KH003", "TET2026")` → mã không có | 0 (không đổi) | {(KH001, XANH50), (KH002, XANH50)} | Mã không tồn tại: TET2026 |

Cuối cùng `remaining("XANH50")` = 0, `remaining("TET2026")` = -1 → `Còn lại: 0 -1`.

## 3. Thiết kế dữ liệu, khóa tuple

Cần lưu hai thứ:

- `self._left`: **dict** `mã -> số lượt còn lại`. Trả lời "mã còn mấy lượt" (và "mã có tồn tại không") trong O(1) trung bình.
- `self._used`: **set** các cặp `(khách, mã)` đã dùng thành công. Trả lời "khách đã dùng mã này chưa" bằng `(khách, mã) in self._used`, O(1) trung bình, không phải duyệt danh sách khách.

Vì sao cặp `(khách, mã)` là **tuple**: câu hỏi "đã dùng chưa" phụ thuộc vào **cả hai** giá trị: cùng khách dùng mã khác thì vẫn được, nên khóa phải ghép khách với mã. Tuple là kiểu **bất biến, hashable** (băm được nếu các phần tử băm được), nên đặt được vào `set` (hoặc làm khóa dict). `list` là kiểu thay đổi được nên **không băm được** và không dùng được làm phần tử của set. Ghép chuỗi như `"KH001|XANH50"` cũng được nhưng dễ lỗi khi dữ liệu chứa ký tự phân cách; tuple rõ nghĩa hơn.

## 4. Thứ tự kiểm tra

Thứ tự theo đặc tả: **mã tồn tại → khách đã dùng → hết lượt**. Mỗi nhánh từ chối `return` ngay, trước khi sửa dữ liệu.

Thứ tự quyết định thông báo khi một yêu cầu đồng thời thỏa nhiều điều kiện từ chối. Ví dụ: mã `A` có 1 lượt, `KH1` dùng thành công (lượt còn 0). Sau đó `KH1` dùng lại mã `A`:

- Thứ tự đúng (đã dùng → hết lượt): `KH1 đã dùng mã A`.
- Nếu đổi thứ tự (hết lượt → đã dùng): `Mã A đã hết lượt`.

Cùng một yêu cầu nhưng hai thông báo khác nhau. Điều này làm lệch bảng đếm "số yêu cầu bị từ chối theo từng lý do" của nhóm khuyến mãi, và test `test_khach_da_dung_bao_truoc_het_luot` bắt đúng lỗi này. Cũng vì vậy kiểm tra "mã tồn tại" phải đứng đầu: nếu chưa có mã thì `self._left[code]` sẽ lỗi `KeyError`.

## 5. Chi phí nếu dùng list

Giả sử lưu `list` khách đã dùng cho mỗi mã và kiểm tra bằng `customer in danh_sach` (duyệt tuần tự, O(m) với m là độ dài list hiện tại). Với bẫy 5 (100.000 yêu cầu, 80.000 khách, 60.000 lượt):

- 60.000 yêu cầu đầu (khách chưa dùng, list tăng từ 0 đến 60.000, tìm không thấy nên duyệt hết list): khoảng 60.000²/2 ≈ **1,8 tỉ** phép so sánh.
- 20.000 yêu cầu tiếp theo (khách mới, list đã đầy 60.000, vẫn duyệt hết): 20.000 × 60.000 = **1,2 tỉ**.
- 20.000 yêu cầu cuối (khách quay lại, tìm thấy ở vị trí i): khoảng 20.000²/2 = **0,2 tỉ**.

Tổng khoảng **3,2 tỉ phép so sánh** (cỡ n·m, tức bậc hai theo số yêu cầu). Python so sánh chuỗi cỡ vài chục triệu lần mỗi giây, nên phải mất khoảng hàng chục giây (ước tính, không chạy thử), vượt xa giới hạn 2 giây. Dùng set thì mỗi yêu cầu chỉ O(1) trung bình, tổng 100.000 phép tra: xong trong khoảng 0,07 giây khi chạy thật.

## 6. Bộ dữ liệu thử

Kịch bản riêng, ba khách dùng mã `TET` có 2 lượt, xen kẽ một khách dùng lại. Dự đoán trước khi chạy:

| Lệnh | Dự đoán | Kết quả chạy thật |
|---|---|---|
| `use("KH_A", "TET")` | Áp dụng TET cho KH_A (còn 1 lượt) | Áp dụng TET cho KH_A (còn 1 lượt) ✔ |
| `use("KH_B", "TET")` | Áp dụng TET cho KH_B (còn 0 lượt) | Áp dụng TET cho KH_B (còn 0 lượt) ✔ |
| `use("KH_A", "TET")` (dùng lại) | KH_A đã dùng mã TET (đã dùng được kiểm tra trước hết lượt) | KH_A đã dùng mã TET ✔ |
| `use("KH_C", "TET")` | Mã TET đã hết lượt | Mã TET đã hết lượt ✔ |
| `use("KH_B", "TET")` (dùng lại) | KH_B đã dùng mã TET | KH_B đã dùng mã TET ✔ |

Cuối cùng `remaining("TET")` = 0 và tập đã dùng chỉ có (KH_A, TET), (KH_B, TET): lượt từ chối không làm đổi dữ liệu.

Bảng bộ dữ liệu phủ 5 bẫy (kết quả mong đợi tính tay trước; "chạy thật" là kết quả của bài làm):

| # | Bẫy | Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | 1 | `add_code("A",3)`, `add_code("B",3)`; `use("KH1","A")`, `use("KH1","A")`, `use("KH1","B")` | `Áp dụng A cho KH1 (còn 2 lượt)`; `KH1 đã dùng mã A` (A vẫn còn 2); `Áp dụng B cho KH1 (còn 2 lượt)` | Đúng như mong đợi ✔ (remaining A = 2, B = 2) |
| 2 | 2 | `add_code("A",1)`; `use("KH1","A")`, `use("KH2","A")`, `use("KH3","A")` | `Áp dụng A cho KH1 (còn 0 lượt)`; hai lần sau đều `Mã A đã hết lượt`; `remaining("A")` = 0 (không âm) | Đúng như mong đợi ✔ |
| 3 | 3 | `add_code("A",1)`; `use("kh001 "," a")`, rồi `use("KH001","A")` | `Áp dụng A cho KH001 (còn 0 lượt)`; rồi `KH001 đã dùng mã A` | Đúng như mong đợi ✔ |
| 4 | 4 | `add_code("A",2)`, `add_code(" a",9)`, `add_code("B",-3)` | `Đã thêm mã A (2 lượt)`; `Mã đã tồn tại: A` (remaining A vẫn 2); `Số lượt không hợp lệ: -3` (remaining B = -1) | Đúng như mong đợi ✔ |
| 5 | Mã không có | `use("KH1","ZZ")`, `remaining("ZZ")` | `Mã không tồn tại: ZZ`; `-1` | Đúng như mong đợi ✔ |
| 6 | 5 | `add_code("TET",60000)`; 100.000 lần `use("KH%06d" % (i % 80000), "TET")` | Đúng 60.000 lần `Áp dụng`; `remaining("TET")` = 0; kết quả cuối `KH019999 đã dùng mã TET`; xong < 2 giây | 60.000 lần áp dụng, remaining = 0, kết quả cuối `KH019999 đã dùng mã TET`, chạy khoảng 0,07 giây ✔ |

Kịch bản đề cho (`python luot_dung_ma.py`) in đúng 9 dòng như yêu cầu, và `pytest -q` xanh cả 6 test.

Ghi chú về `add_code`: khi mã đã tồn tại thì báo "đã tồn tại" trước, kể cả khi `max_uses` không hợp lệ; chỉ mã chưa có mới kiểm tra số lượt.

## 7. Độ phức tạp

Gọi c là số mã đã thêm, u là số lần áp dụng thành công (u ≤ tổng số lượt tối đa của các mã). Độ dài chuỗi mã/khách được coi là hằng số (`normalize` và băm chuỗi mất O(độ dài chuỗi)).

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `__init__` | O(1): tạo dict và set rỗng | O(1) |
| `add_code` | O(1) trung bình: một lần tra dict (`in`), một lần ghi dict | O(1) mỗi lời gọi (thêm một mục vào `_left`; tổng bộ nhớ của sổ cho mã là O(c)) |
| `use` | O(1) trung bình: tra dict, tra set bằng tuple (băm), trừ lượt, thêm vào set | O(1) mỗi lời gọi; mỗi lần thành công thêm đúng một cặp vào set, nên tổng O(u). Lần từ chối không tốn thêm bộ nhớ |
| `remaining` | O(1) trung bình: `dict.get` | O(1) |
| `normalize` (có sẵn) | O(độ dài chuỗi), coi như O(1) | O(độ dài chuỗi) |

Xử lý n yêu cầu `use` tốn O(n) trung bình (so với O(n·m) nếu dùng list). Tổng bộ nhớ của sổ là O(c + u). Trường hợp xấu nhất lý thuyết của dict/set là O(số phần tử) nếu băm đụng độ hàng loạt, nhưng không xảy ra với dữ liệu thông thường.
