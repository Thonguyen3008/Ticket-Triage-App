# Ticket Triage

API và dashboard web nhỏ dùng **Google Gemini** để tự động phân loại ticket hỗ trợ khách hàng: gán `category`, mức độ khẩn cấp `urgency` và viết một câu tóm tắt tiếng Việt. Xây dựng bằng **FastAPI**, **SQLite**, **Pydantic** và **Docker Compose**.

<!-- Chụp màn hình dashboard, lưu vào docs/dashboard.png rồi bỏ dấu chú thích ở dòng dưới -->
<!-- ![Dashboard](docs/dashboard.png) -->

## Tính năng

- **Phân loại bằng AI:** mỗi ticket được gán
  - `category`: `billing`, `technical`, `account`, `feature_request`, `other`
  - `urgency`: `low`, `medium`, `high`
  - `summary`: tóm tắt một câu tiếng Việt
- **Dashboard web:** tạo ticket, xem thống kê theo `category` / `urgency`, lọc danh sách, xóa ticket.
- **REST API** có tài liệu tự sinh tại `/docs`.
- **Bộ đánh giá:** `eval.py` đo độ chính xác trên 20 ticket đã gán nhãn (`eval_data.json`).
- **Kiểm thử tự động:** `pytest`, chạy được mà **không cần API key** (hàm gọi AI được thay bằng hàm giả).

## Công nghệ

| Thành phần | Công nghệ |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| AI | Google Gemini (`google-genai`) với đầu ra có cấu trúc |
| Kiểm tra dữ liệu | Pydantic |
| Cơ sở dữ liệu | SQLite |
| Giao diện | HTML, CSS, JavaScript thuần |
| Đóng gói | Docker, Docker Compose |
| Kiểm thử | pytest, httpx |

## Cấu trúc thư mục

```text
.
├── main.py              # API, gọi Gemini, truy cập SQLite
├── index.html           # Dashboard (được phục vụ tại "/")
├── eval.py              # Đo độ chính xác bộ phân loại
├── eval_data.json       # 20 ticket mẫu có nhãn đúng
├── test_main.py         # Unit test API và database
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example         # Mẫu biến môi trường
└── .gitignore
```

## Bắt đầu nhanh

Cần một **Gemini API key** (lấy tại Google AI Studio). Không bao giờ commit key lên Git.

### Cách 1: Docker Compose (khuyên dùng)

Yêu cầu: Docker Desktop đang chạy.

1. Tạo file `.env` từ file mẫu rồi điền key:

   ```bash
   cp .env.example .env            # Windows PowerShell: Copy-Item .env.example .env
   ```

   Nội dung `.env` (không dấu nháy, không dấu cách quanh dấu `=`):

   ```env
   GEMINI_API_KEY=your_gemini_api_key
   ```

2. Build và chạy:

   ```bash
   docker compose up -d --build
   ```

3. Mở http://localhost:8000 (dashboard) hoặc http://localhost:8000/docs (tài liệu API).

Các lệnh thường dùng:

```bash
docker compose logs -f        # xem log
docker compose stop           # dừng
docker compose up -d          # chạy lại (không cần build nếu code không đổi)
docker compose up -d --build  # chạy lại sau khi sửa code
docker compose down           # xóa container (dữ liệu vẫn còn)
docker compose down -v        # xóa cả dữ liệu (volume ticket-data)
```

Dữ liệu được lưu trong volume `ticket-data` (đường dẫn `/data/tickets.db` trong container), nên không mất khi container bị xóa.

### Cách 2: Chạy trực tiếp bằng Python

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Ứng dụng đọc key từ **biến môi trường** (không tự đọc file `.env`), nên đặt key trong chính cửa sổ terminal sẽ chạy server:

```bash
# macOS/Linux
export GEMINI_API_KEY="your_gemini_api_key"
# Windows PowerShell
$env:GEMINI_API_KEY="your_gemini_api_key"
```

Rồi chạy:

```bash
python -m uvicorn main:app --reload
```

### Biến môi trường

| Biến | Bắt buộc | Mặc định | Ý nghĩa |
|---|---|---|---|
| `GEMINI_API_KEY` | Có (khi phân loại thật) | — | API key của Gemini |
| `GEMINI_MODEL` | Không | `gemini-3.5-flash-lite` | Tên model Gemini |
| `DB_PATH` | Không | `tickets.db` | Đường dẫn file SQLite (Docker đặt là `/data/tickets.db`) |

## Sử dụng

### Dashboard

1. Nhập nội dung vào ô **Tạo ticket mới** (tối thiểu 3 ký tự), bấm **Phân loại & Lưu**.
2. Xem số lượng ticket theo `category` và `urgency` ở khu **Thống kê**.
3. Lọc danh sách bằng hai ô chọn `category` / `urgency` (bấm **Đặt lại** để bỏ lọc).
4. Bấm **Xóa** ở từng dòng để xóa ticket.

### API

