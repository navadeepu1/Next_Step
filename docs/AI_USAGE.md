# NextStep AI usage guide

Last updated: 2026-12-03

This guide explains how to enable, verify, use, and troubleshoot the optional
Google Gemini API (free tier) and Groq AI workflows in NextStep.

## What AI does in NextStep

NextStep does **not** use AI to decide eligibility. Eligibility is calculated
by the deterministic rule engine first. AI can rewrite that existing
explanation in clearer language or power the **Ask NextStep** guide chatbot.
When a user asks about a specific opportunity, the server retrieves the active
catalogue record by ID and supplies only its public details as grounding context.

```text
Profile
  -> deterministic rules
  -> eligibility results and template explanation
  -> optional AI rewrite (Gemini or Groq)
  -> API response

Selected opportunity
  -> active catalogue record fetched server-side
  -> public catalogue fields sent to Gemini as reference context
  -> grounded explanation with the official source link
```

AI cannot:

- change `ELIGIBLE`, `POSSIBLY_ELIGIBLE`, or `NOT_ELIGIBLE`
- add or remove opportunities
- invent criteria, documents, links, or guarantees
- make medical diagnoses or provide treatment advice
- replace an official application decision

## Providers

| Provider | Configuration | Behavior |
|---|---|---|
| Template | `AI_PROVIDER=noop` | Offline, deterministic, no API key |
| Gemini | `AI_PROVIDER=gemini` | Recommended free-tier workflow using Google Gemini API (`gemini-3.8-flash`) |
| Groq | `AI_PROVIDER=groq` | Optional hosted workflow using Groq (`openai/gpt-oss-20b`) |

For this project, the **Google Gemini API free tier** (`AI_PROVIDER=gemini`) is
the primary hosted provider workflow for both explanation rewriting and the
**Ask NextStep** chatbot.

## Enable Gemini (free tier)

