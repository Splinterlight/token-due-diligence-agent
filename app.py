#!/usr/bin/env python3
"""Minimal web UI for the token due-diligence agent.

Run:
    python app.py
Then open http://127.0.0.1:5000 and enter a ticker (e.g. BONK) or a
Solana mint address.
"""
from __future__ import annotations

import os

from cachetools import TTLCache
from flask import Flask, render_template, request

from token_dd.coingecko import CoinGeckoClient, CoinGeckoError
from token_dd.report import build_memo, render_html
from token_dd.resolve import ResolutionError
from token_dd.solana_rpc import SolanaRpcError

app = Flask(__name__)
_client: CoinGeckoClient | None = None
_cache: TTLCache = TTLCache(maxsize=64, ttl=120)


def get_client() -> CoinGeckoClient:
    global _client
    if _client is None:
        _client = CoinGeckoClient()
    return _client


def get_memo(query: str) -> dict:
    key = query.strip().lower()
    hit = _cache.get(key)
    if hit is not None:
        return hit
    memo = build_memo(get_client(), query)
    _cache[key] = memo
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
    except Exception as exc:  # never show a bare 500 page for a bad token
        return render_template("index.html", memo_html=None, query=query,
                               error=f"Could not build a memo for '{query}': "
                                     f"{exc}")
    return render_template("index.html", memo_html=render_html(memo),
                           query=query, error=None,
                           memo_name=f"{memo['name']} ({memo['symbol']})")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")))