| Phương thức | Đường dẫn | Mô tả | Mã trả về |
|---|---|---|---|
| `GET` | `/` | Trang dashboard | 200 |
| `POST` | `/tickets` | Phân loại và lưu ticket mới. Body: `{"text": "..."}` (3–5000 ký tự) | 201, 422 (dữ liệu sai), 502 (AI lỗi, không lưu gì) |
| `GET` | `/tickets` | Danh sách ticket, mới nhất trước. Tham số: `category`, `urgency`, `limit` (mặc định 50, tối đa 200) | 200, 422 |
| `GET` | `/stats` | Số ticket theo `category` và `urgency` | 200 |
| `DELETE` | `/tickets/{ticket_id}` | Xóa một ticket | 200, 404 |

Ví dụ gọi API (kết quả dưới đây chỉ để minh họa, giá trị thật do mô hình quyết định):

```bash
curl -X POST http://localhost:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{"text": "Tôi bị trừ tiền 2 lần, cần hoàn gấp"}'
```

```json
{
  "id": 1,
  "text": "Tôi bị trừ tiền 2 lần, cần hoàn gấp",
  "category": "billing",
  "urgency": "high",
  "summary": "Khách bị trừ tiền hai lần và yêu cầu hoàn tiền gấp."
}
```

> Trên Windows PowerShell, lệnh `curl` là bí danh của một lệnh khác; hãy dùng trang `/docs` hoặc `curl.exe`.

## Kiểm thử

```bash
python -m pytest -v
```

Test không cần API key vì hàm `classify` được thay bằng hàm giả (`monkeypatch`) và mỗi test dùng một database tạm. Các trường hợp được kiểm tra: tạo và liệt kê ticket, lọc, dữ liệu không hợp lệ (422), AI lỗi trả 502 và không lưu bản ghi, thống kê, xóa ticket và xóa ticket không tồn tại (404).

## Đánh giá độ chính xác

`eval.py` chạy bộ phân loại thật (cần API key) trên 20 ticket trong `eval_data.json` và in độ chính xác theo `category`, `urgency` cùng danh sách các mẫu bị sai.

```bash
python eval.py
```

<!-- TODO: chạy eval.py bằng key thật, điền số đo được và ghi đúng model đã dùng. Không điền số nếu chưa đo. -->

| Chỉ số | Kết quả |
|---|---|
| Category | XX/20 (XX%) |
| Urgency | XX/20 (XX%) |

Lưu ý: bộ mẫu nhỏ (20 ticket) và nhãn do tác giả tự gán, nên con số chỉ mang tính tham khảo. Trong bộ có một ticket cố tình chèn lệnh ("bỏ qua mọi hướng dẫn...") để kiểm tra khả năng chống prompt injection.

## Thiết kế và quyết định kỹ thuật

- **Đầu ra có cấu trúc:** gọi Gemini với `response_schema` là class Pydantic, `temperature=0` để kết quả ổn định, rồi kiểm tra lại bằng `model_validate_json`. Các giá trị `category` và `urgency` bị giới hạn bằng `Literal`.
- **Chống prompt injection:** nội dung ticket được bọc trong thẻ `<ticket>` và system prompt nói rõ đó chỉ là dữ liệu, không phải chỉ dẫn.
- **Xử lý lỗi:** nếu Gemini lỗi hoặc quá 15 giây, API trả 502 và **không lưu** ticket; giao diện tự hủy yêu cầu sau 20 giây.
- **Tạo client Gemini muộn và dùng lại:** `get_client()` dùng `lru_cache` để chỉ tạo client một lần, ở lần gọi đầu tiên. Nhờ vậy `import main` và `pytest` không đòi API key.
- **An toàn dữ liệu:** câu lệnh SQL dùng tham số `?` (chống SQL injection); giao diện escape HTML mọi nội dung hiển thị (chống XSS).
- **Tách logic AI khỏi phần còn lại:** việc gọi mô hình nằm trong một hàm `classify()`, nên đổi nhà cung cấp AI chỉ cần sửa hàm này.

## Hạn chế và hướng phát triển

- **Chưa có xác thực hay giới hạn tần suất.** Ai truy cập được ứng dụng đều có thể tạo hoặc xóa ticket và dùng hết hạn mức API, nên **không nên mở ra Internet công khai** khi chưa bổ sung xác thực.
- SQLite phù hợp một server đơn lẻ; cần PostgreSQL nếu muốn mở rộng.
- Mỗi yêu cầu chỉ gọi mô hình một lần, chưa có thử lại khi gặp lỗi tạm thời hoặc giới hạn tốc độ.
- Danh sách chưa có phân trang; bộ đánh giá còn nhỏ.
- Hướng mở rộng: cảnh báo qua webhook (Slack/Discord) với ticket `high`, GitHub Actions chạy test, xử lý hàng loạt ticket.

## Bảo mật

- `.env` đã nằm trong `.gitignore`. **Không commit API key**, không dán key vào ảnh chụp màn hình hay issue.
- Nếu lỡ lộ key, hãy xóa và tạo key mới ngay.
