# Ticket Triage

ỨNG DỤNG WEB NHỎ XÂY DỰNG BẰNG **FASTAPI**, **SQLite**, **GOOGLE_GEMINI_AI** VÀ **DOCKER COMPOSE**

## Tính năng chính
- **Phân loại và tóm tắt ticket bằng AI:** Tự động gán `category` (`billing`, `technical`, `account`, `feature_request`, `other`), `urgency` (`low`, `medium`, `high`) và câu tóm tắt tiếng Việt ngắn gọn.
- **Thống kê & lọc ticket:** Xem thống kê theo `category` / `urgency`, lọc danh sách trực tiếp trên giao diện hoặc qua query params `/tickets?category=...&urgency=...`, và xóa ticket (`DELETE /tickets/{ticket_id}`).
- **Đánh giá độ chính xác:** Chạy đánh giá bộ phân loại trên tập mẫu `eval_data.json` qua `eval.py`.
- **Kiểm thử tự động:** Bộ unit test API & database với `pytest` (`test_main.py`).

## Hướng dẫn sử dụng 
## 1. Sử dụng web (không cần cài đặt)
- Mở đường link ứng dụng được triển khai trên trình duyệt (ví dụ `https://<ten-service>.onrender.com`).
- **Tạo ticket mới:** Nhập nội dung vào ô **Tạo ticket mới** (tối thiểu 3 ký tự) rồi bấm **Phân loại & Lưu**[cite: 8, 12]. Hệ thống sẽ gọi AI phân loại, tạo câu tóm tắt và lưu vào cơ sở dữ liệu[cite: 8, 12].
- **Xem thống kê:** Khu vực **Thống kê** hiển thị số lượng ticket theo từng `category` và `urgency`[cite: 12].
- **Lọc và xóa ticket:** Chọn `category` hoặc `urgency` ngay trên bảng danh sách để lọc (hoặc bấm **Đặt lại** để xem tất cả), và bấm **Xóa** ở từng dòng để xóa ticket không cần thiết.

## 2. Chạy bằng Docker Compose (PHẢI CÓ DOCKER APP TRÊN MÁY)
1. Tạo file `.env` và điền `GEMINI_API_KEY`[cite: 2, 3].
2. Chạy lệnh:
``` bash
docker compose up -d --build (khi thay đổi các file quan trọng)
docker compose up -d (khi không cần phải thay đổi)
```
3. Truy cập trên web `http://127.0.0.1:8000` để bắt đầu sử dụng.
4. Khi muốn dừng server: 
```bash
docker compose stop
```
## 3. Chạy trực tiếp bằng Python (không cần phải tải Docker)

1. Cài đặt các thư viện cần thiết: 
``` bash
pip install -r requiremnts.txt
2. Tạo file `.env` từ `.env.example` và điền `GEMINI_API_KEY`:
``` env 
   GEMINI_API_KEY=your_gemini_api_key
```
3. Khởi chạy server
``` bash
py -m uvicorn main:app --reload
```

## Kiểm thử & Đánh giá
- Chạy unit test:
  ```bash
  py -m pytest test_main.py -v
  ```
- Đánh giá độ chính xác phân loại trên `eval_data.json`:
  ```bash
  $env:GEMINI_API_KEY="your_gemini_api_key"
  py eval.py
  ```


