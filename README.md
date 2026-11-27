AlgoRizz 
# AI-Assisted Coding Challenge Assessment Platform

A complete platform for running coding assessments where candidates **work with an AI assistant**
(Azure OpenAI GPT-4o via LangChain, or a clearly-labelled mock). Candidates write prompts, generate and edit
code, run it against public and hidden tests in an **isolated Docker sandbox**, refine their prompts, and then
**debug a deterministic bug injected into their own code**. Every assessment gets a **transparent,
rule-based score out of 100** and full **token-usage analytics**. Administrators manage challenges,
candidates and results, and export everything to **Excel**.

| | |
|---|---|
| Frontend | React 18 + Vite 5, Monaco Editor, Recharts, React Router |
| Backend | Python 3.11+ / FastAPI, SQLAlchemy 2, Alembic, Pydantic 2 |
| AI | Azure OpenAI GPT-4o through LangChain (`langchain-openai`), plus mock mode |
| Database | PostgreSQL 16 |
| Code execution | Docker containers (no network, read-only, CPU/memory/PID limits, timeouts) |
| Excel | openpyxl |
| Auth | JWT + bcrypt password hashing + role-based access control |

---
