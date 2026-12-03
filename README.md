# NextStep

Last updated: 2026-12-03

Offline-first, profile-aware opportunity discovery for students, job seekers,
farmers, senior citizens, and families.

NextStep helps a person answer:

- What government or public opportunity may fit my situation?
- Which scholarships, internships, jobs, training programs, or schemes are
  relevant to me?
- Why did it match or not match?
- Which answers are still unknown?
- Which documents and official links should I check next?
- What should I do next, and how can I track my progress?

NextStep is an informational helper. It does not replace an official
government portal, an application decision, or medical advice.

## Default demo login credentials

The local development database seeds these accounts automatically on startup:

| Account | Email | Password |
|---|---|---|
| Demo Citizen | `demo@nextstep.local` | `Demo@12345` |
| Student Demo | `student@nextstep.local` | `Student@12345` |

Use the **Sign in** button in the header. The **Name** field is only shown
when switching to account registration. These credentials are for local
testing only; change or remove them before any production deployment.

## What this project does

NextStep accepts a small profile without identity numbers:

- Age
- Education level
- Occupation
- Annual income
- State or region
- One or more needs
- Optional land ownership
- Optional disability status

It evaluates the profile against locally stored opportunity criteria using
deterministic rules. It returns:

- `ELIGIBLE` opportunities
- `POSSIBLY_ELIGIBLE` opportunities when an answer is missing
- `NOT_ELIGIBLE` opportunities when a confirmed rule fails
- Rule-by-rule reasons
- Required documents
- Official source links
- A plain-language explanation
- A practical action plan

### One-stop opportunity discovery

The **For me** experience groups possible matches into a single, browseable
workspace:

- Scholarships and education support
- Internships and apprenticeships
- Jobs and placements
- Training and skill-building programs
- Farmer schemes
- Senior support

The discovery response is based on the saved profile and keeps the reason for
each result visible. It does not silently rank or reject people with an
opaque AI score. Confirmed rule failures are shown as `NOT_ELIGIBLE`, while
missing information is shown as `POSSIBLY_ELIGIBLE` so the person knows what
to verify.

### Citizen workspace

Signed-in users can:

- Save and update their eligibility profile
- Reuse the profile for future checks
- Save opportunities for later
- Add opportunities to an application tracker
- Move tracker entries through `interested`, `preparing`, `submitted`,
  `in_review`, `completed`, and `closed`
- Store a next step and notes for each tracked opportunity

Workspace data is associated with the authenticated account and persists in
the configured database.

### Demo and preview experience

Visitors do not need an account to explore the interface. The browser UI
includes clearly labeled preview content for:

- The opportunity catalogue
- The personalized **For me** layout
- A sample action-plan checklist
- A sample saved profile
- Saved opportunities
- Application-tracker statuses and next steps

Preview records are display-only. They are never written to a real user
workspace. Signing in changes the workspace and discovery screens to use the
authenticated user's data.

The project also provides:

- A searchable health-awareness catalogue
- A responsive browser test UI
- A FastAPI JSON API
- An interactive “Ask NextStep” guide that uses Google Gemini (free tier) to explain a selected opportunity from its stored catalogue details, documents, criteria, and official source; saved profile fields are not automatically attached
- SQLite persistence through SQLAlchemy
- Local seed data for offline development
- Optional live catalogue synchronization
- Optional Gemini or Groq explanation rewriting
- Protected admin content-management routes
- Audit logs, request-size limits, rate limiting, and security headers
- Authenticated citizen workspace with saved profiles, saved opportunities,
  and application progress tracking
- Personalized discovery grouped into scholarships, internships, jobs,
  training, farmer schemes, and senior support
- Signed-out preview mode for evaluating the main product flows
- Responsive mobile, tablet, and desktop browser layouts

## Project status

### Implemented

