"""RugCheck LP-lock and risk summary (free, no key, ~3 req/s).

Only the LP-lock percentage and individual risk entries are used. The
aggregate score is deliberately ignored: it is additive, so established
tokens with big holder counts score worse than fresh ones.
"""
from __future__ import annotations

import requests

SUMMARY_URL = "https://api.rugcheck.xyz/v1/tokens/{mint}/report/summary"
REPORT_URL = "https://rugcheck.xyz/tokens/{mint}"


class RugCheckError(Exception):
    pass


def get_summary(mint: str, timeout: int = 10) -> dict | None:
    """Returns the summary dict, or None when RugCheck has no report yet
    (new token). Raises RugCheckError on other failures; callers should
    treat any failure as 'no RugCheck data' and never fail the memo."""
    try:
        resp = requests.get(SUMMARY_URL.format(mint=mint), timeout=timeout)
    except requests.RequestException as exc:
        raise RugCheckError(f"RugCheck request failed: {exc}") from exc
    if resp.status_code == 404:
        return None
    if resp.status_code != 200:
        raise RugCheckError(f"RugCheck returned HTTP {resp.status_code}")
    try:
        return resp.json()
    except ValueError as exc:
        raise RugCheckError(f"RugCheck returned invalid JSON: {exc}") from exc