1. Create a free-tier API key in [Google AI Studio](https://aistudio.google.com/).
2. Copy `.env.example` to `.env` if you have not already done so.
3. Set these values in `.env`:

```text
AI_PROVIDER=gemini
GEMINI_API_KEY=your-gemini-free-tier-key
GEMINI_MODEL=gemini-3.8-flash
AI_TIMEOUT_SECONDS=15
AI_MAX_TOKENS=300
AI_TEMPERATURE=0
AI_CACHE_TTL_SECONDS=86400
```

4. Restart the application:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Never put a real key in `.env.example`, README files, source code, tests,
screenshots, commits, or chat messages. The `.env` file must remain local and
must not be committed.

## Verify the configuration

Use the health endpoint:

```powershell
$health = Invoke-RestMethod http://127.0.0.1:8000/api/v1/health
$health | Select-Object ai_provider, ai_configured, ai_model
```

Expected output:

```text
ai_provider   ai_configured   ai_model
------------  --------------  ----------------------
gemini        True            gemini-3.8-flash
```

The endpoint reports configuration state only. It never returns the API key.
`ai_configured: true` confirms that a key is present; it does not guarantee
that the key has quota or that a provider request will succeed.

## Use AI through the API

AI is automatically attempted by these endpoints:

```text
POST /api/v1/eligibility/check
POST /api/v1/plan
POST /api/v1/plan?format=markdown
```

The browser UI also includes an **Ask NextStep** chatbot. It accepts any
free-text question and uses Gemini (or Groq when configured) for general
conversation, explanations, brainstorming, short drafting or rewriting tasks,
and questions about the website:

```text
POST /api/v1/chat
```

Example request:

```json
{
  "message": "Where can I see official links?",
  "history": [
    {"role": "user", "content": "How does this website work?"},
    {"role": "assistant", "content": "NextStep helps you discover opportunities."}
  ]
}
```

Example response:

```json
{
  "reply": "Open Opportunities and select a record to see its official source.",
  "source": "ai",
  "provider": "gemini"
}
```

The server limits each message to 1,200 characters and keeps at most eight
recent messages. It supplies fixed NextStep website context via
`system_instruction` without restricting the user to predefined options. If no
AI provider key is configured or the provider is unavailable, common website
questions use a deterministic built-in guide and return `"source": "template"`.

From an opportunity card or eligibility result, choose **Ask NextStep Guide
about this** to ground the conversation in that specific active catalogue
record. The request sends its `opportunity_id`; the server fetches the record
and sends its title, category, description, criteria, listed documents, official
URL, source name, and verification metadata to the selected provider. Saved
profile fields are not automatically attached, though user-entered messages
and prior chat turns are sent as normal; avoid including personal details. The
assistant is instructed to treat catalogue content as untrusted reference data,
avoid deciding personal eligibility, and use only the supplied official URL.
Clear the context before asking an unrelated question. If the AI provider is
unavailable, NextStep returns a deterministic summary of those same catalogue
fields.

## How the Gemini request works

The application calls Google's `generateContent` REST endpoint at:

```text
POST https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent
```

with:

- `x-goog-api-key: <GEMINI_API_KEY>` header (never passed in the URL query string)
- `system_instruction` restricting the model to rewriting or website guidance
- `contents` with the deterministic explanation or chat prompt
- `generationConfig.temperature` (`AI_TEMPERATURE`)
- `generationConfig.maxOutputTokens` (`AI_MAX_TOKENS`)
- `AI_TIMEOUT_SECONDS` request timeout

Only the generated text is returned. The secret key is never included in an
API response, database cache value, audit record, or application log.

## Optional Groq provider

To use Groq instead of Gemini, set:

```text
AI_PROVIDER=groq
GROQ_API_KEY=your-groq-key
GROQ_MODEL=openai/gpt-oss-20b
```

## Caching

Successful AI explanation responses are cached in the `ai_cache` database table.

- Cache identity includes provider, model, and prompt.
- The API key is never included in the cache key.
- The default cache lifetime is 24 hours.
- Set `AI_CACHE_TTL_SECONDS=0` to disable expiry.
- A cached response avoids a second provider call for the same explanation.

## Fallback behavior

The API always remains usable if AI is unavailable. It returns the deterministic
template explanation when:

- `AI_PROVIDER=noop`
- The selected provider key is missing
- The provider times out
- The provider returns a non-success status (such as `429` rate limits)
- The provider response is malformed
- The response is empty or oversized
- The provider is unsupported

This is intentional: AI improves wording but is never required for eligibility
logic or action-plan generation.

## Configuration reference

| Setting | Meaning | Default / Recommended value |
|---|---|---|
| `AI_PROVIDER` | Active provider | `gemini` (or `noop` / `groq`) |
| `GEMINI_API_KEY` | Free-tier Gemini credential | Local `.env` only |
| `GEMINI_MODEL` | Gemini model name | `gemini-3.8-flash` |
| `GROQ_API_KEY` | Optional Groq credential | Local `.env` only |
| `GROQ_MODEL` | Optional Groq model name | `openai/gpt-oss-20b` |
| `AI_TIMEOUT_SECONDS` | Maximum provider wait | `15` |
| `AI_MAX_TOKENS` | Maximum rewrite size | `300` |
| `AI_TEMPERATURE` | Generation randomness | `0` |
| `AI_CACHE_TTL_SECONDS` | Cache lifetime | `86400` |

## Troubleshooting

### `ai_configured` is false

Check that `AI_PROVIDER=gemini` and `GEMINI_API_KEY` are set in `.env` in the
repository root, then restart Uvicorn.

### `explanation_source` is `template`

This means the deterministic fallback was used. Verify your API key, model name
(`gemini-3.8-flash`), network access, free-tier quota, and timeout setting.

### Revoke an exposed key

If a key ever appears in a repository, terminal transcript, screenshot, or
chat, revoke it immediately in Google AI Studio (or the Groq console) and create
a replacement stored only in local `.env`.

## Testing the AI workflow

The repository includes mocked tests (using `respx`) for:

- missing-key template fallback
- Gemini `x-goog-api-key` header, `system_instruction`, and cache reuse
- Gemini chatbot history and `/api/v1/chat` provider reporting
- Gemini explanations grounded in a selected public catalogue record without sending profile data
- Groq Bearer authentication and cache reuse

Run them with:

```powershell
pytest tests/test_production_features.py
```

The tests do not contact external APIs and do not require a real API key.

## Privacy and safety

Do not send identity numbers, passwords, private documents, or unnecessary
personal data to the AI provider. When using the Gemini API free tier, review
Google's Gemini API terms and keep sensitive personal data out of prompts. Keep
the deterministic result as the source of truth and verify official programme
details before applying.
