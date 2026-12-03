"""Resolve a user query (ticker/name or Solana mint address) to the data
needed for a memo: CoinGecko coin id + Solana mint address.
"""
from __future__ import annotations

from .coingecko import CoinGeckoClient, NotFound

_B58_ALPHABET = set(
    "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
)


def looks_like_address(text: str) -> bool:
    text = text.strip()
    return 32 <= len(text) <= 50 and all(c in _B58_ALPHABET for c in text)


class ResolutionError(Exception):
    pass


def resolve(client: CoinGeckoClient, query: str) -> dict:
    """Returns {coin_id, name, symbol, mint, coin, onchain}.

    - Address input: mint is used as-is; coin id comes from the onchain
      token endpoint (coingecko_coin_id).
    - Ticker/name input: /search picks the best match, then the Solana
      mint comes from the coin's platforms data (the address as indexed
      by CoinGecko/GeckoTerminal, which is what the onchain endpoints
      accept).
    """
    query = query.strip()
    if not query:
        raise ResolutionError("Empty query. Enter a ticker (e.g. BONK) or a "
                              "Solana mint address.")

    if looks_like_address(query):
        mint = query
        try:
            onchain = client.onchain_token(mint)
        except NotFound:
            raise ResolutionError(
                f"No token found on CoinGecko's Solana index for address "
                f"{mint}. Check the address and try again."
            ) from None
        attrs = onchain["data"]["attributes"]
        coin_id = attrs.get("coingecko_coin_id")
        coin = client.coin(coin_id) if coin_id else None
        return {
            "coin_id": coin_id,
            "name": attrs.get("name") or (coin or {}).get("name") or mint,
            "symbol": attrs.get("symbol") or (coin or {}).get("symbol") or "",
            "mint": mint,
            "coin": coin,
            "onchain": onchain,
        }

    # Ticker / name search.
    results = client.search(query).get("coins", [])
    if not results:
        raise ResolutionError(f"No coin found for '{query}'.")
    q = query.lower()
    exact = [c for c in results if c.get("symbol", "").lower() == q]
    pool = exact or results
    pool.sort(key=lambda c: (c.get("market_cap_rank") or 10**9))
    pick = pool[0]
    coin_id = pick["id"]
    coin = client.coin(coin_id)
    platforms = coin.get("platforms") or {}
    mint = platforms.get("solana")
    if not mint:
        raise ResolutionError(
            f"{coin.get('name')} ({coin.get('symbol', '').upper()}) is not a "
            f"Solana token (no Solana contract in CoinGecko data). This "
            f"agent covers Solana tokens only."
        )
    onchain = None
    try:
        onchain = client.onchain_token(mint)
    except NotFound:
        onchain = None
    return {
        "coin_id": coin_id,
        "name": coin.get("name"),
        "symbol": coin.get("symbol"),
        "mint": mint,
        "coin": coin,
        "onchain": onchain,
    }
