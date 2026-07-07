#!/usr/bin/env python3
"""
qualify.py — Read a company website and output an ICP (Ideal Customer Profile)
match score via a Claude agent.
"""

import argparse
import json
import os
import re
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

from config import CLAUDE_MAX_TOKENS, CLAUDE_MODEL, MAX_PAGE_CHARS, REQUEST_TIMEOUT_SECS, SYSTEM_PROMPT

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")


def extract_page_text(html: str) -> str:
    """Pull title, meta description, and visible body text from raw HTML."""
    soup = BeautifulSoup(html, "html.parser")

    parts = []
    if soup.title and soup.title.string:
        parts.append(f"Title: {soup.title.string.strip()}")

    meta_desc = soup.find("meta", attrs={"name": "description"})
    if meta_desc and meta_desc.get("content"):
        parts.append(f"Description: {meta_desc['content'].strip()}")

    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()

    body_text = soup.get_text(separator="\n")
    body_text = re.sub(r"\n\s*\n+", "\n", body_text).strip()
    parts.append(body_text)

    text = "\n".join(parts)
    return text[:MAX_PAGE_CHARS]


def fetch_website(url: str) -> str:
    headers = {"User-Agent": "Mozilla/5.0 (icp-qualifier-agent)"}
    try:
        resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECS)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"[ERROR] Failed to fetch {url}: {e}")
        sys.exit(1)
    return extract_page_text(resp.text)


def load_demo_page() -> str:
    with open("sample_site.html", "r", encoding="utf-8") as f:
        return extract_page_text(f.read())


def call_claude_icp_score(page_text: str) -> dict:
    from anthropic import Anthropic

    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=CLAUDE_MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": page_text}],
    )
    raw = message.content[0].text.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print(f"[ERROR] Claude did not return valid JSON:\n{raw}")
        sys.exit(1)


def load_demo_result() -> dict:
    with open("sample_result.json", "r", encoding="utf-8") as f:
        return json.load(f)


def print_result(url: str, result: dict):
    print("\n" + "=" * 55)
    print(f"  ICP QUALIFICATION — {url}")
    print("=" * 55)
    print(f"  Match Score : {result['match_score']}/100")
    print(f"  Tier        : {result['tier']}")
    print(f"  Industry    : {result.get('industry_detected', 'n/a')}")
    print("  Signals found:")
    for signal in result.get("signals_found", []):
        print(f"    - {signal}")
    print(f"\n  Reasoning: {result.get('reasoning', '')}")
    print("=" * 55)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Read a company website and score its ICP fit via Claude."
    )
    parser.add_argument("--url", help="Company website URL to qualify")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline using the bundled sample site/result — no API calls made",
    )
    parser.add_argument("--output", help="Save the result JSON to this path")
    return parser.parse_args()


def main():
    args = parse_args()

    if not args.demo and not args.url:
        print("[ERROR] --url is required (or pass --demo to run offline).")
        sys.exit(1)

    if args.demo:
        print("[DEMO MODE] Using bundled sample_site.html — no network or Claude calls made.")
        url_label = "sample_site.html (Ledgerly, demo fixture)"
        result = load_demo_result()
    else:
        print(f"[INFO] Fetching {args.url}")
        page_text = fetch_website(args.url)

        if not ANTHROPIC_API_KEY:
            print("[ERROR] ANTHROPIC_API_KEY must be set in the environment or .env file.")
            print("        (Or run with --demo to try it offline first.)")
            sys.exit(1)

        print(f"[INFO] Scoring ICP fit via Claude ({CLAUDE_MODEL})...")
        url_label = args.url
        result = call_claude_icp_score(page_text)

    print_result(url_label, result)

    if args.output:
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(f"\n[INFO] Result saved to {args.output}")


if __name__ == "__main__":
    main()
