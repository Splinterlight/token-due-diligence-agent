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


# Solana's native token has no SPL mint of its own. Its onchain
# representation is Wrapped SOL (wSOL), which is what the onchain
# endpoints index.
WSOL_MINT = "So11111111111111111111111111111111111111112"


class ResolutionError(Exception):
    pass


class NotSolanaToken(ResolutionError):
    """The query resolved to a real CoinGecko coin with no Solana
    contract — market data exists, onchain checks don't apply."""

    def __init__(self, coin_id, name, symbol, coin):
        super().__init__(
            f"{name} ({symbol}) has no Solana contract in CoinGecko data."
        )
        self.coin_id = coin_id
        self.name = name
        self.symbol = symbol
        self.coin = coin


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
        attrs = ((onchain or {}).get("data") or {}).get("attributes") or {}
        if not attrs:
            raise ResolutionError(
                f"No token found on CoinGecko's Solana index for address "
                f"{mint}. Check the address and try again."
            )
        coin_id = attrs.get("coingecko_coin_id")
        coin = None
        if coin_id:
            try:
                coin = client.coin(coin_id)
            except NotFound:
                coin = None
        return {
            "coin_id": coin_id,
            "name": attrs.get("name") or (coin or {}).get("name") or mint,
            "symbol": attrs.get("symbol") or (coin or {}).get("symbol") or "",
            "mint": mint,
            "coin": coin,
            "onchain": onchain,
            "native": mint == WSOL_MINT,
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
    if coin_id == "solana":
        # Native SOL: no SPL mint of its own; use Wrapped SOL for the
        # onchain figures, flagged as native so the memo can say so.
        onchain = None
        try:
            onchain = client.onchain_token(WSOL_MINT)
        except NotFound:
            onchain = None
        return {
            "coin_id": coin_id,
            "name": coin.get("name"),
            "symbol": coin.get("symbol"),
            "mint": WSOL_MINT,
            "coin": coin,
            "onchain": onchain,
            "native": True,
        }
    if not mint:
        raise NotSolanaToken(coin_id, coin.get("name"),
                            coin.get("symbol"), coin)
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
        "native": False,
    }
