# Client-Server Form-Validation Split Layout (Architecting Latency Hiding)

## (A) Thông tin Trường, Môn học & Sinh viên

| Thông tin | Chi tiết |
| :--- | :--- |
| **Trường / Khoa** | Khoa Công nghệ Thông tin 2 — Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh |
| **Môn học phần** | `INT1405` — Các Hệ thống Phân tán (Distributed Systems) |
| **Nhóm bài tập** | Nhóm 1 — Bài điểm danh (Attendance Labs) |
| **Chương / Bài giảng** | Lecture 01 — Overview of Distributed Systems (Slide 21) |
| **Sinh viên thực hiện** | **Lê Vũ Hảo** |
| **Mã sinh viên** | `N23DCCN154` |
| **Email trường** | `n23dccn154@student.ptithcm.edu.vn` |
| **Giảng viên hướng dẫn** | TS. Lê Hà Thanh (`lehathanh@ptithcm.edu.vn`) |

---

## (B) Mô tả bài tập, Hướng dẫn cài đặt & Minh chứng thực thi

### 1. Mô tả bài tập theo yêu cầu môn học
Thiết kế kiến trúc phân tách Client–Server nhằm ẩn độ trễ mạng WAN (*Latency Hiding*), giữ trải nghiệm hệ thống nhất quán (*The Illusion of One*):
- **Task 1 (Server-Only Validation):** Xây dựng HTTP Server giả lập độ trễ WAN (`800 ms` RTT) để đo chi phí phản hồi khi chỉ kiểm tra dữ liệu tại Server.
- **Task 2 (Client-Side Validation):** Đưa logic kiểm tra định dạng (JavaScript trong `index.html`) về phía Client để phản hồi tức thời mà không tốn vòng lặp WAN.
- **Task 3 (Performance Delta & 8 Fallacies):** Đo chênh lệch hiệu năng (`benchmark.py`), duy trì kiểm tra uy quyền (*authoritative check* như trùng username) tại Server và đối chiếu với 8 giả định sai lầm của Peter Deutsch.

**Tiêu chí đánh giá (Rubric):**
- Architecture & Latency-Hiding Rationale (40%)
- Client-Server Split & Interface Design (35%)
- Edge-Case & Security Considerations (25%)

### 2. Cấu trúc thư mục dự án
- `server.py`: HTTP Server giả lập WAN RTT và kiểm tra tính duy nhất username tại Server.
- `index.html`: Giao diện đăng ký với chế độ chuyển đổi Client-Local vs Server-Only.
- `benchmark.py`: Kịch bản đo độ trễ Task 1, Task 2, kiểm tra uy quyền Server và ánh xạ 8 Giả định Peter Deutsch.
- `output/run_output.txt`: Kết quả chạy benchmark thực tế.
- `screenshots/demo_output.png`: Ảnh chụp màn hình kết quả chạy.
- `docs/Bao_Cao_Lab1_Latency_Hiding.docx`: Báo cáo chi tiết bài thực hành.

### 3. Môi trường & Hướng dẫn cài đặt
- **Công nghệ sử dụng:** Python 3.8+ (thư viện chuẩn `http.server`, `json`, `urllib`), HTML5 / JavaScript (không cần cài đặt thêm thư viện ngoài).
- **Cài đặt phụ thuộc:**
Không cần cài đặt thư viện bên thứ ba (chỉ dùng Python 3.8+ chuẩn).

### 4. Cách thực thi (chạy) chương trình
```bash
# 1. Chạy benchmark so sánh Server-Only vs Client-Local (WAN RTT = 800ms)
python benchmark.py

# 2. Khởi chạy Web UI demo tương tác (mở http://127.0.0.1:8000)
python server.py --port 8000 --delay 800
```

### 5. Ảnh chụp màn hình kết quả chạy chương trình
![Kết quả chạy chương trình Lab 01](screenshots/demo_output.png)

### 6. Báo cáo thiết kế, Phân tích kỹ thuật & Kết quả kiểm thử
#### 6.1. Ranh giới phân tách Client – Server & Bảo mật
- **Client-side (`index.html`):** Kiểm tra cú pháp cục bộ không phụ thuộc trạng thái toàn cục (độ dài `username`, định dạng `email`, độ mạnh `password`, `phone` 10 chữ số bắt đầu bằng `0`) trước khi gửi HTTP `POST /register`.
- **Server-side (`server.py`):** Giữ vai trò *authoritative validation* — luôn kiểm tra lại toàn bộ quy tắc đầu vào (chống bypass/tampering từ Client gửi thẳng HTTP request), kiểm tra trùng `username` trong `RegistrationState` và giới hạn `Content-Length`.

#### 6.2. Đối chiếu 8 Giả định sai lầm của Peter Deutsch
- **Giả định #2 (Độ trễ bằng 0):** Kiểm tra cục bộ loại bỏ hoàn toàn độ trễ vòng lặp WAN (`~800 ms`/lần nhập sai).
- **Giả định #3 (Băng thông vô hạn):** Loại bỏ 100% lưu lượng HTTP cho các form sai định dạng.
- **Giả định #1 & #4 (Mạng tin cậy & An toàn):** Server bắt buộc kiểm tra lại dữ liệu nhận được vì Client không thể tự xác minh trạng thái duy nhất toàn cục hoặc sự can thiệp gói tin.

#### 6.3. Kết quả đo kiểm thực tế (`benchmark.py`)
| Chế độ kiểm tra (5 mẫu dữ liệu sai) | Trung bình / lần | Tổng thời gian | Số WAN calls |
| :--- | :---: | :---: | :---: |
| **Task 1 — Server-Side Only (`800 ms` RTT)** | `802.59 ms` | `4012.94 ms` | `5` |
| **Task 2 — Client-Local Validation** | `0.0097 ms` | `0.0486 ms` | `0` |
| **Chênh lệch (Delta)** | **Giảm `802.58 ms`/lần (-100%)** | **Tiết kiệm 100% băng thông lỗi** | **-5 calls** |

- Log đầy đủ của lần chạy kiểm thử gần nhất: [`output/run_output.txt`](output/run_output.txt)
- Báo cáo chi tiết định dạng Word đính kèm: [`docs/Bao_Cao_Lab1_Latency_Hiding.docx`](docs/Bao_Cao_Lab1_Latency_Hiding.docx)
