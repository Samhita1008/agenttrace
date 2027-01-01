# AgentTrace

**A lightweight, local-first debugging and execution recorder for AI agent workflows.**

AgentTrace gives developers a small API and dashboard for recording runs, steps, tool interactions, outputs, errors and durations. Instead of relying on scattered console logs, inspect a run as a readable execution timeline and quickly identify failed steps.

## Current capabilities

- Create and finish named agent runs.
- Record ordered task, LLM and tool steps with input/output payloads.
- Capture step status, error messages and duration in milliseconds.
- Persist execution history in a local SQLite database.
- Browse runs and inspect their steps in a browser dashboard.
- Load a built-in sample trace to try the interface immediately.

## Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn agenttrace.main:app --reload
```

Open http://127.0.0.1:8000. Click **Load sample trace** to create an example run. Interactive API documentation is available at http://127.0.0.1:8000/docs.

## API example

```bash
curl -X POST http://127.0.0.1:8000/api/runs \
  -H "Content-Type: application/json" \
  -d '{"name":"research-agent"}'
```

Use the returned `id` to add steps:

```bash
curl -X POST http://127.0.0.1:8000/api/runs/1/steps \
  -H "Content-Type: application/json" \
  -d '{"name":"Search web","kind":"tool","input":{"query":"agent tracing"},"output":{"results":3},"duration_ms":420}'
```

Finish a run with `POST /api/runs/1/finish` and body `{"status":"success"}` or `{"status":"failed","error":"..."}`.

## Project structure

```text
agenttrace/
  main.py          FastAPI endpoints and app setup
  store.py         SQLite persistence
  static/          Browser dashboard (HTML, CSS, JavaScript)
requirements.txt
```

## Scope and limitations

This is an early, single-user local prototype. It does not yet automatically instrument agent frameworks, redact secrets, support authentication, or provide multi-user/cloud storage. Integrations with LangChain, OpenAI Agents SDK and other runtimes are future work, not current features.

## License

MIT. See [LICENSE](LICENSE).
