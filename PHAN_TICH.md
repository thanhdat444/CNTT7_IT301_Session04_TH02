# Phân tích và thiết kế: tiết kiệm tích lũy Techcombank

Quy ước: tiền là số nguyên (đồng); lãi suất lưu bằng điểm cơ bản/năm (`rate_bp`, 6,5% → 650).
Lãi một tháng = `số dư * rate_bp // 120000` (làm tròn xuống), lãi được nhập vào gốc.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu | Lựa chọn (chuỗi `"1"`–`"5"`) | Thực hiện chức năng tương ứng | Ngoài 1–5 (`abc`, `9`, rỗng): `Lỗi: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1. Nhập tiền gửi và lãi suất | Tiền gửi (chuỗi → `int`, 1.000.000–10.000.000.000); lãi suất (chuỗi `"6,5"`/`"6.5"` → `int` điểm cơ bản, 0–20%, tối đa 2 chữ số thập phân) | `Đã lưu: gửi 100.000.000đ, lãi 6.50%/năm.` | Tiền sai: `Lỗi: Số tiền phải là số nguyên từ 1.000.000 đến 10.000.000.000`; lãi sai: `Lỗi: Lãi suất phải từ 0 đến 20 (%/năm), tối đa 2 chữ số thập phân`. Nhập sai thì **giữ nguyên dữ liệu cũ** |
| 2. Số dư sau n tháng | Số tháng (chuỗi → `int`, 1–600) | `Sau 12 tháng: 106.697.178đ` | Chưa nhập chức năng 1: `Chưa nhập tiền gửi và lãi suất (chức năng 1).`; số tháng sai: `Lỗi: Số tháng phải là số nguyên từ 1 đến 600` |
| 3. Số tháng để đạt mục tiêu | Tiền mục tiêu (chuỗi → `int`, cùng kiểm tra như tiền gửi) | `Cần 34 tháng để đạt 120.000.000đ.` | Chưa nhập: như trên; tiền sai: như chức năng 1; **Bẫy 1** lãi tháng = 0: `Lỗi: Số dư không tăng, không bao giờ đạt mục tiêu`; **Bẫy 2** cần > 600 tháng: `Lỗi: Cần hơn 600 tháng để đạt mục tiêu`; **Bẫy 3** mục tiêu ≤ tiền gửi: `Cần 0 tháng để đạt <tiền>.` |
| 4. Bảng số dư cuối mỗi năm | Số năm (chuỗi → `int`, 1–50) | Mỗi năm một dòng: `Năm 1: 106.697.178đ` … | Chưa nhập: như trên; số năm sai: `Lỗi: Số năm phải là số nguyên từ 1 đến 50` |
| 5. Thoát | — | `Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!` rồi kết thúc | Hết dữ liệu nhập (EOF) / Ctrl+C: in lời cảm ơn và thoát êm |

Hàm nghiệp vụ (`tiet_kiem.py`) không gọi `input()`/`print()`: nhận tham số, trả về kết quả hoặc báo `ValueError(thông báo)`.
`main.py` bắt `ValueError` và in `Lỗi: <thông báo>`.

## 2. Luồng chương trình

```
principal = None, rate_bp = None
LẶP:
    in menu; đọc choice
    THỬ:
        choice == "5"            → in lời cảm ơn; DỪNG
        choice ∉ {1,2,3,4}       → in "Lỗi: Lựa chọn không hợp lệ..."; quay lại menu
        choice == "1"            → p = parse_money(nhập); r = parse_rate(nhập)
                                   (cả hai hợp lệ mới gán) principal, rate_bp = p, r; in "Đã lưu: ..."
        principal là None        → in "Chưa nhập tiền gửi và lãi suất (chức năng 1)."; quay lại menu
        choice == "2"            → n = read_count("Số tháng: ", 1, 600, ...)
                                   in "Sau n tháng: " + money(balance_after(principal, rate_bp, n))
        choice == "3"            → t = parse_money(nhập)
                                   k = months_to_reach(principal, rate_bp, t)
                                   in "Cần k tháng để đạt " + money(t) + "."
        choice == "4"            → y = read_count("Số năm: ", 1, 50, ...)
                                   với mỗi (i, số dư) trong yearly_table(...): in "Năm i: <tiền>"
    BẮT ValueError e            → in "Lỗi: " + e; quay lại menu
    BẮT EOFError/Ctrl+C         → in lời cảm ơn; DỪNG
