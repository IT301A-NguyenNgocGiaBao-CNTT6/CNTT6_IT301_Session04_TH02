"""Chương trình menu dòng lệnh tiết kiệm tích lũy Techcombank. Chạy: python main.py"""
from tiet_kiem import (
    MAX_MONTHS,
    money,
    parse_money,
    parse_rate,
    balance_after,
    months_to_reach,
    yearly_table,
)

MAX_YEARS = 50
NOT_INITIALIZED = "Chưa nhập tiền gửi và lãi suất (chức năng 1)."


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== TECHCOMBANK - TIẾT KIỆM TÍCH LŨY =====")
    print("1. Nhập tiền gửi và lãi suất")
    print("2. Số dư sau n tháng")
    print("3. Số tháng để đạt mục tiêu")
    print("4. Bảng số dư cuối mỗi năm")
    print("5. Thoát")


def read_count(prompt, low, high, message):
    """Đọc một số nguyên từ low đến high; sai báo ValueError(message)."""
    text = input(prompt).strip()
    if not (text.isascii() and text.isdigit()):
        raise ValueError(message)
    value = int(text)
    if not (low <= value <= high):
        raise ValueError(message)
    return value


def set_account():
    """Chức năng 1: nhập tiền gửi và lãi suất hợp lệ, trả về (principal, rate_bp) hoặc None nếu lỗi."""
    try:
        principal = parse_money(input("Tiền gửi (đồng): "))
        rate_bp = parse_rate(input("Lãi suất (%/năm): "))
    except ValueError as error:
        print(f"Lỗi: {error}")
        return None
    print(f"Đã lưu: gửi {money(principal)}, lãi {rate_bp / 100:.2f}%/năm.")
    return principal, rate_bp


def show_balance(principal, rate_bp):
    """Chức năng 2: hỏi số tháng (1-600) và in số dư sau n tháng."""
    try:
        months = read_count(
            "Số tháng: ",
            1,
            MAX_MONTHS,
            f"Số tháng phải là số nguyên từ 1 đến {MAX_MONTHS}",
        )
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Sau {months} tháng: {money(balance_after(principal, rate_bp, months))}")


def show_months_to_reach(principal, rate_bp):
    """Chức năng 3: hỏi số tiền mục tiêu và in số tháng cần để đạt mục tiêu."""
    try:
        target = parse_money(input("Số tiền mục tiêu (đồng): "))
        months = months_to_reach(principal, rate_bp, target)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Cần {months} tháng để đạt {money(target)}.")


def show_yearly_table(principal, rate_bp):
    """Chức năng 4: hỏi số năm (1-50) và in số dư cuối mỗi năm."""
    try:
        years = read_count(
            "Số năm: ",
            1,
            MAX_YEARS,
            f"Số năm phải là số nguyên từ 1 đến {MAX_YEARS}",
        )
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    balances = yearly_table(principal, rate_bp, years)
    for year_index, amount in enumerate(balances, start=1):
        print(f"Năm {year_index}: {money(amount)}")


def main():
    """Vòng lặp menu. Chức năng 2-4 cần nhập thông tin ở chức năng 1 trước."""
    principal = None
    rate_bp = None
    actions = {
        "2": show_balance,
        "3": show_months_to_reach,
        "4": show_yearly_table,
    }
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "5":
            print("Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!")
            break
        if choice == "1":
            saved = set_account()
            if saved is not None:
                principal, rate_bp = saved
            continue
        action = actions.get(choice)
        if action is None:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
            continue
        if principal is None:
            print(NOT_INITIALIZED)
            continue
        action(principal, rate_bp)


if __name__ == "__main__":
    main()
