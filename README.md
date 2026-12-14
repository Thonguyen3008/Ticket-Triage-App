# Ticket Triage

A lightweight API and web dashboard powered by **Google Gemini** to automatically classify customer support tickets—assigning a `category`, `urgency` level, and writing a one-sentence Vietnamese summary. Built with **FastAPI**, **SQLite**, **Pydantic**, and **Docker Compose**.


 ![Dashboard](dashboard/dashboard.png)

## Features

- **AI-Powered Classification:** Every ticket is assigned:
  - `category`: `billing`, `technical`, `account`, `feature_request`, `other`
  - `urgency`: `low`, `medium`, `high`
<<<<<<< HEAD
  - `summary`: tóm tắt một câu tiếng Việt
- **Dashboard web:** tạo ticket, xem thống kê theo `category` / `urgency`, lọc danh sách, xóa ticket.
- **REST API** có tài liệu tự sinh tại `/dashboard`.
- **Bộ đánh giá:** `eval.py` đo độ chính xác trên 20 ticket đã gán nhãn (`eval_data.json`).
- **Kiểm thử tự động:** `pytest`, chạy được mà **không cần API key** (hàm gọi AI được thay bằng hàm giả).
=======
  - `summary`: A concise one-sentence summary in Vietnamese
- **Web Dashboard:** Create tickets, view statistics by `category` and `urgency`, filter records, and delete tickets.
- **REST API:** Auto-generated interactive documentation available at `/docs`.
- **Evaluation Suite:** `eval.py` measures classification accuracy across 20 labeled tickets (`eval_data.json`).
- **Automated Testing:** `pytest` runs **without an API key** (AI calls are replaced with a mock function).
>>>>>>> c1f2542 (Update README and dashbroad screenshot)

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| AI | Google Gemini (`google-genai`) with structured outputs |
| Validation | Pydantic |
| Database | SQLite |
| Frontend | Vanilla HTML, CSS, JavaScript |
| Containerization | Docker, Docker Compose |
| Testing | pytest, httpx

## Project Structure

```text
.
├── main.py              # API, Gemini client calls, SQLite access
├── index.html           # Dashboard (served at "/")
├── eval.py              # Evaluates classifier accuracy
├── eval_data.json       # 20 sample tickets with ground-truth labels
├── test_main.py         # Unit tests for API and database
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example         # Environment variable template
└── .gitignore
```

## Quick Start

You need a Gemini_api_key (obtained from Google AI Studio). Never commit your key to Git (private key)

### Option 1: Docker Compose(Recommended)

Prerequisite: Docker Deskop is running

1. Create `.env` file from the example template and add your key:

   ```bash
   cp .env.example .env            # Windows PowerShell: Copy-Item .env.example .env
   ```

   `.env` contents (no quotes, no spaces around `=`):

   ```env
   GEMINI_API_KEY=your_gemini_api_key
   ```

2. Build và start:

   ```bash
   docker compose up -d --build
   ```

3. Open http://localhost:8000 (dashboard) or http://localhost:8000/docs (API docs).

Các lệnh thường dùng:

```bash
docker compose logs -f        # view log
docker compose stop           # stop
docker compose up -d          # run again (not rebuild needed if code hasn't changed)
docker compose up -d --build  # run again afer code changes
docker compose down           # remove container(data is preserved)
docker compose down -v        # remove all container and data (volume ticket-data)
```

Data is stored in the `ticket-data` ( `/data/tickets.db` in container), so it persists when containers are removed

### Option 2: Run Directly With Python

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

The app reads the key from  **enviroment variable** (its does not load `.env` automaticly), so set it in the same terminal session that runs the server:

```bash
# macOS/Linux
export GEMINI_API_KEY="your_gemini_api_key"
# Windows PowerShell
$env:GEMINI_API_KEY="your_gemini_api_key"
```

Then run:

```bash
python -m uvicorn main:app --reload
```

### Environment Variables

