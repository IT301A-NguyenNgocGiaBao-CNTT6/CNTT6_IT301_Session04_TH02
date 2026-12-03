# Phân tích và thiết kế: tiết kiệm tích lũy Techcombank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Nhập tiền gửi và lãi suất | Tiền gửi (`str` -> `int` trong `[1.000.000, 10.000.000.000]`), lãi suất (`str`, dấu `.` hoặc `,` -> `rate_bp` trong `[0, 2000]`, tối đa 2 chữ số thập phân) | Lưu `principal`, `rate_bp` và in `Đã lưu: gửi <tiền>, lãi <x.xx>%/năm.` (giữ nguyên dữ liệu cũ nếu nhập lỗi) | Bẫy 4 (`ValueError`): `Lỗi: Số tiền phải là số nguyên từ 1.000.000 đến 10.000.000.000`; `Lỗi: Lãi suất phải từ 0 đến 20 (%/năm), tối đa 2 chữ số thập phân` |
| 2. Số dư sau n tháng | `months` (`str` -> `int` trong `[1, 600]`) | `Sau <n> tháng: <tiền>` (với lãi suất `0%` vẫn giữ nguyên gốc) | Chưa nhập chức năng 1: `Chưa nhập tiền gửi và lãi suất (chức năng 1).` Bẫy 4 (`0`, `601`, `abc`, rỗng): `Lỗi: Số tháng phải là số nguyên từ 1 đến 600` |
| 3. Số tháng để đạt mục tiêu | `target` (`str` đọc bằng `parse_money` -> `int` trong `[1.000.000, 10.000.000.000]`) | `Cần <k> tháng để đạt <tiền>.` (Bẫy 3: nếu `target <= principal` thì `k = 0`) | Chưa nhập chức năng 1: `Chưa nhập tiền gửi và lãi suất (chức năng 1).` Bẫy 1 (lãi tháng `= 0`): `Lỗi: Số dư không tăng, không bao giờ đạt mục tiêu`. Bẫy 2 (`> 600` tháng, ví dụ gửi `1.000.000đ` mục tiêu `10.000.000.000đ`): `Lỗi: Cần hơn 600 tháng để đạt mục tiêu`. Bẫy 4 (sai định dạng / ngoài `[1.000.000, 10.000.000.000]`): `Lỗi: Số tiền phải là số nguyên từ 1.000.000 đến 10.000.000.000` |
| 4. Bảng số dư cuối mỗi năm | `years` (`str` -> `int` trong `[1, 50]`) | Lần lượt từng dòng `Năm <i>: <tiền>` từ năm `1` đến năm `years` | Chưa nhập chức năng 1: `Chưa nhập tiền gửi và lãi suất (chức năng 1).` Bẫy 4 (`0`, `51`, `abc`): `Lỗi: Số năm phải là số nguyên từ 1 đến 50` |
| Menu chính | `choice` (`str`, `"1"`–`"5"`) | `1`–`4` chạy chức năng rồi quay lại menu; `5` in `Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!` và thoát | Bẫy 4 (`abc`, `0`, `6`, Enter rỗng): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại |

## 2. Luồng chương trình