```

`read_count(prompt, low, high, message)`: đọc chuỗi, `strip()`; nếu không phải toàn chữ số
(loại `abc`, `-5`, `3.5`, rỗng) hoặc ngoài `[low, high]` thì `raise ValueError(message)`.

## 3. Ba hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| balance_after(principal, rate_bp, months) | `months <= 0` → trả `principal` | `balance_after(principal + lãi(principal), rate_bp, months - 1)` | Mỗi lần gọi `months` giảm đúng 1, nên sau `months` lần chắc chắn về 0. Lãi bằng 0 không ảnh hưởng: số dư đứng yên nhưng `months` vẫn giảm |
| months_to_reach(principal, rate_bp, target, months=0) | (1) `principal >= target` → trả `months` (Bẫy 3: trả 0 ngay ở lần gọi đầu); (2) lãi tháng `== 0` → `ValueError("Số dư không tăng...")` (Bẫy 1); (3) `months >= 600` → `ValueError("Cần hơn 600 tháng...")` (Bẫy 2) | `months_to_reach(principal + lãi, rate_bp, target, months + 1)` | `months` tăng đúng 1 mỗi lần, có cận trên 600 (cơ sở 3) nên dừng sau tối đa 601 lần gọi **dù số dư tăng nhanh hay chậm**. Nếu lãi bằng 0 thì cơ sở (2) dừng ngay ở lần gọi đầu, không đệ quy lần nào |
| yearly_table(principal, rate_bp, years) | `years <= 0` → trả `[]` | `cuối_năm = balance_after(principal, rate_bp, 12)`; trả `[cuối_năm] + yearly_table(cuối_năm, rate_bp, years - 1)` | `years` giảm đúng 1 mỗi lần, về 0 sau `years` lần. Mỗi lần gọi `balance_after` với 12 tháng — hàm này cũng dừng (xem dòng 1) |

**Vì sao kiểm tra "lãi bằng 0" chỉ cần làm ở tháng hiện tại là đúng?** Số dư không bao giờ giảm,
nên lãi `số dư * rate_bp // 120000` không bao giờ giảm. Nếu lãi tháng này bằng 0 thì số dư
tháng sau giữ nguyên, lãi lại bằng 0, mãi mãi — tức là chắc chắn không đạt mục tiêu (vì ở cơ sở (1)
đã biết số dư < mục tiêu). Ngược lại nếu lãi > 0 thì số dư tăng ít nhất 1 đồng mỗi tháng.
Ví dụ: `months_to_reach(100000, 1, 200000)`: `100000 * 1 // 120000 = 0` → báo lỗi ngay.

Thứ tự các trường hợp cơ sở có chủ ý: kiểm tra "đã đạt" trước, nên mục tiêu ≤ tiền gửi luôn trả 0
kể cả khi lãi suất 0% (Bẫy 3 ưu tiên hơn Bẫy 1).

## 4. Độ sâu đệ quy và giới hạn 600 tháng

**`months_to_reach` cần tối đa 601 tầng gọi.** Lần gọi đầu có `months = 0`, mỗi tầng tăng 1;
tầng có `months = 600` là tầng cuối (hoặc trả về 600, hoặc báo "Cần hơn 600 tháng"),
nên có các tầng `months = 0, 1, …, 600` → 601 tầng. Cộng thêm vài khung của `main()` và module,
tổng vẫn khoảng 605, dưới giới hạn mặc định của Python (`sys.getrecursionlimit()` = 1000).

**Vì sao giới hạn 600 tháng tránh được RecursionError?** Nếu không có cận trên, số tầng gọi
bằng đúng số tháng cần để đạt mục tiêu, và con số này không bị chặn bởi dữ liệu hợp lệ:
ví dụ gửi 1.000.000đ, lãi 0,01%/năm (lãi tháng chỉ 8đ), mục tiêu 10.000.000.000đ cần hàng
triệu tháng → vượt 1000 tầng → `RecursionError` và chương trình dừng. Với cơ sở (3), độ sâu
luôn ≤ 601 bất kể tiền gửi, lãi suất hay mục tiêu là bao nhiêu, nên không bao giờ chạm giới hạn 1000;
trường hợp quá dài được báo thành `ValueError` có thông điệp nghiệp vụ, `main.py` in ra rồi quay lại menu.
(Để so sánh: trường hợp "nhanh nhất" trong miền hợp lệ — 1.000.000đ lên 10.000.000.000đ với lãi 20% — đã cần 558 tháng,
nên 600 là mức vừa đủ cho các mục tiêu thực tế.)

Hai hàm còn lại cũng có độ sâu bị chặn:

- `balance_after`: `months + 1` tầng; menu giới hạn n ≤ 600 → tối đa 601 tầng.
- `yearly_table`: `years + 1` tầng (≤ 51), mỗi tầng gọi thêm `balance_after(..., 12)` sâu 13 tầng →
  tối đa khoảng 64 tầng cùng lúc.
