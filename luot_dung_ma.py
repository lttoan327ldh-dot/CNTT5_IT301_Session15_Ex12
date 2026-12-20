"""Sổ lượt dùng mã khuyến mãi Xanh SM: mỗi mã có số lượt tối đa, mỗi khách chỉ dùng một mã một lần."""


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, chữ in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        # mã -> số lượt còn lại (dict: tra và cập nhật O(1) trung bình)
        self._left = {}
        # tập các cặp (khách, mã) đã dùng (set + tuple hashable: kiểm tra "đã dùng chưa" O(1) trung bình,
        # không phải duyệt danh sách khách như khi dùng list)
        self._used = set()

    def add_code(self, code, max_uses):
        """Thêm mã với số lượt tối đa; trả dòng thông báo."""
        code = normalize(code)
        if code in self._left:  # kiểm tra trước: thêm lại mã đã có không được ghi đè số lượt
            return "Mã đã tồn tại: " + code
        if max_uses < 1:
            return "Số lượt không hợp lệ: " + str(max_uses)
        self._left[code] = max_uses
        return "Đã thêm mã %s (%d lượt)" % (code, max_uses)

    def use(self, customer, code):
        """Khách dùng mã; trả dòng thông báo. Chỉ trừ lượt khi áp dụng thành công."""
        customer = normalize(customer)
        code = normalize(code)
        # Thứ tự kiểm tra theo đặc tả: tồn tại -> đã dùng -> hết lượt.
        # Mọi nhánh từ chối đều return trước khi sửa dữ liệu.
        if code not in self._left:
            return "Mã không tồn tại: " + code
        pair = (customer, code)
        if pair in self._used:  # O(1) trung bình nhờ băm tuple
            return "%s đã dùng mã %s" % (customer, code)
        if self._left[code] <= 0:
            return "Mã %s đã hết lượt" % code
        # Thành công: trừ lượt VÀ ghi nhận khách đã dùng, luôn đi cùng nhau.
        self._left[code] -= 1
        self._used.add(pair)
        return "Áp dụng %s cho %s (còn %d lượt)" % (code, customer, self._left[code])

    def remaining(self, code):
        """Số lượt còn lại của mã; mã không có thì trả -1."""
        return self._left.get(normalize(code), -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code("xanh50 ", 5))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001", " xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH003", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))
