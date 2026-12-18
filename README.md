# Portfolio Briefing Agent

![Testes](https://github.com/eduardoborgesbrandao/Agente_Investe/actions/workflows/testes.yml/badge.svg)

A daily agent that gathers market data for an investment portfolio from five public sources, asks Google Gemini for a structured briefing, and emails the result every morning.

![Example email with fictional data](docs/exemplo-email.png)

*Example email generated from fictional data.*

## How it works

```mermaid
flowchart LR
    C[carteira.json<br/>from a GitHub secret] --> Y[Yahoo Finance<br/>prices]
    C --> F[Fundamentus<br/>P/L, P/VP, DY]
    C --> N[Google News RSS<br/>3-day news]
    B[Banco Central SGS<br/>IPCA, Selic] --> X
    T[Tesouro Direto<br/>bond rates] --> X
    Y --> X[Context]
    F --> X
    N --> X
    X --> G[Gemini<br/>briefing]
    G --> H[HTML email]
    X -. failed source .-> H
```

1. **Collect.** Prices and daily change (Yahoo Finance), inflation and the Selic rate (Banco Central's SGS API), Treasury bond rates (Tesouro Direto), fundamentals for stocks and REITs (Fundamentus) and recent news per asset (Google News RSS).
2. **Analyze.** All data becomes one text context. Gemini receives it with a system prompt and classifies each asset as stable 🟢, attention 🟡 or alert 🔴, with a reason. If Gemini is overloaded (503) or rate-limited (429), the call is retried up to three times with growing waits before the report goes out without the analysis.
3. **Deliver.** An HTML email with tables and the analysis. The subject line is flagged when there is an alert or a failed source.

## Design decisions

- **The portfolio stays private in a public repo.** `carteira.json` and the prompt come from GitHub Secrets at run time. Actions logs of a public repository are visible to anyone, so by default the agent logs only counts and statuses, never tickers or the analysis (`LOG_DETALHADO=1` turns on full logs locally).
- **Failing loudly.** Each source reports its problems. They appear in a red box at the top of the email, and the Actions run turns red when the essentials fail (no prices, Gemini error or email not sent). One failing source never blocks the rest of the report.
- **Pure parsers.** Each source separates fetching from parsing, so the parsing logic is tested offline.

## Running it

**On GitHub Actions:** runs every day at 08:30 UTC and can be started manually from the Actions tab. Configure in *Settings → Secrets and variables → Actions*:

| Secret | What it is |
|---|---|
| `CARTEIRA_JSON` | Portfolio in the format of `carteira.example.json` |
| `PROMPT_TXT` | System prompt for the analysis (see `prompt.example.txt`) |
| `GEMINI_API_KEY` | Google AI Studio key |
| `SMTP_EMAIL`, `SMTP_PASSWORD`, `DEST_EMAIL` | Gmail sender (app password) and recipient |

Optional variable `GEMINI_MODEL` overrides the default model (`gemini-2.5-flash`).

**Locally:**

```bash
pip install -r requirements-dev.txt
cp carteira.example.json carteira.json
cp prompt.example.txt prompt.txt
echo "GEMINI_API_KEY=..." > .env
LOG_DETALHADO=1 python main.py      # without SMTP credentials the email is skipped
python -m pytest -q                 # tests run without network or keys
```

## Project structure

```
main.py                 orchestration and exit status
src/config.py           environment settings and public-safe logging
src/carteira.py         portfolio and prompt loading with validation
src/fontes/             one module per data source
src/contexto.py         builds the text context for the model
src/analise.py          Gemini call
src/relatorio.py        HTML email (escaped, with a failed-sources box)
src/envio.py            SMTP delivery
tests/                  pytest suite, runs on every push and pull request
```

## Tech stack

Python 3.11 · Google Gemini (`google-genai`) · yfinance · BeautifulSoup · feedparser · GitHub Actions (schedule, secrets, CI) · pytest

This project organizes public information for personal use. It is not investment advice.