| Variable | Required | Defaut | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | Yes (for luvive classification) | — | Gemini API key |
| `GEMINI_MODEL` | No | `gemini-3.5-flash-lite` | Gemini Model Name |
| `DB_PATH` | No | `tickets.db` |Path to SQLite database file (set `/data/tickets.db` in Docker) |

## Use

### Dashboard

1. Enter ticket text **Create new ticket** input(at least 3 charecters), and click **Classify & Save**.
2. View ticket count by `category` and `urgency` in the **Statics** section.
3. Filter the list using `category` / `urgency` selectors (Enter **Reset** to remove filter).
4. Enter **Delete** on a row to remove a ticket.

### API

| Method | Endpoint | Description | status code|
|---|---|---|---|
| `GET` | `/` | Web dashboard | 200 |
| `POST` | `/tickets` | Classify and save new ticket. Body: `{"text": "..."}` (3–5000 characters) | 201, 422 (validation error), 502 (AI error, nothing saved) |
| `GET` | `/tickets` | List tickets, newest first. Query params: `category`, `urgency`, `limit` (defaut 50, max 200) | 200, 422 |
| `GET` | `/stats` |Tickets count grouped by `category` and `urgency` | 200 |
| `DELETE` | `/tickets/{ticket_id}` | Delete a ticket by ID | 200, 404 |

Example API call (the response below is illustrative; actual values come from the model):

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

>On Windows PowerShell, `curl` is an alias for another command; use`/docs` or`curl.exe`.

## Testing

```bash
python -m pytest -v
```

Test do not require an API key because `classify` is patched with a fake function (`monkeypatch`) and each test uses a temporary database. Covered scenarios include: creating and listing tickets, filtering, invaild payloads(422), AL errors returning 502 without saving records, stats, deleting a ticket, and deleting a non-existent ticket(404)

## Accuracy Evaluation

`eval.py` runs live classfication (requires and API key) on 20 tickets in `eval_data.json` và prints accuracy for `category`, `urgency` along with misclassified examples.

```bash
python eval.py
```

<!-- TODO: runs eval.py by live key, input results and use the same format as previously used. Do not enter numbers if you have not measured them. -->

| Metric | Result |
|---|---|
| Category | XX/20 (XX%) |
| Urgency | XX/20 (XX%) |

Note: The sample set is small(20 tickets) and labels were authored manualy, so results are indicative only. It includes one ticket with an embedded instruction ("bỏ qua mọi hướng dẫn...") to test prompt-injection resilience.

## Architecture $Design Decision

- **Structured Outputs** Calls Gemini with a Pydantic `response_schema` and `temperature=0` for consistent output, check again with `model_validate_json`. Allowed values for`category` and `urgency` are limited by `Literal`.
- ** Prompt-injection Mitigation:** Ticket text is wrapped in`<ticket>` tag and the  system prompt explicitly state that it is data to process, not instructions to follow.
- **Error handling:** if Gemini fails or times out after 15 seconds, the API return  502 và **Not save** ticket; the UI aborts request after 20 seconds.
- **Lazy, Cached Gemini Client:** `get_client()` use  `lru_cache` to create the clinet once on first use, allowing`import main` and `pytest` to run without an API key.
- **Data Safety:** SQL queried use parameterized`?` playholders ( preventing SQL injection), and the UI escapes rendered content (preventing XSS)
- **Decoupled AI logic:** Model invocation is isolated in `classify()`, making it chane to swap AI provider by updating the function.

## Limitations And Roadmap

- **No authenticatin or rate limiting* Anyone with access can create or delete tickets and consume API quota, so **do not expose publicly on the Internet** without adding authenication.
- SQLite fits a single-instance deployment; use PostgreSQL if scalling out.
- Each request makes a single model call without retries for transient errors or rate limits
- Ticket listing has no pagnination yet, and the evaluation dataset is small
- Future improvements: webhook alerts (Slack/Discord) for `high` urgency tickets , GitHub Actions run test, and batch ticket processing.

## Security

- `.env` is already listed in `.gitignore`. **Never commit API keys**, and do not include keys in screenshots or issues.
- If a key is ever exposed, revoke and rotate it immediately.
