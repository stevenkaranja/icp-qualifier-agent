"""
config.py — ICP criteria and Claude settings for icp-qualifier-agent.
"""

CLAUDE_MODEL = "claude-sonnet-4-5"
CLAUDE_MAX_TOKENS = 800

MAX_PAGE_CHARS = 6000  # truncate scraped site text before sending to Claude
REQUEST_TIMEOUT_SECS = 20

# Same ICP definition used across the GTM portfolio (see crm-lead-router/config.py)
ICP_INDUSTRIES = [
    "SaaS", "Software", "Technology", "FinTech", "Financial Services",
    "Healthcare Technology", "E-commerce", "Logistics",
    "Telecommunications", "Professional Services", "Marketing", "Consulting",
]

ICP_SIGNALS = [
    "raised funding (seed through Series B)",
    "actively hiring for sales, marketing, or RevOps roles",
    "mentions a CRM (HubSpot, Salesforce) or GTM tooling on the site",
    "targets B2B customers",
    "operating in or expanding into Africa",
]

SCORE_TIERS = {
    "Strong Fit": 76,
    "Possible Fit": 51,
    "Weak Fit": 26,
    "No Fit": 0,
}

SYSTEM_PROMPT = f"""You are a GTM qualification analyst. Given the scraped text of a \
company's website, score how well the company matches our Ideal Customer Profile (ICP).

ICP industries: {", ".join(ICP_INDUSTRIES)}
Positive signals to look for: {"; ".join(ICP_SIGNALS)}

Respond with ONLY valid JSON, no markdown fences, matching this schema:
{{
  "match_score": <integer 0-100>,
  "tier": "<Strong Fit | Possible Fit | Weak Fit | No Fit>",
  "industry_detected": "<best guess at the company's industry>",
  "signals_found": ["<signal 1>", "<signal 2>", ...],
  "reasoning": "<2-3 sentence explanation grounded in the page text>"
}}

Tier thresholds: Strong Fit >= 76, Possible Fit >= 51, Weak Fit >= 26, No Fit < 26.
Base match_score strictly on evidence in the page text — do not assume signals that \
aren't stated or clearly implied.
"""