- FastAPI application and API routing
- SQLite database and SQLAlchemy models
- Automatic local database creation
- Seed loading from `seed/opportunities.json` and `seed/health_topics.json`
- Deterministic eligibility engine
- Opportunity catalogue and filters
- Health topics and search
- Eligibility checking
- JSON and Markdown action plans
- Template explanations
- Optional AI adapters with deterministic fallback
- Gemini-grounded opportunity explanations, with the selected catalogue record supplied as untrusted reference data and a deterministic offline fallback
- Configured data synchronization with `SyncLog` records
- Admin sync and content-management routes
- Audit logging for admin actions
- Basic rate limiting and request body-size protection
- Browser UI
- API, service, validation, seed, accessibility, and UI tests
- Optional Playwright end-to-end test scaffold
- Browser smoke-tested preview flows for catalogue, discovery, action plan,
  and workspace

### Still requires human or production review

- Verify every government rule, document list, URL, and freshness date
- Confirm that each source is official and currently active
- Configure a production database and shared rate-limit storage
- Configure HTTPS and a production reverse proxy
- Install Playwright browsers for full browser E2E testing
- Perform full screen-reader and accessibility review
- Establish operational monitoring, backups, and alerting
- Replace or review demo credentials before exposing the deployment publicly
- Add a production migration strategy before changing existing database
  schemas in a multi-instance deployment

See [docs/CATALOGUE_VERIFICATION.md](docs/CATALOGUE_VERIFICATION.md) before
marking catalogue records as verified.

### AI Your Project Calls

**Google Gemini API** (`generateContent`) powers NextStep's contextual opportunity
guide and optional plain-language explanation rewriting. The guide retrieves one
active opportunity by its catalogue ID, then sends only that public record's
description, criteria, documents, source, and verification metadata to Gemini.
It does not automatically attach the user's saved eligibility profile for this
feature; user-entered chat messages are still sent normally. Gemini never
decides eligibility. The rule engine remains the source of truth.

## Architecture

```text
Browser UI
    |
    | same-origin HTTP requests
    v
FastAPI application
    |
    +-- routers/
    |     +-- health
    |     +-- opportunities
    |     +-- health topics
    |     +-- eligibility
    |     +-- plans
    |     +-- admin
    |     +-- auth
    |     +-- citizen workspace
    |
    +-- services/
    |     +-- deterministic matching
    |     +-- personalized discovery
    |     +-- explanations
    |     +-- AI adapters
    |     +-- synchronization
    |     +-- action plans
    |
    +-- SQLAlchemy
          |
          +-- SQLite by default
```

### Request flow

```text
Browser
  -> FastAPI route
  -> Pydantic validation
  -> authenticated user lookup (when required)
  -> SQLAlchemy session
  -> deterministic rules / catalogue service
  -> JSON response
```

Eligibility and discovery are deterministic. Optional AI is used only for
language rewriting and chatbot responses; it is not allowed to change an
eligibility status, add a document, or override a rule result.

Important directories:

```text
app/                  FastAPI backend
app/eligibility/      Rule engine and eligibility types
app/routers/          API route modules
app/schemas/          Pydantic request and response models
app/services/         Matching, plans, sync, AI, and catalogue services
data/                 Local SQLite database directory
docs/                 Operational and verification documentation
seed/                 Offline JSON catalogue data
tests/                Automated tests
tests/e2e/            Optional browser tests
ui/                   Browser test UI
```

## Requirements

### Required

- Git
- Python 3.12
- Internet access only for installing packages or using configured live-data
  and AI providers

The application itself works offline with the local seed data.

### Runtime libraries

Pinned runtime dependencies are listed in
[requirements.txt](requirements.txt):

- FastAPI
- Uvicorn
- Pydantic
- Pydantic Settings
- SQLAlchemy
- HTTPX
- python-dotenv
- Starlette
- AnyIO
- Greenlet
- supporting typing and HTTP packages

### Development and test libraries

Pinned development dependencies are listed in
[requirements-dev.txt](requirements-dev.txt):

- Pytest
- Pytest coverage
- Respx
- Coverage
- Packaging
- Pluggy
- Iniconfig

The optional Playwright E2E test imports Playwright only when it is installed.
It is not required for the normal backend test suite.

## Clone the repository

Replace the URL with your fork if you are working from a fork.

```powershell
git clone https://github.com/navadeepu1/Next_Step.git
cd Next_Step
```

## Deploy on Render

This repository includes a [`render.yaml`](render.yaml) Blueprint. In Render,
choose **New > Blueprint**, connect this repository, and apply the Blueprint.
It creates a Python web service with:

