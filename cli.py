#!/usr/bin/env python3
"""CLI: print a due-diligence memo for a Solana token.

Usage:
    python cli.py BONK
    python cli.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --out memo.md
    python cli.py BONK --lang zh

The CoinGecko API key comes from COINGECKO_API_KEY or ~/.coingecko/api-key.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from token_dd.coingecko import CoinGeckoClient, CoinGeckoError
from token_dd.report import build_memo, render_markdown
from token_dd.resolve import ResolutionError
from token_dd.solana_rpc import SolanaRpcError


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Token due-diligence agent: ticker or mint address in, "
                    "sourced memo out."
    )
    parser.add_argument("query", help="Token ticker (e.g. BONK) or Solana "
                                      "mint address")
    parser.add_argument("--out", help="Also write the memo to this file")
    parser.add_argument("--lang", choices=["en", "zh"], default="en",
                        help="Memo language: en (default) or zh (Chinese)")
    args = parser.parse_args(argv)

    try:
        client = CoinGeckoClient()
        memo = build_memo(client, args.query, args.lang)
    except (CoinGeckoError, ResolutionError, SolanaRpcError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # never crash with a traceback on bad input
        print(f"Error: could not build a memo for '{args.query}': {exc}",
              file=sys.stderr)
        return 1

    text = render_markdown(memo)
    print(text)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"\nSaved to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
