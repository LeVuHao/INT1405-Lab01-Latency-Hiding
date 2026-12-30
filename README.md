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

- Log đầy đủ của lần chạy kiểm thử gần nhất được lưu tại: [`output/run_output.txt`](output/run_output.txt)
- Báo cáo chi tiết định dạng Word đính kèm tại: [`docs/Bao_Cao_Lab1_Latency_Hiding.docx`](docs/Bao_Cao_Lab1_Latency_Hiding.docx)
