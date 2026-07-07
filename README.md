# ICP Qualifier Agent

Point it at a company's website and get back an Ideal Customer Profile (ICP) match score 0–100, a fit tier, the industry it detected, the specific signals it found, and a short reasoning trail — all grounded in the actual page text, not guessed.

Built as a small Claude agent: scrape the site, hand the text to Claude with a strict ICP rubric, get back structured JSON. Ships with a `--demo` mode that runs fully offline against a bundled sample company, so you can see real output before wiring up an API key.

---

## How it works

```
Company website URL
        │
        ▼
┌───────────────────────┐
│  requests + BeautifulSoup │  fetch page, strip nav/script/footer,
│  (extract_page_text)      │  keep title + meta description + body text
└───────────┬───────────────┘
            ▼
┌───────────────────────┐
│  Claude (claude-sonnet-4-5) │  scores against the ICP rubric in config.py,
│                              │  returns strict JSON (score, tier, signals, why)
└───────────┬───────────────┘
            ▼
     Printed report + optional --output JSON
```

---

## Setup

```bash
git clone https://github.com/stevenkaranja/icp-qualifier-agent.git
cd icp-qualifier-agent
pip install -r requirements.txt
cp .env.example .env   # fill in ANTHROPIC_API_KEY
```

---

## Usage

### Try it offline first (no API key needed)

```bash
python qualify.py --demo
```

### Qualify a real company

```bash
python qualify.py --url https://example-company.com
```

```
usage: qualify.py [-h] [--url URL] [--demo] [--output OUTPUT]

  --url       Company website URL to qualify
  --demo      Run offline using the bundled sample site/result
  --output    Save the result JSON to this path
```

---

## ICP Rubric

Defined in `config.py` — industries, positive signals, and tier thresholds:

| Tier | Score |
|---|---|
| Strong Fit | 76 – 100 |
| Possible Fit | 51 – 75 |
| Weak Fit | 26 – 50 |
| No Fit | 0 – 25 |

Signals Claude looks for: recent funding (seed–Series B), active GTM/RevOps hiring, named CRM/GTM tooling on the site, a B2B customer base, and Africa market presence — same ICP definition used across the GTM portfolio (see `crm-lead-router`).

---

## Sample Output

Running `python qualify.py --demo` against the bundled fixture (a fictional fintech, Ledgerly):

```
[DEMO MODE] Using bundled sample_site.html — no network or Claude calls made.

=======================================================
  ICP QUALIFICATION — sample_site.html (Ledgerly, demo fixture)
=======================================================
  Match Score : 88/100
  Tier        : Strong Fit
  Industry    : FinTech / B2B SaaS (accounting software)
  Signals found:
    - Raised a $2.1M seed round in early 2026
    - Actively hiring for Account Executive and RevOps Manager roles
    - Explicitly integrates with HubSpot and Salesforce
    - B2B customer base (SME businesses)
    - Operating in and expanding across East Africa (Kenya, Uganda, Tanzania)

  Reasoning: Ledgerly hits every ICP signal: recent seed funding, active
  GTM hiring, named CRM integrations, a clear B2B SME customer base, and
  East African market focus. Industry (fintech/B2B SaaS) is a direct ICP
  match.
=======================================================
```

---

## Architecture

```
icp-qualifier-agent/
├── qualify.py           # CLI: fetch site → extract text → Claude scoring → report
├── config.py              # ICP rubric (industries, signals, tiers), Claude settings
├── sample_site.html       # Bundled fixture site for --demo mode
├── sample_result.json     # Bundled fixture result for --demo mode
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Limitations & Notes

- Only reads what's on the page — no crawling of subpages (careers, pricing, blog) in this version, so a signal that only appears on `/careers` won't be picked up unless it's linked or summarized on the fetched page.
- JS-rendered sites (client-side React/Vue apps with no server-rendered content) will return thin or empty text — this uses plain `requests`, not a headless browser.
- Claude is instructed to ground scores in evidence and not assume signals — but it's still a single LLM call per company, not a deterministic rule engine. Treat the score as a fast triage signal, not a final verdict.
- `--demo` mode exists so this is safe to explore without spending Anthropic API credits.

---

## Stack

- **Python 3.11+**
- **Anthropic Claude** — `claude-sonnet-4-5` for ICP scoring
- **requests / BeautifulSoup4** — page fetch + text extraction
- **python-dotenv**

---

## Part of the Datastag GTM Portfolio

This project is published as part of [stevenkaranja/gtm-portfolio-tracker](https://github.com/stevenkaranja/gtm-portfolio-tracker) — a collection of GTM automation and data science tools.