```text
1. Khởi tạo principal = None, rate_bp = None
2. Lặp vô hạn:
   a. In menu chính (show_menu)
   b. Đọc choice = input("Chọn chức năng (1-5): ").strip()
   c. Nếu choice == "5":
        In "Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!" và thoát vòng lặp
   d. Nếu choice == "1":
        Gọi set_account(): đọc tiền gửi (parse_money) và lãi suất (parse_rate) trong try/except ValueError:
          - Hợp lệ: cập nhật principal, rate_bp và in "Đã lưu: gửi <tiền>, lãi <x.xx>%/năm."
          - Lỗi: in "Lỗi: <thông báo>", giữ nguyên giá trị cũ
        Tiếp tục vòng lặp
   e. Nếu choice thuộc {"2", "3", "4"}:
        - Nếu principal is None: in "Chưa nhập tiền gửi và lãi suất (chức năng 1)." và quay lại menu
        - "2" (show_balance): đọc months (1..600) bằng read_count -> gọi balance_after(principal, rate_bp, months) -> in "Sau <n> tháng: <tiền>"
        - "3" (show_months_to_reach): đọc target bằng parse_money -> gọi months_to_reach(principal, rate_bp, target) -> in "Cần <k> tháng để đạt <tiền>."
        - "4" (show_yearly_table): đọc years (1..50) bằng read_count -> gọi yearly_table(principal, rate_bp, years) -> in từng dòng "Năm <i>: <tiền>"
        (Mọi ValueError trong các bước trên đều được bắt và in "Lỗi: <thông báo>")
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Ba hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| `balance_after` | `months <= 0`: trả về `principal` | Tính `next_balance = principal + principal * rate_bp // 120000`, gọi `balance_after(next_balance, rate_bp, months - 1)` | Tham số `months` là số nguyên dương giảm đi `1` sau mỗi lần gọi, luôn tiến về `0` |
| `months_to_reach` | `principal >= target` trả về `months`; `months >= MAX_MONTHS` (`600`) báo `ValueError("Cần hơn 600 tháng để đạt mục tiêu")`; `interest <= 0` báo `ValueError("Số dư không tăng, không bao giờ đạt mục tiêu")` | Gọi `months_to_reach(principal + interest, rate_bp, target, months + 1)` | Nếu đã đạt mục tiêu thì dừng ngay (`0` hoặc `months`). Nếu lãi tháng bằng `0` (lãi suất `0%` hoặc số dư quá nhỏ làm phần nguyên phép chia `// 120000` bằng `0`) thì dừng ngay ở tầng đầu bằng `ValueError`, không lặp vô hạn. Ngược lại, `interest >= 1` nên `principal` tăng chặt và `months` tăng `1` mỗi bước, chắc chắn gặp `principal >= target` hoặc chạm ngưỡng `MAX_MONTHS = 600` |
| `yearly_table` | `years <= 0`: trả về `[]` | Tính số dư cuối năm tiếp theo `year_end = balance_after(principal, rate_bp, 12)`, trả về `[year_end] + yearly_table(year_end, rate_bp, years - 1)` | Tham số `years` giảm đi `1` ở mỗi lần gọi nên luôn tiến về `0`; đồng thời mỗi lần gọi `balance_after(..., 12)` chỉ sâu thêm `13` tầng |

## 4. Độ sâu đệ quy và giới hạn 600 tháng

- **Số tầng gọi tối đa của `months_to_reach`:** Do `months` bắt đầu từ `0` và dừng muộn nhất khi `months == MAX_MONTHS` (`600`, khi chưa đạt mục tiêu sẽ báo `ValueError`), hàm thực hiện tối đa **`601` tầng gọi** (1 lời gọi ban đầu với `months = 0` và `600` lần gọi đệ quy từ `months = 1` đến `months = 600`).
- **Vì sao giới hạn `600` tháng giúp tránh `RecursionError`:**
  - Python mặc định giới hạn độ sâu ngăn xếp đệ quy là **`1.000` tầng** (`sys.getrecursionlimit()`).
  - Nếu không có ngưỡng `MAX_MONTHS = 600`, khi khách hàng đặt mục tiêu rất lớn (ví dụ gửi `1.000.000đ` lãi `6,5%/năm` để đạt `10.000.000.000đ` cần hơn `1.700` tháng, hoặc gửi `100.000.000đ` đạt `100.000.000.000đ` cần hơn `1.060` tháng), lời gọi đệ quy sẽ vượt quá `1.000` tầng và làm chương trình sập với `RecursionError`.
  - Kết hợp kiểm tra `interest <= 0` ngay từ đầu và giới hạn `MAX_MONTHS = 600` (tương đương 50 năm tích lũy) đảm bảo số tầng gọi luôn $\le 601 < 1.000$, còn dư gần `400` khung ngăn xếp an toàn nên không bao giờ xảy ra `RecursionError`.
- **Với `balance_after` và `yearly_table`:** `balance_after` nhận `months` tối đa `600` nên sâu tối đa `601` tầng; `yearly_table` tính nối tiếp từng năm một (`12` tháng/lần) nên với `50` năm chỉ sâu tối đa `51 + 13 = 64` tầng.
