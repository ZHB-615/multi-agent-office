# OfficeMate

OfficeMate is a vibe-coded multi-agent office system for everyday workplace workflows. It combines a FastAPI backend, SQLite persistence, lightweight domain agents, and a Vue 3 admin UI to turn natural-language requests into office actions.

## Features

- **AI office chat** - Users can ask for employee lookup, department members, leave requests, task creation, notice publishing, and knowledge-base search in natural language.
- **Domain agents** - Separate modules handle organization data, approvals, tasks, notices, knowledge retrieval, conversation memory, and intent routing.
- **Task board** - View assigned work, deadlines, and task status from the web UI.
- **Approval workflow** - Submit leave or reimbursement requests, automatically resolve the applicant's leader, and create handover tasks for leave scenarios.
- **Notice center** - Publish and browse department-targeted notices.
- **Knowledge base** - Search seeded company policy documents such as annual leave rules and reimbursement process notes.
- **Conversation memory** - Store recent dialogue in SQLite so the assistant can use short-term context.
- **Feishu callback integration** - Optional Feishu event endpoint can receive text messages and send bot replies when Feishu credentials are configured.

## Architecture

```text
multi-agent-office/
├─ main.py                 # FastAPI app, API routes, SQLite initialization
├─ agents/                 # Domain agents for org, task, approval, notice, memory, knowledge, comm
├─ chat.html               # Minimal standalone chat page
├─ frontend/               # Vue 3 + Element Plus management UI
└─ requirements.txt        # Python backend dependencies
```

## Tech Stack

- Backend: FastAPI, SQLite, sqlite-utils
- AI runtime: OpenAI-compatible DashScope client
- Frontend: Vue 3, Vite, Element Plus, Pinia, Vue Router
- Integration: optional Feishu message callback

## Getting Started

### Backend

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Set `DASHSCOPE_API_KEY` in `.env` if you want live AI intent routing. Feishu integration is optional and requires `FEISHU_APP_ID` and `FEISHU_APP_SECRET`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). The Vite dev server proxies `/api` requests to `http://127.0.0.1:8000`.

## Example Prompts

- `研发部都有谁？`
- `帮我查一下张三`
- `我下周五请年假`
- `给李四安排写周报`
- `查一下年假制度`
- `发布一条研发部公告`

## Notes

- `officemate.db` is local runtime data and is intentionally ignored by Git.
- The included employee and policy data are demo fixtures for showcasing the workflow.
- This project is intended as an open-source demonstration of a vibe-coded AI office workflow system.

## License

MIT
