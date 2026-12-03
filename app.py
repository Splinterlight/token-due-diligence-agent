#!/usr/bin/env python3
"""Minimal web UI for the token due-diligence agent.

Run:
    python app.py
Then open http://127.0.0.1:5000 and enter a ticker (e.g. BONK) or a
Solana mint address.
"""
from __future__ import annotations

import os
import time

from flask import Flask, render_template, request

from token_dd.coingecko import CoinGeckoClient, CoinGeckoError
from token_dd.report import build_memo, render_html
from token_dd.resolve import ResolutionError
from token_dd.solana_rpc import SolanaRpcError

app = Flask(__name__)
_client: CoinGeckoClient | None = None
_cache: dict[str, tuple[float, dict]] = {}
CACHE_TTL = 120


def get_client() -> CoinGeckoClient:
    global _client
    if _client is None:
        _client = CoinGeckoClient()
    return _client


def get_memo(query: str) -> dict:
    now = time.time()
    key = query.strip().lower()
    hit = _cache.get(key)
    if hit and now - hit[0] < CACHE_TTL:
        return hit[1]
    memo = build_memo(get_client(), query)
    _cache[key] = (now, memo)
    return memo


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", memo_html=None, query="",
                           error=None)


@app.route("/memo", methods=["GET", "POST"])
def memo():
    query = (request.values.get("q") or "").strip()
    if not query:
        return render_template("index.html", memo_html=None, query="",
                               error="Enter a ticker (e.g. BONK) or a "
                                     "Solana mint address.")
    try:
        memo = get_memo(query)
    except (CoinGeckoError, ResolutionError, SolanaRpcError) as exc:
        return render_template("index.html", memo_html=None, query=query,
                               error=str(exc))
    return render_template("index.html", memo_html=render_html(memo),
                           query=query, error=None,
                           memo_name=f"{memo['name']} ({memo['symbol']})")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")))
