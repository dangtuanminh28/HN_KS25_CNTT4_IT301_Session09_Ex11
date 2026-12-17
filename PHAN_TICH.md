# Phân tích và thiết kế: hàng chờ ưu tiên khách TikiNOW

## 1. Input / Output

| Hàm / phương thức | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | code(str), is_Vip(bool)| Trả True, khách vào cuối hàng tương ứng | Mã trùng: Trả False |
| `serve` | Không có | Trả về mã khách được phục vụ tiếp theo theo quy tắc ưu tiên| Nếu cả 2 rỗng: Trả None|
| `waiting` | Không có | Bộ (số khách VIP đang chờ, số khách thường đang chờ) | - Mã trùng: không làm đổi số khách <br> - Chỉ 1 loại khách: Chỉ VIP thì phục vụ liên tục không bị chặn, khách thường vừa vào thì được phục vụ ngay ở lượt sau |
| `serve_all` | desk(PriorityDesk) | In ra mã khách theo thứ tự được phục vụ cho tới khi hết hàng. | 2 hàng rỗng: list rỗng |

## 2. Thông tin lưu thêm; bảng điều kiện chọn hàng
Lưu thêm ngoài 2 hàng:  vip_streak (đếm số khách VIP đã được phục vụ liên tiếp)

| VIP đang chờ | Thường đang chờ | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|
| Rỗng | Rỗng | Bất kỳ | None |
| Có | Rỗng | Bất kỳ | VIP, vip_streak tăng 1|
| Rỗng | Có |  Bất kỳ | Khách thường, vip_streak = 0 |
| Có | Có | Nhỏ hơn VIP_STREAK| VIP, vip_streak tăng 1 |
| Có | Có | Bằng hoặc lớn hơn VIP_STREAK | Khách thường, vip_streak = 0 |


## 3. Chạy tay ví dụ và bẫy 3

Ví dụ ở mục 2.4: thường T1, T2 vào trước, rồi VIP V1 đến V5 (thêm trùng V2 bị từ chối)

| Lượt | Hàng VIP | Hàng thường | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|---|
| 1 | V1 V2 V3 V4 V5 | T1 T2 | 0 | V1 |
| 2 | V2 V3 V4 V5 | T1 T2 | 1 | V2 |
| 3 | V3 V4 V5 | T1 T2 | 2 | V3 |
| 4 | V4 V5 | T1 T2 | 3 | T1 (reset về 0) |
| 5 | V4 V5 | T2 | 0 | V4 |
| 6 | V5 | T2 | 1 | V5 |
| 7 | (rỗng) | T2 | 2 | T2 |

Thứ tự: V1, V2, V3, T1, V4, V5, T2

Bẫy 3: 5 khách VIP, không có khách thường

| Lượt | Hàng VIP | Hàng thường | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|---|
| 1 | V0 V1 V2 V3 V4 | (rỗng) | 0 | V0 |
| 2 | V1 V2 V3 V4 | (rỗng) | 1 | V1 |
| 3 | V2 V3 V4 | (rỗng) | 2 | V2 |
| 4 | V3 V4 | (rỗng) | 3 | V3 |
| 5 | V4 | (rỗng) | 4 | V4 |

Thứ tự:  V0, V1, V2, V3, V4

## 4. Vì sao dùng deque
Vì phục vụ là lấy khách ở đầu hàng. Với deque, popleft() mất O(1). Với list, pop(0) mất O(n) vì phải dồn các phần tử còn lại lên một ô. Thêm vào cuối (append) thì cả hai đều O(1)

Đổi quy tắc thành "5 VIP rồi 2 khách thường":
- Số VIP: chỉ cần đổi hằng VIP_STREAK = 5. Trong serve không viết cứng số 3 nên không phải sửa
- Số khách thường: code hiện chỉ phục vụ một khách thường rồi quay lại VIP. Để phục vụ 2 khách thường liên tiếp, cần thêm hằng NORMAL_BATCH = 2 và một biến đếm cho "số khách thường còn phải phục vụ" ngay trong lượt đó. Nhánh vip_streak >= VIP_STREAK phải đặt biến đếm này lên NORMAL_BATCH, và serve phục vụ khách thường cho tới khi biến đếm về 0 trước khi quay lại VIP

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Hai hàng rỗng: serve(), serve_all() | None và [] | None và [] |
| Thêm trùng: có V2 (VIP), thêm V2 VIP và V2 thường | False, False, waiting = (1, 0) | False, False, (1, 0) |
| Chỉ VIP: V0 đến V4 | V0 V1 V2 V3 V4 | V0 V1 V2 V3 V4 |
| Chỉ thường: T1 T2 T3 | T1 T2 T3 | T1 T2 T3 |
| 4 VIP (V1 đến V4) và 1 thường T1 | V1 V2 V3 T1 V4 (sau 3 VIP thì đến T1) | V1 V2 V3 T1 V4 |
| Ví dụ đề: T1 T2, V1 đến V5 | V1 V2 V3 T1 V4 V5 T2 | V1 V2 V3 T1 V4 V5 T2 |
| 4 VIP phục vụ hết, sau đó mới thêm T1 | T1 phục vụ ngay (số VIP liên tiếp đã bằng 4), waiting = (0, 0) | T1, (0, 0) |

## 6. Độ phức tạp
v là số khách VIP đang chờ, t là số khách thường đang chờ

| Hàm | Big-O thời gian | Lý do |
|---|---|---|
| add | O(v + t) | kiểm tra trùng bằng in phải duyệt hai hàng, append là O(1) |
| serve | O(1) | chỉ popleft() và vài phép so sánh |
| waiting | O(1) | len` của deque là O(1) |
| serve_all | O(v + t) | gọi serve một lần cho mỗi khách, mỗi lần O(1) |