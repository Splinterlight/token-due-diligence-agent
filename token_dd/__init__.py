"""Token Due-Diligence Agent — Long Tail hackathon (CoinGecko API x Superteam).

Builds a sourced due-diligence memo for a Solana token: price & market,
liquidity, holder concentration, on-chain security flags (mint / freeze
authority read directly from Solana RPC) and a peer comparison. Every
figure links back to the CoinGecko / GeckoTerminal page it came from.
"""
from __future__ import annotations

from .coingecko import CoinGeckoClient
from .report import build_memo

__all__ = ["CoinGeckoClient", "build_memo"]