- Python 3.12, selected by `.python-version`
- Uvicorn bound to Render's `$PORT`
- `/api/v1/health` as the health check
- SQLite stored at `data/nextstep.db`
- Render-generated values for `AUTH_SECRET` and `ADMIN_API_KEY`
- `AI_PROVIDER=gemini` and `GEMINI_MODEL=gemini-3.8-flash` (provide your free-tier `GEMINI_API_KEY` when Render prompts for it)

The Blueprint uses Render's Free plan. Free web services do not provide
persistent disks, so SQLite data can be lost when the service restarts, spins
down, or redeploys. Use this setup for demos, not durable user data. Before
making the service public, review the generated admin key and replace the
seeded demo credentials, or remove the demo-user seeding in
[app/main.py](app/main.py). Configure `AUTH_SECRET` and `GEMINI_API_KEY` (from
Google AI Studio's free tier) for AI explanations and the chatbot, or set
`AI_PROVIDER=noop` for strictly offline template mode. Set `CORS_ORIGINS`
to the final frontend origin when the UI is hosted separately.

### Render deployment checklist

After the Blueprint is applied:

1. Open the service's **Environment** page and confirm generated secrets are
   present.
2. Confirm the deploy logs show Python 3.12.
3. Check that `DATABASE_URL` is `sqlite:///data/nextstep.db`.
4. Open `/api/v1/health` and confirm `status` and `database` are `ok`.
5. Test the browser UI, account registration, profile saving, discovery, and
   application tracker.
6. Replace or remove the local demo accounts before public launch.
7. Configure backups and decide how catalogue updates will be reviewed.

The Free service's filesystem is temporary and does not protect the SQLite
file across restarts or redeploys. Use a persistent database for data that
must survive.

To confirm the checkout:

```powershell
git status
git branch --show-current
```

## Windows setup

The following commands use PowerShell.

### 1. Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

If `py -3.12` is unavailable but `python` points to Python 3.12:

```powershell
python -m venv .venv
```

### 2. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation for the current user, run PowerShell as the
current user and use:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Upgrade packaging tools

```powershell
python -m pip install --upgrade pip
```

### 4. Install runtime dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5. Install development and test dependencies

```powershell
python -m pip install -r requirements-dev.txt
```

## Linux and macOS setup

```bash
git clone https://github.com/navadeepu1/Next_Step.git
cd Next_Step
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

## Configuration

Copy the example environment file:

### Windows

```powershell
Copy-Item .env.example .env
```

### Linux/macOS

```bash
cp .env.example .env
```

The application has safe development defaults. The most important settings
are:

| Variable | Default | Purpose |
|---|---|---|
| `APP_NAME` | `NextStep` | Application title |
| `APP_ENV` | `development` | Environment name |
| `DATABASE_URL` | `sqlite:///data/nextstep.db` | SQLAlchemy database URL |
| `CORS_ORIGINS` | empty | Comma-separated allowed origins |
| `ADMIN_API_KEY` | empty | Required for admin routes |
| `AI_PROVIDER` | `noop` (in code) / `gemini` (in `.env.example`) | `noop`, `gemini`, or `groq` |
| `GEMINI_API_KEY` | empty | Free-tier Gemini API key from Google AI Studio |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Gemini model for explanations and chatbot |
| `GROQ_API_KEY` | empty | Optional Groq API key |
| `GROQ_MODEL` | `openai/gpt-oss-20b` | Optional Groq chat-completion model |
| `AI_TIMEOUT_SECONDS` | `15` | AI request timeout |
| `AI_MAX_TOKENS` | `300` | Maximum generated explanation length |
| `AI_TEMPERATURE` | `0` | Generation randomness; `0` is deterministic |
| `AI_CACHE_TTL_SECONDS` | `86400` | Successful AI-cache lifetime; `0` never expires |
| `SYNC_ON_START` | `false` | Sync configured sources at startup |
| `DATA_SOURCE_URLS` | empty | Comma-separated JSON catalogue URLs |
| `ALLOWED_STATES` | All Indian state/UT codes plus `ALL` | Accepted profile state codes; override to restrict a deployment |
| `RATE_LIMIT_PER_MINUTE` | `60` | Per-client in-memory request limit |
| `REQUEST_BODY_LIMIT_BYTES` | `32768` | Maximum request body size |
| `SYNC_TIMEOUT_SECONDS` | `15` | Live-source request timeout |
| `AUDIT_LOG_RETENTION_DAYS` | `365` | Intended audit retention policy |
| `AUTH_SECRET` | development placeholder | Session/authentication configuration secret |
| `AUTH_SESSION_HOURS` | `24` | Authenticated session lifetime |

For open-ended chatbot answers and plain-language explanations, configure your free-tier Gemini API key before starting the server:

```powershell
Copy-Item .env.example .env
notepad .env
# Set AI_PROVIDER=gemini and GEMINI_API_KEY=your-free-tier-key
python -m uvicorn app.main:app --reload
```

Restart Uvicorn after changing `.env`; settings are loaded when the process
starts. If the chatbot header says “Offline help mode”, the server did not
load a Gemini or Groq API key and will intentionally return only built-in help
responses.

Never put a real key in `.env.example`, README files, screenshots, or chat
messages. Store keys only in the ignored local `.env` file or your hosting
provider's secret environment variables.

Never commit `.env`, API keys, or other credentials.

## Run the application locally

From the repository root, with the virtual environment activated:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Linux/macOS:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open the browser UI:

```text
http://127.0.0.1:8000/
```

If you open the `ui` folder with VS Code Live Server on port `5500`, the UI
automatically targets a backend running on `http://127.0.0.1:8000` and local
development CORS allows that origin. For another frontend port or backend
host, set `CORS_ORIGINS` and provide an API base before loading the script:

```html
<script>
  window.NEXTSTEP_API_BASE = "http://127.0.0.1:8000/api/v1";
</script>
<script src="/app.js?v=4"></script>
```

The recommended setup is still to open the UI from Uvicorn at
`http://127.0.0.1:8000/`, because the browser UI and API then use the same
origin.

The database and seed records are created automatically during application
startup. No migration command is required for a fresh local SQLite database.

### Run on another local device

To listen on all network interfaces:

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Then open `http://YOUR-COMPUTER-IP:8000/` from the other device. Only do this
on a trusted network and configure CORS/authentication appropriately.

### Stop the server

Press `Ctrl+C` in the terminal running Uvicorn.

## API documentation

When the server is running:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

## API endpoints

All API routes use the `/api/v1` prefix.

### Health

```text
GET /api/v1/health
```

### Citizen workspace API

After signing in, send the returned access token as a bearer token:

```text
GET    /api/v1/profile
PUT    /api/v1/profile
GET    /api/v1/discover
GET    /api/v1/saved-opportunities
POST   /api/v1/saved-opportunities/{opportunity_id}
DELETE /api/v1/saved-opportunities/{opportunity_id}
GET    /api/v1/applications
POST   /api/v1/applications
PATCH  /api/v1/applications/{application_id}
```

`GET /api/v1/profile` returns `404` until the account has saved a profile.
`GET /api/v1/discover` also requires a saved profile and returns grouped
sections containing only `ELIGIBLE` and `POSSIBLY_ELIGIBLE` results.

Example:

```powershell
$login = Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/v1/auth/login" `
  -Method Post `
  -ContentType "application/json" `
  -Body (@{ email = "demo@nextstep.local"; password = "Demo@12345" } | ConvertTo-Json)

$headers = @{ Authorization = "Bearer $($login.access_token)" }
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/v1/discover" `
  -Headers $headers
```

### Authentication API

```text
POST /api/v1/auth/register
POST /api/v1/auth/login
GET  /api/v1/auth/me
POST /api/v1/auth/logout
```

Registration and login return a bearer token. Store it only in a protected
client-side session mechanism appropriate for the deployment. The included
demo UI uses browser local storage for this development-oriented application;
review that choice before a high-security production launch.

The browser UI exposes these features under **My workspace**. Profile data is
stored per account, while saved opportunities and tracker entries remain
available after signing out and back in.

The UI also includes a signed-out preview mode so evaluators can explore the
catalogue, personalized opportunity layout, action-plan checklist, and
application tracker before creating an account. Preview records are labeled
and are never written to a user's workspace.

### Opportunities

```text
GET /api/v1/opportunities
GET /api/v1/opportunities/{opportunity_id}
```

Supported list query parameters:

- `category`
- `verified`
- `active`
- `limit`
- `offset`

Example:

```powershell
curl.exe "http://127.0.0.1:8000/api/v1/opportunities?category=job&active=true&limit=20"
```

### Health topics

```text
GET /api/v1/health-topics
GET /api/v1/health-topics/search?q=heat
GET /api/v1/health-topics/{topic_id}
```

### Eligibility

```text
POST /api/v1/eligibility/check
```

Example request:

```powershell
$profile = @{
  age = 20
  education_level = "undergraduate"
  occupation = "student"
  annual_income = 50000
  state = "PB"
  need = @("study", "work")
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/v1/eligibility/check" `
  -Method Post `
  -ContentType "application/json" `
  -Body $profile
```

### Action plans

JSON:

```text
POST /api/v1/plan
```

Markdown:

```text
POST /api/v1/plan?format=markdown
```

Both endpoints accept the same profile body as the eligibility endpoint.

The browser action-plan screen offers JSON checklist output and printable
Markdown output. When no profile has been submitted, it displays a labeled
sample checklist so the flow can be demonstrated without creating an account.

### Website chatbot

The browser UI includes an **Ask NextStep** chatbot in the lower-right corner.
It accepts free-text questions, not just the suggested prompts. With Gemini
(free tier) or Groq configured, it can answer general questions, explain
concepts, help draft or rewrite text, and explain how to use this website. For
NextStep questions it can describe eligibility checks, opportunities, health
topics, action plans, API documentation, and official catalogue links. It is not
a replacement for the eligibility endpoint, professional advice, or an official
application decision.

The API endpoint is:

```text
POST /api/v1/chat
```

## Live-data synchronization

Live synchronization is optional. The application remains usable with local
seed data and no configured source URLs.

### Supported source formats

A source URL may return either:

```json
[
  {
    "id": "example-job",
    "title": "Example job",
    "category": "job",
    "description": "Example description",
    "criteria": {"needs": ["work"]},
    "documents": [],
    "official_url": "https://example.gov/apply",
    "verified": false,
    "active": true
  }
]
```

or:

```json
{
  "opportunities": [],
  "health_topics": []
}
```

Invalid records are rejected individually. Successful and failed runs are
recorded in the `sync_logs` table. Synchronization does not automatically mark
records as verified.

### Configure sources

In `.env`:

```text
DATA_SOURCE_URLS=https://example.gov/catalogue.json,https://example.gov/health.json
SYNC_TIMEOUT_SECONDS=15
```

### Run sync at application startup

```text
SYNC_ON_START=true
```

### Trigger sync manually

Set an admin key first:

```text
ADMIN_API_KEY=replace-with-a-long-random-secret
```

Then call:

```powershell
curl.exe -X POST `
  "http://127.0.0.1:8000/api/v1/admin/sync" `
  -H "X-Admin-Api-Key: replace-with-a-long-random-secret"
```

## Admin content-management API

Admin routes require the `X-Admin-Api-Key` header and are disabled when
`ADMIN_API_KEY` is empty.

Available routes:

```text
POST   /api/v1/admin/sync
PUT    /api/v1/admin/opportunities/{id}
DELETE /api/v1/admin/opportunities/{id}
PUT    /api/v1/admin/health-topics/{id}
```

Admin changes and sync actions create rows in `audit_logs`.

For production, use a proper secret manager, HTTPS, role-based permissions,
and a shared audit/rate-limit store rather than relying only on a single
development API key and in-memory limiter.

## Gemini AI explanation workflow

For the complete setup and usage guide, see
[docs/AI_USAGE.md](docs/AI_USAGE.md).

The application always calculates eligibility with deterministic Python rules.
Google Gemini (or Groq) is used only after those rules finish, to rewrite an
already-generated explanation in simpler, respectful language and to power the
website chatbot. AI cannot add opportunities, change statuses, invent documents,
or override a rule result.

The workflow is:

```text
Profile request
    -> deterministic eligibility engine
    -> template explanation
    -> optional Gemini / Groq rewrite
    -> response with explanation_source = "ai" or "template"
```

AI is used in:

- `POST /api/v1/eligibility/check`
- `POST /api/v1/plan`
- `POST /api/v1/chat`

The chatbot sends the current question and at most eight recent messages to
the server. API keys remain server-side and are never exposed to the browser.

The health endpoint reports the active provider, selected model, and whether
the provider key is configured:

```text
GET /api/v1/health
```

The response includes fields similar to:

```json
{
  "ai_provider": "gemini",
  "ai_configured": true,
  "ai_model": "gemini-3.8-flash"
}
```

### Enable Gemini locally (free tier)

Put your free Google AI Studio key in your local `.env` file only. Do not put
it in `.env.example`, README files, source code, screenshots, or commits:

```text
AI_PROVIDER=gemini
GEMINI_API_KEY=your-free-tier-gemini-key
GEMINI_MODEL=gemini-3.8-flash
AI_TIMEOUT_SECONDS=15
AI_MAX_TOKENS=300
AI_TEMPERATURE=0
AI_CACHE_TTL_SECONDS=86400
```

Restart Uvicorn after changing `.env` because settings are loaded when the
application starts:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Verify configuration without exposing the key:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health |
  Select-Object ai_provider, ai_configured, ai_model
```

If `ai_configured` is `false`, check that `AI_PROVIDER=gemini` is present and
that `GEMINI_API_KEY` is set in the same environment used to launch Uvicorn.

### Gemini request behavior

The application sends a request to Google's `generateContent` endpoint with:

- `x-goog-api-key: <key>` header
- The configured `GEMINI_MODEL` (`gemini-3.8-flash` by default)
- A protected `system_instruction`
- The deterministic explanation or chat prompt in `contents`
- `AI_TEMPERATURE` (`generationConfig.temperature`)
- `AI_MAX_TOKENS` (`generationConfig.maxOutputTokens`)
- `AI_TIMEOUT_SECONDS`

Only the generated text is returned. The secret key is never included in an
API response, database cache value, audit record, or application log.

### Cache and fallback behavior

Successful responses are stored in the `ai_cache` table using a SHA-256 key
derived from the provider, model, and prompt. The API key itself is never part
of the cache key. Repeated identical requests within
`AI_CACHE_TTL_SECONDS` reuse the cached result and do not call the provider again.

The deterministic template is returned when:

- `AI_PROVIDER=noop`
- The selected provider key is empty
- The provider returns an HTTP error
- The request times out
- The provider returns malformed or empty content
- The configured provider is unsupported

In all fallback cases the API remains functional and returns
`explanation_source: "template"`.

The default offline mode is deterministic template output:

```text
AI_PROVIDER=noop
```

To enable Gemini (free tier):

```text
AI_PROVIDER=gemini
GEMINI_API_KEY=your-key
GEMINI_MODEL=gemini-3.8-flash
```

To enable Groq:

```text
AI_PROVIDER=groq
GROQ_API_KEY=your-key
```

Never use a key that has been pasted into a public file or chat. Revoke
exposed keys in Google AI Studio or the Groq console and create a replacement.

## Run the test suite

Run all standard tests:

```powershell
pytest
```

Equivalent explicit command:

```powershell
python -m pytest
```

The suite covers:

- Eligibility rules
- Eligibility API
- Opportunity API
- Health-topic API
- Action plans
- Input validation
- Seed loading
- Synchronization and `SyncLog`
- Admin authentication and content updates
- AI fallback behavior
- UI shell delivery
- Basic UI accessibility structure

### Coverage

```powershell
pytest --cov=app --cov-report=term-missing
```

### Python compilation check

```powershell
python -m compileall -q app tests
```

### JavaScript syntax check

If Node.js is installed:

```powershell
node --check ui\app.js
```

## Optional browser end-to-end testing

The browser test is in
[tests/e2e/test_ui_playwright.py](tests/e2e/test_ui_playwright.py).

Install Playwright:

```powershell
python -m pip install playwright
python -m playwright install chromium
```

Start the application in another terminal:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Run the browser test:

```powershell
pytest -m e2e tests/e2e
```

Use another server URL if needed:

```powershell
$env:NEXTSTEP_BASE_URL = "http://127.0.0.1:8000/"
pytest -m e2e tests/e2e
```

The normal `pytest` command skips this optional test if Playwright is not
installed.

## Database and local data

Default database:

```text
data/nextstep.db
```

The application creates the `data` directory and tables automatically.

Seed files:

- `seed/opportunities.json`
- `seed/health_topics.json`

The current seed catalogue contains opportunities across scholarships,
internships, jobs, training-related pathways, farmer schemes, and senior
support, along with health-awareness topics for students, farmers, seniors,
and urgent-care education. Seed records are inserted when missing; existing
records are not overwritten on startup. This lets a persistent Render
database receive newly added seed records without discarding existing
admin-managed content.

The main persisted tables include:

| Table | Purpose |
|---|---|
| `users` | Registered accounts |
| `auth_sessions` | Hashed bearer-session tokens |
| `user_profiles` | Saved eligibility profile per account |
| `saved_opportunities` | User shortlist |
| `application_tracker` | User application status, notes, and next step |
| `opportunities` | Opportunity catalogue |
| `health_topics` | Health-awareness catalogue |
| `sync_logs` | Live-source synchronization history |
| `audit_logs` | Admin action history |

To use a different SQLite file for a test or local run:

```powershell
$env:DATABASE_URL = "sqlite:///data/nextstep-local.db"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

To use another SQLAlchemy-compatible database, set `DATABASE_URL` to the
appropriate SQLAlchemy URL and verify the deployment database behavior before
production use.

## Security and privacy

Current protections include:

- Pydantic request validation
- Standardized JSON error envelopes
- Security response headers
- Configurable CORS
- Request body-size limit
- Per-client development rate limiting
- Admin API-key protection
- Admin audit records
- Account-scoped profile persistence
- Deterministic eligibility decisions
- AI fallback to templates

Important production responsibilities:

- Do not use a weak or shared admin key.
- Do not expose the development server directly to the public internet.
- Put the application behind HTTPS and a reverse proxy.
- Use a shared rate limiter for multiple application instances.
- Use a production-grade database and migration tool when scaling beyond the
  single-instance SQLite deployment.
- Rotate credentials and store them outside source control.
- Back up the database.
- Review all catalogue records against official sources.
- Keep health content informational and medically responsible.

## Troubleshooting

### `python` or `py` is not recognized

Install Python 3.12 and ensure the Python Launcher or Python executable is on
PATH. Then recreate the virtual environment.

### `pytest` is not recognized

Activate `.venv` and install development dependencies:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
```

### Port 8000 is already in use

Use another port:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Then open `http://127.0.0.1:8001/`.

### The UI loads but shows `API unavailable`

Confirm that the browser URL and server URL use the same host and port. Then
check:

```powershell
Invoke-WebRequest http://127.0.0.1:8000/api/v1/health
```

If the UI is running through Live Server, make sure Uvicorn is also running
on port `8000`. A browser `Failed to fetch` message means the browser could
not connect to the API at all; it is different from an API response such as
`401`, `422`, or `500`. Open the browser developer tools and check the
Network tab for the exact request URL. For a separate frontend origin,
configure its full origin in `CORS_ORIGINS`.

### Admin returns `401`

Confirm that `ADMIN_API_KEY` is set in the environment used to launch Uvicorn
and that the request header is exactly:

```text
X-Admin-Api-Key: <same configured value>
```

Restart the server after changing `.env`.

### Synchronization rejects records

Check the source JSON against the schemas in
[app/schemas/opportunity.py](app/schemas/opportunity.py) and
[app/schemas/health.py](app/schemas/health.py). Inspect the `sync_logs` table
and correct invalid fields, categories, URLs, or timestamps.

## Useful commands

Install everything needed for normal development:

```powershell
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

Run the app:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Run tests:

```powershell
python -m pytest
```

Check syntax and patch formatting:

```powershell
python -m compileall -q app tests
git diff --check
```

Check repository status:

```powershell
git status --short
```

## License and external sources

Review the repository's license and attribution requirements before
redistributing the project or catalogue data. Government portal URLs and
content remain subject to their own terms and should be manually verified.
