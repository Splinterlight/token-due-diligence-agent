"""CoinGecko Pro API client (v3).

Reads the API key from the COINGECKO_API_KEY environment variable, falling
back to ~/.coingecko/api-key. The key is never printed or logged.
"""
from __future__ import annotations

import os
from pathlib import Path

import requests

BASE_URL = "https://pro-api.coingecko.com/api/v3"


class CoinGeckoError(Exception):
    """Raised when the CoinGecko API returns an error."""


class NotFound(CoinGeckoError):
    """Raised on HTTP 404 (unknown coin / token / pool)."""


def load_api_key() -> str:
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if key:
        return key
    key_file = Path.home() / ".coingecko" / "api-key"
    if key_file.exists():
        key = key_file.read_text().strip()
        if key:
            return key
    raise CoinGeckoError(
        "No CoinGecko API key found. Set COINGECKO_API_KEY or put the key "
        "in ~/.coingecko/api-key (or copy .env.example to .env and fill it in)."
    )


class CoinGeckoClient:
    def __init__(self, api_key: str | None = None, timeout: int = 30):
        self.api_key = api_key or load_api_key()
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"x-cg-pro-api-key": self.api_key})

    def get(self, path: str, params: dict | None = None):
        url = f"{BASE_URL}{path}"
        try:
            resp = self.session.get(url, params=params or {}, timeout=self.timeout)
        except requests.RequestException as exc:
            raise CoinGeckoError(f"Network error calling {path}: {exc}") from exc
        if resp.status_code == 404:
            raise NotFound(f"Not found: {path} {params or ''}")
        if resp.status_code == 429:
            raise CoinGeckoError(
                "CoinGecko rate limit hit (429). Wait a minute and try again."
            )
        if resp.status_code != 200:
            raise CoinGeckoError(
                f"CoinGecko API error {resp.status_code} on {path}: "
                f"{resp.text[:300]}"
            )
        return resp.json()

    # -- coins ---------------------------------------------------------
    def search(self, query: str) -> dict:
        return self.get("/search", {"query": query})

    def coin(self, coin_id: str) -> dict:
        return self.get(
            f"/coins/{coin_id}",
            {
                "localization": "false",
                "tickers": "false",
                "market_data": "true",
                "community_data": "false",
                "developer_data": "false",
                "sparkline": "false",
            },
        )

    def market_chart(self, coin_id: str, days: int = 30) -> dict:
        return self.get(
            f"/coins/{coin_id}/market_chart",
            {"vs_currency": "usd", "days": str(days)},
        )

    def categories(self) -> list:
        return self.get("/coins/categories")

    def markets(self, category_id: str, per_page: int = 6) -> list:
        return self.get(
            "/coins/markets",
            {
                "vs_currency": "usd",
                "category": category_id,
                "order": "market_cap_desc",
                "per_page": str(per_page),
                "page": "1",
                "sparkline": "false",
            },
        )

    def simple_price(self, ids: list[str]) -> dict:
        return self.get(
            "/simple/price",
            {
                "ids": ",".join(ids),
                "vs_currencies": "usd",
                "include_24hr_change": "true",
                "include_market_cap": "true",
            },
        )

    # -- onchain (GeckoTerminal) ---------------------------------------
    def onchain_token(self, mint: str) -> dict:
        return self.get(f"/onchain/networks/solana/tokens/{mint}")

    def onchain_token_info(self, mint: str) -> dict:
        return self.get(f"/onchain/networks/solana/tokens/{mint}/info")

    def onchain_top_holders(self, mint: str, n: int = 10) -> dict:
        return self.get(
            f"/onchain/networks/solana/tokens/{mint}/top_holders",
            {"holders": str(n)},
        )

    def onchain_top_pools(self, mint: str, page: int = 1) -> dict:
        return self.get(
            f"/onchain/networks/solana/tokens/{mint}/pools",
            {"include": "base_token,quote_token,dex", "page": str(page)},
        )

    def onchain_search_pools(self, query: str) -> dict:
        return self.get(
            "/onchain/search/pools", {"query": query, "network": "solana"}
        )
