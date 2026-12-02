"""Chương trình menu dòng lệnh tiết kiệm tích lũy Techcombank. Chạy: python main.py"""
from tiet_kiem import money, parse_money, parse_rate, balance_after, months_to_reach, yearly_table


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
    # Chỉ nhận chuỗi toàn chữ số (loại "abc", "-5", "3.5", chuỗi rỗng)
    if not text.isdigit() or not low <= int(text) <= high:
        raise ValueError(message)
    return int(text)


def format_rate(rate_bp):
    """650 điểm cơ bản -> "6.50"."""
    return f"{rate_bp // 100}.{rate_bp % 100:02d}"


def main():
    """Vòng lặp menu. Chức năng 2-4 cần nhập thông tin ở chức năng 1 trước."""
    principal = None  # tiền gửi (đồng); None nghĩa là chưa nhập
    rate_bp = None    # lãi suất (điểm cơ bản/năm)

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()

            if choice == "5":
                print("Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!")
                break

            if choice not in ("1", "2", "3", "4"):
                print("Lỗi: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
                continue

            if choice == "1":
                # Đọc cả hai giá trị trước, chỉ lưu khi cả hai hợp lệ (nhập sai giữ dữ liệu cũ)
                new_principal = parse_money(input("Tiền gửi (đồng): "))
                new_rate = parse_rate(input("Lãi suất (%/năm): "))
                principal, rate_bp = new_principal, new_rate
                print(f"Đã lưu: gửi {money(principal)}, lãi {format_rate(rate_bp)}%/năm.")
                continue

            # Chức năng 2-4 cần dữ liệu từ chức năng 1
            if principal is None:
                print("Chưa nhập tiền gửi và lãi suất (chức năng 1).")
                continue

            if choice == "2":
                months = read_count("Số tháng: ", 1, 600, "Số tháng phải là số nguyên từ 1 đến 600")
                print(f"Sau {months} tháng: {money(balance_after(principal, rate_bp, months))}")
            elif choice == "3":
                target = parse_money(input("Số tiền mục tiêu (đồng): "))
                months = months_to_reach(principal, rate_bp, target)
                print(f"Cần {months} tháng để đạt {money(target)}.")
            else:  # choice == "4"
                years = read_count("Số năm: ", 1, 50, "Số năm phải là số nguyên từ 1 đến 50")
                for year, balance in enumerate(yearly_table(principal, rate_bp, years), start=1):
                    print(f"Năm {year}: {money(balance)}")

        except ValueError as error:
            # Mọi dữ liệu sai đều báo lỗi rồi quay lại menu, không dừng chương trình
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            # Hết dữ liệu nhập hoặc người dùng bấm Ctrl+C: thoát êm
            print()
            print("Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!")
            break


if __name__ == "__main__":
    main()
