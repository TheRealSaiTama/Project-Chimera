# CHIMERA

Build microservices from a sentence. Plan it. Code it. Wire it. Draw it. Run it.

Chimera is a multi‑headed AI software smith. Give it an intent like “Validate emails and notify me when they’re real.” and it decomposes the idea into services, generates code artifacts, weaves a docker‑compose, sketches an architecture graph, and persists state so you can iterate. It’s opinionated, fast, and a little bit feral.


## Why Chimera

- Multi‑agent pipeline that actually ships files, not vibes
- From intent → plan → code → orchestration in one run
- Stateful: resumes from `chimera_state.json`, iterates safely
- Generates runnable microservices + `docker-compose.yml`
- Visualizes dependencies as a graph PNG


## What’s Inside (Repo Tour)

- Core
  - `chimera_core.py` — The conductor. Orchestrates agents, persists state, draws graphs, generates system files.
  - `main.py` — Minimal FastAPI sample with `/api/v1/notify` used in examples.
  - `chimera_state.json` — Saved system state for iterative builds.
  - `notifier_architecture.png` — Example architecture image (for inspiration).

- Demo microservices (ready to run or remix)
  - `email_validator_service/` — Flask service exposing `POST /api/v1/validate_email` returning `{ valid: boolean }`.
  - `email_validator/` — Flask + `email-validator` library with allow‑list support and `/validate` endpoint.
  - `notifier/` — Simple notifier service (Flask app by default; a FastAPI variant also exists in `main.py`).
  - `todo_service/` — FastAPI CRUD‑lite todo service on port 8000.

- Ops
  - `docker-compose.yml` — Orchestrates the demo services.
  - `Dockerfile` — Runs the root FastAPI sample.

- Tests
  - `test_chimera.py` — Sanity import + object construction.
  - `test_state.py` — Save/load state round‑trip.


## How It Works (Heads of the Chimera)

- Model Selector — Fetches a curated roster from OpenRouter; prompts you to choose. Falls back to `google/gemma-7b-it` if offline.
- Planner — Breaks your intent into atomic steps: `CREATE_NODE`, `MODIFY_NODE`, `GENERATE_SYSTEM_FILE`.
- Coder — Emits raw file contents per artifact for each service.
- Refactorer — Takes a target service and an intent, rewrites the code holistically.
- Weaver — Generates `docker-compose.yml` from the services in state.
- Sentinel — Static analysis placeholder. Today: stub. Tomorrow: bite.
- State + Graph — Saves everything in `chimera_state.json` and draws a dependency graph using NetworkX → PNG.


## Quick Start

Prerequisites:

- Python 3.9+
- `pip`
- (Optional) Docker 24+
- A Groq API key for LLM access via the OpenAI client: set `GROQ_API_KEY` in your environment

Install core dependencies (for Chimera itself):

```
pip install networkx matplotlib openai requests fastapi uvicorn
```

Run the Chimera conductor (interactive):

```
export GROQ_API_KEY=...  # required for model calls
python chimera_core.py
# 1) Pick a model from the curated list
# 2) Describe the desired system state (e.g., "Create a Flask email validator and a notifier; wire them.")
# 3) Watch artifacts appear under service‑named folders, and docker‑compose generated.
```

You’ll see:

- New service folders (e.g., `email_validator_service/`)
- Code artifacts (e.g., `app.py`, `requirements.txt`, `Dockerfile`)
- `docker-compose.yml` at the root
- A graph image like `<service>_architecture.png`
- Updated `chimera_state.json`


## Run the Demo Services

Option A — Docker Compose (easy, ports vary per service):

```
docker compose up -d --build
```

After it warms up, try requests like:

```
# Email validator (regex‑based, Flask)
curl -s -X POST http://localhost:5000/api/v1/validate_email \
  -H 'Content-Type: application/json' \
  -d '{"email":"user@example.com"}'

# Notifier (Flask app.py variant), logs a message
curl -s -X POST http://localhost:8000/notify \
  -H 'Content-Type: application/json' \
  -d '{"message":"Hello from Chimera"}'

# Todo service (FastAPI)
curl -s -X POST http://localhost:5002/todos \
  -H 'Content-Type: application/json' \
  -d '{"title":"Buy groceries","description":"Milk, Bread, Eggs"}'
```

Notes:

- Some demo services also include standalone Dockerfiles with different default ports (e.g., `email_validator` uses 8080). The root compose maps: `email_validator_service:5000`, `email_validator:5001→5000`, `notifier:8000`, `todo_service:5002→5000`.
- If a service doesn’t respond, check its `Dockerfile`/env for the correct port and framework (some folders include both Flask and FastAPI variants).

Option B — Run locally without Docker (explicit ports):

```
# Email validator (Flask, regex)
python email_validator_service/app.py  # default :5000

# Notifier (Flask)
python notifier/app.py                 # default :5000

# Todo service (FastAPI)
uvicorn todo_service.main:app --reload --port 8000

# Email validator with the email‑validator lib (Flask)
python email_validator/app.py          # default :8080
```


## API Sketches

- Email Validation (regex service)
  - `POST /api/v1/validate_email` → `{ "valid": true|false }`

- Notifier (Flask default)
  - `POST /notify` → `{ "status": "sent", "target": "default" }`
  - `GET /healthz` → `{ "status": "ok" }`

- Todo Service (FastAPI)
  - `POST /todos` `{ title, description?, completed? }` → `201` + todo
  - `GET /todos` → list of todos
  - `GET /todos/{id}` → todo or `404`


## Configuration & Environment

- LLM access
  - `GROQ_API_KEY` — required by `chimera_core.py` (OpenAI client pointing at Groq).
  - The model list is fetched from OpenRouter without a token; networking required.
  - Curated models live in `TRUSTED_MODELS` inside `chimera_core.py`.

- Services
  - `notifier/.env` and `email_validator/config.env` contain sample knobs.
  - Ports differ per framework; verify `EXPOSE` and app defaults before mapping.


## Developing

Run light checks without a full test harness:

```
python test_chimera.py
python test_state.py
```

Useful entry points:

- `generate_architectural_node(intent, model)` — Returns an in‑memory node with artifacts.
- `save_system_state(state)` / `load_system_state()` — Persist/restore build state.
- `create_graph_visualization(node)` — Emits a PNG diagram for a node’s deps.


## Design Notes

- Files on disk are the source of truth. Agents speak raw code and raw YAML — no markdown fences.
- The Refactorer is holistic: it rewrites the entire target file in one shot to avoid drift.
- Plans are conservative: a service directory equals a node name; artifacts go beneath it.
- The Weaver keeps service discovery simple: container names become hostnames in compose.


## Sharp Edges (On Purpose)

- Not all demos use the same framework. This is by design — it stress‑tests the weave.
- Ports and Dockerfiles don’t always align; adjust `ports:` or envs for your setup.
- The Sentinel is a stub. It will grow teeth (lint, SCA, contract checks) later.


## Roadmap

- Sentinel: static analysis + contract tests
- First‑class prompts and guardrails per agent
- Compose healthchecks and dependencies by default
- Pluggable artifact templates (e.g., DB + migrations)


## Attribution

Chimera talks to LLMs using the OpenAI client aimed at Groq (`base_url=https://api.groq.com/openai/v1`). Model discovery consults OpenRouter. Huge thanks to the open‑source ecosystems around Flask, FastAPI, NetworkX, and Matplotlib.


## License

No license file is included at the root. If you need one, say the word — MIT is common for templates like this.


— Happy summoning.

