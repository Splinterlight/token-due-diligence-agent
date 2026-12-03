"""Assemble a due-diligence memo from CoinGecko + Solana RPC data.

Every figure in the memo is taken from a live API response and carries a
link back to the CoinGecko / GeckoTerminal page it came from. Nothing is
invented: if a data point is unavailable, the memo says so.
"""
from __future__ import annotations

import html
from datetime import datetime, timezone

from .coingecko import CoinGeckoClient, NotFound
from .resolve import NotSolanaToken, resolve
from .rugcheck import (
    REPORT_URL as RUGCHECK_REPORT_URL,
)
from .rugcheck import RugCheckError, get_summary as get_rugcheck_summary
from .solana_rpc import SolanaRpcError, get_mint_info

COINGECKO_COIN_URL = "https://www.coingecko.com/en/coins/{coin_id}"
GECKO_TERMINAL_TOKEN_URL = "https://www.geckoterminal.com/solana/tokens/{mint}"
GECKO_TERMINAL_POOL_URL = "https://www.geckoterminal.com/solana/pools/{pool}"
ATTRIBUTION = "Data by CoinGecko API"


def fmt_usd(value) -> str:
    """Adaptive dollar formatting: $183.89M, $512.15K, $0.00000209."""
    if value is None:
        return "n/a"
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "n/a"
    sign = "-" if v < 0 else ""
    v = abs(v)
    if v >= 1_000_000_000:
        return f"{sign}${v / 1_000_000_000:,.2f}B"
    if v >= 1_000_000:
        return f"{sign}${v / 1_000_000:,.2f}M"
    if v >= 1_000:
        return f"{sign}${v / 1_000:,.2f}K"
    if v >= 1:
        return f"{sign}${v:,.2f}"
    if v >= 0.01:
        return f"{sign}${v:,.4f}"
    return f"{sign}${v:.8g}"


def fmt_price(value) -> str:
    if value is None:
        return "n/a"
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "n/a"
    if v >= 100:
        return f"${v:,.2f}"
    if v >= 1:
        return f"${v:,.4f}"
    if v >= 0.01:
        return f"${v:,.6f}"
    # Sub-cent prices: fixed decimals, no scientific notation.
    return "$" + format(v, ".10f").rstrip("0").rstrip(".")


def fmt_pct(value) -> str:
    if value is None:
        return "n/a"
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "n/a"
    return f"{v:+.2f}%"


def fmt_num(value) -> str:
    if value is None:
        return "n/a"
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "n/a"
    return f"{v:,.0f}"


def _short_addr(addr: str, n: int = 6) -> str:
    if not addr or len(addr) <= n * 2 + 3:
        return addr or "n/a"
    return f"{addr[:n]}...{addr[-n:]}"


# Functional categories, most specific first. A token's peer set should
# describe what it *does* ("Decentralized Exchange (DEX)" for Jupiter),
# not where it was launched ("Launchpad") or which chain it lives on
# ("Solana Ecosystem" mixes L1s, stablecoins and memes into one table).
_PREFERRED_CATEGORIES = [
    "decentralized exchange (dex)",
    "automated market maker (amm)",
    "dex aggregator",
    "solana meme",
    "meme",
    "dog-themed",
    "lending",
    "liquid staking",
    "derivatives",
    "perpetuals",
    "yield farming",
    "payments",
    "gaming",
    "artificial intelligence",
    "decentralized finance (defi)",
    "exchange-based tokens",
    "oracle",
    "stablecoins",
    "privacy coins",
    "layer 1 (l1)",
    "smart contract platform",
]


def _category_rank(name: str):
    n = name.lower()
    if (
        n.endswith("ecosystem")
        or n.endswith("index")
        or n in ("launchpad", "made in usa")
    ):
        tier = 3
    elif n in _PREFERRED_CATEGORIES:
        tier = 0
    elif "solana" in n:
        tier = 1
    else:
        tier = 2
    pref = (
        _PREFERRED_CATEGORIES.index(n)
        if n in _PREFERRED_CATEGORIES
        else len(_PREFERRED_CATEGORIES)
    )
    return (tier, pref, len(name))


def _pick_category(categories: list[str], name_to_id: dict[str, str]):
    """Pick the most useful peer category for a token.

    Prefer a specific functional category ("Decentralized Exchange (DEX)")
    over broad "… Ecosystem" buckets, which mix stablecoins and L1s into
    the peer table, and over "Launchpad", which is a poor peer set for a
    token whose job is trading, lending or memes.
    """
    lower = {name.lower(): cid for name, cid in name_to_id.items()}
    for name in sorted(categories, key=_category_rank):
        cid = lower.get(name.lower())
        if cid:
            return name, cid
    return None, None


def _honeypot_label(value) -> str:
    """Render the honeypot field honestly: True means flagged, anything
    else means not flagged (the API often returns the string "unknown")."""
    if value is True:
        return "flagged as honeypot"
    if value is False:
        return "no"
    return "unknown (not flagged)"


def _lead_sentence(flag, top10_share, top1_share, dev_holding, gt_score,
                   top_pool, chg30=None) -> str:
    """One-sentence bottom line from the worst red flag found."""
    _, title, _ = flag
    if title == "Honeypot flag set":
        return "CoinGecko's onchain data flags this token as a honeypot."
    if title == "Mint authority still active":
        return "The mint authority is still live — new supply can be printed at will."
    if title == "Freeze authority still active":
        return "The freeze authority is still live — holder accounts can be frozen."
    if title == "Top 10 holders control over half the supply":
        return (f"Top 10 holders control {top10_share:.1f}% of supply — "
                "the single biggest risk here.")
    if title == "Holder concentration is elevated":
        return f"Top 10 holders control {top10_share:.1f}% of supply."
    if title == "Single largest holder is large":
        return f"One wallet holds {top1_share:.1f}% of supply."
    if title == "Developer wallets hold a large share":
        return f"Developer wallets hold {float(dev_holding):.1f}% of supply."
    if title == "Low GeckoTerminal score":
        return f"GeckoTerminal scores it {gt_score:.0f}/100."
    if title == "Thin liquidity in the deepest pool":
        return (f"Liquidity is thin — the deepest pool holds only "
                f"{fmt_usd(top_pool['reserve_usd'])}.")
    if title == "Sharp 30-day decline" and chg30 is not None:
        return f"Price is down {abs(chg30):.1f}% over the last 30 days."
    if title == "Mint account not found on Solana":
        return "The mint account isn't found on Solana mainnet."
    return ""


def _fetch_peers(client: CoinGeckoClient, coin_id, categories):
    """Peer table for a coin: pick the best category, take up to 3 peers,
    plus median market cap / 24h change for the stacks-up line."""
    peers, peer_category, peer_category_id = [], None, None
    try:
        cats = client.categories()
        name_to_id = {c["name"]: c["id"] for c in cats}
        peer_category, cat_id = _pick_category(categories, name_to_id)
        peer_category_id = cat_id
        if cat_id:
            for c in client.markets(cat_id, per_page=6):
                if c.get("id") == coin_id:
                    continue
                peers.append(
                    {
                        "name": c.get("name"),
                        "symbol": (c.get("symbol") or "").upper(),
                        "price": c.get("current_price"),
                        "market_cap": c.get("market_cap"),
                        "chg24": c.get("price_change_percentage_24h"),
                        "url": COINGECKO_COIN_URL.format(coin_id=c.get("id")),
                    }
                )
                if len(peers) >= 3:
                    break
    except Exception:
        peers = []
    peer_median_mcap = None
    peer_median_chg24 = None
    if peers:
        mcaps = sorted(p["market_cap"] for p in peers
                       if p["market_cap"] is not None)
        chgs = sorted(p["chg24"] for p in peers if p["chg24"] is not None)
        if mcaps:
            peer_median_mcap = mcaps[len(mcaps) // 2]
        if chgs:
            peer_median_chg24 = chgs[len(chgs) // 2]
    return {"category": peer_category, "category_id": peer_category_id,
            "items": peers, "median_mcap": peer_median_mcap,
            "median_chg24": peer_median_chg24}


def build_memo(client: CoinGeckoClient, query: str) -> dict:
    """Fetch everything and return a memo dict ready for rendering."""
    try:
        res = resolve(client, query)
    except NotSolanaToken as exc:
        return build_market_memo(client, query, exc.coin_id, exc.name,
                                 exc.symbol)
    is_native = res.get("native", False)
    coin_id = res["coin_id"]
    mint = res["mint"]
    coin = res["coin"]
    onchain = res["onchain"]
    name, symbol = res["name"], (res["symbol"] or "").upper()

    coin_url = COINGECKO_COIN_URL.format(coin_id=coin_id) if coin_id else None
    gt_token_url = GECKO_TERMINAL_TOKEN_URL.format(mint=mint)

    md = (coin or {}).get("market_data", {}) if coin else {}
    price = (md.get("current_price") or {}).get("usd")
    market_cap = (md.get("market_cap") or {}).get("usd")
    fdv = (md.get("fully_diluted_valuation") or {}).get("usd")
    vol24 = (md.get("total_volume") or {}).get("usd")
    chg24 = md.get("price_change_percentage_24h")
    chg7 = md.get("price_change_percentage_7d")
    chg30 = md.get("price_change_percentage_30d")
    circ = md.get("circulating_supply")
    total_supply = md.get("total_supply")
    max_supply = md.get("max_supply")
    categories = (coin or {}).get("categories") or []

    # 30-day range from market chart
    range30 = None
    spark = []
    if coin_id:
        try:
            chart = client.market_chart(coin_id, days=30)
            prices = [p[1] for p in chart.get("prices", []) if p[1] is not None]
            if prices:
                range30 = {"low": min(prices), "high": max(prices)}
                step = max(1, len(prices) // 60)
                spark = prices[::step]
        except Exception:
            range30, spark = None, []

    # Onchain token snapshot
    oc = (onchain or {}).get("data", {}).get("attributes", {}) if onchain else {}
    oc_price = _to_float(oc.get("price_usd"))
    oc_fdv = _to_float(oc.get("fdv_usd"))
    oc_reserve = _to_float(oc.get("total_reserve_in_usd"))
    oc_mcap = _to_float(oc.get("market_cap_usd"))
    oc_decimals = oc.get("decimals")
    oc_vol24 = _to_float((oc.get("volume_usd") or {}).get("h24"))
    oc_total_supply = _to_float(oc.get("normalized_total_supply"))

    # Tokens that only exist onchain (no CoinGecko coin page) have no
    # /coins market data at all. Fall back to the onchain snapshot so the
    # memo shows the real onchain price / FDV instead of "n/a" everywhere.
    # The memo footnotes this fallback so the reader knows the source.
    coin_data_missing = coin is None
    if price is None:
        price = oc_price
    if market_cap is None:
        market_cap = oc_mcap
    if fdv is None:
        fdv = oc_fdv
    if vol24 is None:
        vol24 = oc_vol24
    if total_supply is None:
        total_supply = oc_total_supply

    # Token info: holders, GT score, security fields
    info = {}
    try:
        info = client.onchain_token_info(mint)["data"]["attributes"]
    except Exception:
        info = {}
    holders = info.get("holders") or {}
    holder_count = holders.get("count")
    dist = holders.get("distribution_percentage") or {}
    top10_share_info = _to_float(dist.get("top_10"))
    gt_score = info.get("gt_score")
    gt_verified = info.get("gt_verified")
    is_honeypot = info.get("is_honeypot")
    dev_holding = info.get("developer_holding_percentage")
    info_mint_auth = info.get("mint_authority")
    info_freeze_auth = info.get("freeze_authority")

    # Top holders
    top_holders = []
    top10_share_holders = None
    try:
        h = client.onchain_top_holders(mint, n=10)["data"]["attributes"]
        top_holders = h.get("holders", [])
        top10_share_holders = sum(
            _to_float(x.get("percentage")) or 0 for x in top_holders
        ) or None
    except Exception:
        top_holders = []
    top10_share = top10_share_holders if top10_share_holders is not None else top10_share_info
    top1_share = _to_float(top_holders[0].get("percentage")) if top_holders else None

    # Top pools / liquidity
    pools = []
    try:
        pdata = client.onchain_top_pools(mint, page=1).get("data", [])
        for p in pdata[:5]:
            a = p["attributes"]
            pools.append(
                {
                    "name": a.get("name"),
                    "address": a.get("address"),
                    "reserve_usd": _to_float(a.get("reserve_in_usd")),
                    "volume_h24": _to_float((a.get("volume_usd") or {}).get("h24")),
                    "fdv_usd": _to_float(a.get("fdv_usd")),
                    "url": GECKO_TERMINAL_POOL_URL.format(pool=a.get("address")),
                }
            )
    except Exception:
        pools = []
    total_pool_reserve = sum(p["reserve_usd"] or 0 for p in pools) or None
    top_pool = pools[0] if pools else None
    # A top holder that IS one of the token's own DEX pools is pooled
    # reserves, not a single wallet. Remember it so the holders table can
    # say so and the concentration flags don't cry wolf about it.
    pool_addrs = {p["address"]: p["name"] for p in pools if p["address"]}
    top1_pool_name = (
        pool_addrs.get(top_holders[0]["address"]) if top_holders else None
    )
    # Rough constant-product impact of a $10k market sell on the deepest pool.
    sell_impact = None
    if top_pool and top_pool["reserve_usd"]:
        r = top_pool["reserve_usd"]
        sell_impact = 10_000 / (r + 10_000) * 100

    # Peer comparison via the token's category
    peers_data = _fetch_peers(client, coin_id, categories)
    peers = peers_data["items"]
    peer_category = peers_data["category"]
    peer_category_id = peers_data["category_id"]
    peer_median_mcap = peers_data["median_mcap"]
    peer_median_chg24 = peers_data["median_chg24"]

    # Solana RPC: mint authority, straight from chain state
    rpc_note = None
    rpc = None
    try:
        rpc = get_mint_info(mint)
    except SolanaRpcError as exc:
        rpc_note = str(exc)
    rpc_mint_auth = (rpc or {}).get("mint_authority")
    rpc_freeze_auth = (rpc or {}).get("freeze_authority")

    # RugCheck: LP-lock percentage + extra risk entries (free, no key).
    # Never let RugCheck break the memo: any failure means "no data".
    # The aggregate score is ignored on purpose (additive: established
    # tokens score worse than fresh ones). Skipped for the native token:
    # LP lock does not apply to the native mint (RugCheck reports 0%).
    rug = None
    rug_note = None
    if is_native:
        rug_note = "not applicable — LP lock does not apply to the native mint"
    else:
        try:
            rug = get_rugcheck_summary(mint)
        except RugCheckError as exc:
            rug_note = f"check failed ({exc})"
    rug_lp_locked = _to_float((rug or {}).get("lpLockedPct"))
    rug_risks = (rug or {}).get("risks") or []

    # ---- red flags ----------------------------------------------------
    flags = []
    if is_honeypot is True:
        flags.append(("critical", "Honeypot flag set",
                      "CoinGecko's onchain info marks this token as a "
                      "honeypot (is_honeypot = true)."))
    if rpc and rpc.get("exists") and rpc_mint_auth:
        flags.append(("high", "Mint authority still active",
                      f"On-chain mint authority is set ({_short_addr(rpc_mint_auth)}). "
                      "The issuer can mint new supply at will."))
    if rpc and rpc.get("exists") and rpc_freeze_auth:
        flags.append(("high", "Freeze authority still active",
                      f"On-chain freeze authority is set ({_short_addr(rpc_freeze_auth)}). "
                      "The issuer can freeze holder accounts."))
    if top10_share is not None and top10_share >= 50:
        detail = f"Top 10 holders hold {top10_share:.1f}% of supply."
        if holder_count:
            detail += f" ({holder_count:,} holders total.)"
        if top1_pool_name:
            detail += (f" Largest holder is the {top1_pool_name} liquidity "
                       "pool itself — pooled reserves, not a single wallet.")
        flags.append(("high", "Top 10 holders control over half the supply",
                      detail))
    elif top10_share is not None and top10_share >= 35:
        detail = f"Top 10 holders hold {top10_share:.1f}% of supply."
        if holder_count:
            detail += f" ({holder_count:,} holders total.)"
        if top1_pool_name:
            detail += (f" Largest holder is the {top1_pool_name} liquidity "
                       "pool itself — pooled reserves, not a single wallet.")
        flags.append(("medium", "Holder concentration is elevated", detail))
    if top1_share is not None and top1_share >= 10 and not top1_pool_name:
        flags.append(("medium", "Single largest holder is large",
                      f"Largest holder holds {top1_share:.1f}% of supply."))
    if dev_holding is not None and _to_float(dev_holding) and _to_float(dev_holding) > 5:
        flags.append(("medium", "Developer wallets hold a large share",
                      f"Developer holding: {float(dev_holding):.1f}% of supply."))
    if gt_score is not None and gt_score < 40:
        flags.append(("medium", "Low GeckoTerminal score",
                      f"GT score is {gt_score:.0f}/100."))
    if top_pool and top_pool["reserve_usd"] and top_pool["reserve_usd"] < 100_000:
        flags.append(("medium", "Thin liquidity in the deepest pool",
                      f"Deepest pool holds only {fmt_usd(top_pool['reserve_usd'])} "
                      "in reserves."))
    if vol24 and market_cap and vol24 / market_cap < 0.01:
        flags.append(("low", "Very low 24h turnover",
                      f"24h volume is only {vol24 / market_cap * 100:.1f}% of "
                      "market cap."))
    if chg30 is not None and chg30 <= -30:
        flags.append(("low", "Sharp 30-day decline",
                      f"Price is down {abs(chg30):.1f}% over the last 30 days."))
    if rpc_note:
        flags.append(("low", "Solana RPC check unavailable",
                      f"Could not read mint account from Solana RPC: {rpc_note}"))
    if rpc and not rpc.get("exists"):
        flags.append(("medium", "Mint account not found on Solana",
                      "The mint address has no account on Solana mainnet. "
                      "Treat onchain figures with extra care."))
    # RugCheck LP lock: only meaningful when the token actually has pools.
    if pools and rug_lp_locked is not None and rug_lp_locked < 10:
        flags.append(("medium", "Little LP locked",
                      f"Only {rug_lp_locked:.1f}% of liquidity-pool tokens "
                      "are locked (RugCheck) — most LP could be pulled."))
    # RugCheck risk entries not already covered by our own checks. Holder
    # concentration and mint/freeze authority are ours already; "Low
    # Liquidity" is skipped too — we measure liquidity ourselves from the
    # pools endpoint, and RugCheck's figure disagreed with our own pools
    # table for the same token.
    for r in rug_risks:
        rname = r.get("name") or ""
        level = r.get("level")
        low = rname.lower()
        if "holder" in low or "authority" in low or low == "low liquidity":
            continue
        detail = (r.get("description") or "") + (
            f" ({r.get('value')})" if r.get("value") else ""
        ) + " — via RugCheck."
        if level == "danger":
            flags.append(("high", rname, detail))
        elif level == "warn" and rname == "Copycat token":
            flags.append(("medium", rname, detail))

    severity_rank = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((severity_rank[s] for s, _, _ in flags), default=-1)
    risk = (
        "High" if worst >= 2 else "Medium" if worst == 1 else "Low"
    )

    # Bottom line: lead with the single most important finding, so the
    # first sentence a reader sees is the conclusion, not a price quote.
    lead = ""
    if flags:
        worst_flag = max(flags, key=lambda f: severity_rank[f[0]])
        lead = _lead_sentence(worst_flag, top10_share, top1_share,
                              dev_holding, gt_score, top_pool, chg30)
    parts = []
    if lead:
        parts.append(lead)
    parts.append(
        f"{name} ({symbol}) trades at {fmt_price(price)} with a market cap of "
        f"{fmt_usd(market_cap)}."
    )
    if is_native:
        parts.append(
            "Native token: there is no SPL mint to audit — the onchain "
            "figures below are for Wrapped SOL (wSOL), the SPL "
            "representation of SOL."
        )
    if rpc and rpc.get("exists") and not rpc_mint_auth and not rpc_freeze_auth:
        parts.append("Both mint and freeze authority are revoked on-chain.")
    if top10_share is not None and "Top 10 holders control" not in lead:
        parts.append(f"Top 10 holders control {top10_share:.1f}% of supply.")
    if chg30 is not None:
        parts.append(f"30-day change: {fmt_pct(chg30)}.")
    verdict = " ".join(parts)

    # Verdict tiles: the same findings, as Pass / Warn / Fail checks, plus
    # a one-line trust bar for the memo header.
    checks = []
    if rpc and rpc.get("exists"):
        checks.append({
            "name": "Mint authority",
            "status": "Fail" if rpc_mint_auth else "Pass",
            "note": (f"Live ({_short_addr(rpc_mint_auth)}) — new supply can "
                     "be printed" if rpc_mint_auth else "Revoked on-chain"),
        })
        checks.append({
            "name": "Freeze authority",
            "status": "Fail" if rpc_freeze_auth else "Pass",
            "note": (f"Live ({_short_addr(rpc_freeze_auth)}) — holder "
                     "accounts can be frozen" if rpc_freeze_auth
                     else "Revoked on-chain"),
        })
    elif rpc_note:
        checks.append({"name": "Mint authority", "status": "—",
                       "note": "RPC check unavailable"})
        checks.append({"name": "Freeze authority", "status": "—",
                       "note": "RPC check unavailable"})
    else:
        checks.append({"name": "Mint authority", "status": "Warn",
                       "note": "Mint account not found on Solana"})
        checks.append({"name": "Freeze authority", "status": "Warn",
                       "note": "Mint account not found on Solana"})
    if pools and not is_native:
        if rug_lp_locked is None:
            checks.append({"name": "LP locked", "status": "—",
                           "note": "No RugCheck report yet"})
        elif rug_lp_locked >= 50:
            checks.append({"name": "LP locked", "status": "Pass",
                           "note": f"{rug_lp_locked:.0f}% of LP locked (RugCheck)"})
        elif rug_lp_locked >= 10:
            checks.append({"name": "LP locked", "status": "Warn",
                           "note": f"Only {rug_lp_locked:.1f}% of LP locked (RugCheck)"})
        else:
            checks.append({"name": "LP locked", "status": "Fail",
                           "note": f"Only {rug_lp_locked:.1f}% of LP locked (RugCheck)"})
    if top10_share is None:
        checks.append({"name": "Top 10 holders", "status": "—",
                       "note": "No holder data"})
    else:
        note = f"{top10_share:.1f}% of supply"
        if holder_count:
            note += f" ({holder_count:,} holders)"
        if top1_pool_name:
            note += " — largest holder is a liquidity pool"
        checks.append({
            "name": "Top 10 holders",
            "status": "Fail" if top10_share >= 50 else
                      "Warn" if top10_share >= 35 else "Pass",
            "note": note,
        })
    checks.append({
        "name": "Honeypot",
        "status": "Fail" if is_honeypot is True else "Pass",
        "note": ("Flagged by CoinGecko onchain data" if is_honeypot is True
                 else "Not flagged"),
    })
    if not pools:
        checks.append({"name": "Liquidity", "status": "Fail",
                       "note": "No DEX pools found"})
    elif top_pool["reserve_usd"] and top_pool["reserve_usd"] < 100_000:
        checks.append({"name": "Liquidity", "status": "Warn",
                       "note": f"Deepest pool only {fmt_usd(top_pool['reserve_usd'])}"})
    else:
        checks.append({"name": "Liquidity", "status": "Pass",
                       "note": f"Deepest pool {fmt_usd(top_pool['reserve_usd'])}"})
    if gt_score is None:
        checks.append({"name": "GT score", "status": "—", "note": "No score"})
    else:
        checks.append({"name": "GT score",
                       "status": "Warn" if gt_score < 40 else "Pass",
                       "note": f"GT score {gt_score:.0f}/100"})
    # Any flag not already represented by a tile above becomes its own tile.
    _tiled = {
        "Honeypot flag set", "Mint authority still active",
        "Freeze authority still active",
        "Top 10 holders control over half the supply",
        "Holder concentration is elevated", "Single largest holder is large",
        "Thin liquidity in the deepest pool", "Low GeckoTerminal score",
        "Mint account not found on Solana", "Solana RPC check unavailable",
        "Little LP locked",
    }
    for sev, title, detail in flags:
        if title in _tiled:
            continue
        checks.append({
            "name": title,
            "status": "Fail" if sev in ("critical", "high") else "Warn",
            "note": detail,
        })

    trust_bits = []
    if rpc and rpc.get("exists"):
        trust_bits.append("Mint " + ("✓ revoked" if not rpc_mint_auth else "✗ live"))
        trust_bits.append("Freeze " + ("✓ revoked" if not rpc_freeze_auth else "✗ live"))
    if rug_lp_locked is not None:
        trust_bits.append(f"LP locked {rug_lp_locked:.0f}%")
    if top10_share is not None:
        trust_bits.append(f"Top 10 {top10_share:.1f}%")
    trust_bar = " · ".join(trust_bits)

    memo = {
        "query": query,
        "name": name,
        "symbol": symbol,
        "mint": mint,
        "coin_id": coin_id,
        "coin_url": coin_url,
        "price_url": coin_url or gt_token_url,
        "coin_data_missing": coin_data_missing,
        "gt_token_url": gt_token_url,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "risk": risk,
        "verdict": verdict,
        "flags": [{"severity": s, "title": t, "detail": d} for s, t, d in flags],
        "checks": checks,
        "trust_bar": trust_bar,
        "price": {
            "price": price, "market_cap": market_cap, "fdv": fdv,
            "vol24": vol24, "chg24": chg24, "chg7": chg7, "chg30": chg30,
            "circulating": circ, "total_supply": total_supply,
            "max_supply": max_supply, "range30": range30, "spark": spark,
        },
        "liquidity": {
            "pools": pools,
            "total_pool_reserve": total_pool_reserve,
            "onchain_reserve": oc_reserve,
            "onchain_fdv": oc_fdv,
            "onchain_price": oc_price,
            "sell_impact_10k": sell_impact,
        },
        "holders": {
            "count": holder_count,
            "top10_share": top10_share,
            "top1_share": top1_share,
            "top_holders": top_holders,
            "pool_addresses": pool_addrs,
            "distribution": dist,
        },
        "security": {
            "rpc_exists": bool(rpc and rpc.get("exists")),
            "rpc_mint_auth": rpc_mint_auth,
            "rpc_freeze_auth": rpc_freeze_auth,
            "rpc_note": rpc_note,
            "rpc_url": (rpc or {}).get("rpc"),
            "info_mint_auth": info_mint_auth,
            "info_freeze_auth": info_freeze_auth,
            "is_honeypot": is_honeypot,
            "gt_score": gt_score,
            "gt_verified": gt_verified,
            "dev_holding": dev_holding,
            "decimals": (rpc or {}).get("decimals", oc_decimals),
            "rug_lp_locked_pct": rug_lp_locked,
            "rug_report_url": RUGCHECK_REPORT_URL.format(mint=mint),
            "rug_note": rug_note,
            "rug_available": rug is not None,
        },
        "peers": {"category": peer_category, "category_id": peer_category_id,
                  "items": peers, "median_mcap": peer_median_mcap,
                  "median_chg24": peer_median_chg24},
        "categories": categories,
        "coverage": "native" if is_native else "full",
        "mint_note": ("Wrapped SOL (wSOL) — SOL has no SPL mint of its own"
                      if is_native else None),
    }
    return memo


def build_market_memo(client: CoinGeckoClient, query: str, coin_id: str,
                      name: str, symbol: str) -> dict:
    """Market-only memo for a coin with a CoinGecko page but no Solana
    contract (e.g. ZEC, NEAR). Onchain checks don't apply; the memo says
    so and gives the market data and peer comparison it can."""
    symbol = (symbol or "").upper()
    coin = client.coin(coin_id)
    coin_url = COINGECKO_COIN_URL.format(coin_id=coin_id)

    md = coin.get("market_data", {}) or {}
    price = (md.get("current_price") or {}).get("usd")
    market_cap = (md.get("market_cap") or {}).get("usd")
    fdv = (md.get("fully_diluted_valuation") or {}).get("usd")
    vol24 = (md.get("total_volume") or {}).get("usd")
    chg24 = md.get("price_change_percentage_24h")
    chg7 = md.get("price_change_percentage_7d")
    chg30 = md.get("price_change_percentage_30d")
    circ = md.get("circulating_supply")
    total_supply = md.get("total_supply")
    max_supply = md.get("max_supply")
    categories = coin.get("categories") or []

    range30 = None
    spark = []
    try:
        chart = client.market_chart(coin_id, days=30)
        prices = [p[1] for p in chart.get("prices", []) if p[1] is not None]
        if prices:
            range30 = {"low": min(prices), "high": max(prices)}
            step = max(1, len(prices) // 60)
            spark = prices[::step]
    except Exception:
        range30, spark = None, []

    peers_data = _fetch_peers(client, coin_id, categories)

    # Only market-based flags can fire here — there is no mint to audit.
    flags = []
    if vol24 and market_cap and vol24 / market_cap < 0.01:
        flags.append(("low", "Very low 24h turnover",
                      f"24h volume is only {vol24 / market_cap * 100:.1f}% of "
                      "market cap."))
    if chg30 is not None and chg30 <= -30:
        flags.append(("low", "Sharp 30-day decline",
                      f"Price is down {abs(chg30):.1f}% over the last 30 days."))
    severity_rank = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((severity_rank[s] for s, _, _ in flags), default=-1)
    risk = "High" if worst >= 2 else "Medium" if worst == 1 else "Low"

    lead = ""
    if flags:
        worst_flag = max(flags, key=lambda f: severity_rank[f[0]])
        lead = _lead_sentence(worst_flag, None, None, None, None, None, chg30)
    parts = []
    if lead:
        parts.append(lead)
    parts.append(
        f"{name} ({symbol}) trades at {fmt_price(price)} with a market cap of "
        f"{fmt_usd(market_cap)}."
    )
    parts.append(
        f"Onchain checks don't apply — {name} is not a Solana token, so "
        "there is no SPL mint to audit."
    )
    if chg30 is not None:
        parts.append(f"30-day change: {fmt_pct(chg30)}.")
    verdict = " ".join(parts)

    checks = [
        {"name": title,
         "status": "Fail" if sev in ("critical", "high") else "Warn",
         "note": detail}
        for sev, title, detail in flags
    ]

    return {
        "query": query,
        "name": name,
        "symbol": symbol,
        "mint": None,
        "coin_id": coin_id,
        "coin_url": coin_url,
        "price_url": coin_url,
        "coin_data_missing": False,
        "gt_token_url": "",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "risk": risk,
        "verdict": verdict,
        "flags": [{"severity": s, "title": t, "detail": d} for s, t, d in flags],
        "checks": checks,
        "trust_bar": "",
        "price": {
            "price": price, "market_cap": market_cap, "fdv": fdv,
            "vol24": vol24, "chg24": chg24, "chg7": chg7, "chg30": chg30,
            "circulating": circ, "total_supply": total_supply,
            "max_supply": max_supply, "range30": range30, "spark": spark,
        },
        "liquidity": {
            "pools": [], "total_pool_reserve": None,
            "onchain_reserve": None, "onchain_fdv": None,
            "onchain_price": None, "sell_impact_10k": None,
        },
        "holders": {
            "count": None, "top10_share": None, "top1_share": None,
            "top_holders": [], "pool_addresses": {}, "distribution": {},
        },
        "security": {
            "rpc_exists": False, "rpc_mint_auth": None,
            "rpc_freeze_auth": None, "rpc_note": None, "rpc_url": None,
            "info_mint_auth": None, "info_freeze_auth": None,
            "is_honeypot": None, "gt_score": None, "gt_verified": None,
            "dev_holding": None, "decimals": None,
            "rug_lp_locked_pct": None, "rug_report_url": "",
            "rug_note": None, "rug_available": False,
        },
        "peers": peers_data,
        "categories": categories,
        "coverage": "market-only",
        "mint_note": None,
    }


def _to_float(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


# ----------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------

def _stacks_up_line(m: dict) -> str:
    """One line reading the peer table: how this token compares with the
    median peer, instead of leaving three prices side by side unexplained."""
    peers = m["peers"]
    med_mcap = peers.get("median_mcap")
    med_chg = peers.get("median_chg24")
    if med_mcap is None and med_chg is None:
        return ""
    bits = []
    mcap = m["price"]["market_cap"]
    if med_mcap and mcap:
        bits.append(f"{fmt_usd(mcap)} market cap is "
                    f"{mcap / med_mcap:.1f}× the median peer ({fmt_usd(med_mcap)})")
    if med_chg is not None and m["price"]["chg24"] is not None:
        bits.append(f"24h change {fmt_pct(m['price']['chg24'])} vs peer "
                    f"median {fmt_pct(med_chg)}")
    if not bits:
        return ""
    return "How it stacks up: " + "; ".join(bits) + "."


def render_markdown(m: dict) -> str:
    p, liq, h, sec = m["price"], m["liquidity"], m["holders"], m["security"]
    L = []
    L.append(f"# Due-Diligence Memo: {m['name']} ({m['symbol']})")
    L.append("")
    if m.get("coverage") == "market-only":
        L.append(f"Coverage: market data only — {m['name']} has no Solana "
                 f"contract, so onchain checks don't apply.  ·  Generated: "
                 f"{m['generated_at']}")
        L.append(f"CoinGecko: [{m['name']}]({m['coin_url']})")
    else:
        mint_line = f"Mint: `{m['mint']}`"
        if m.get("mint_note"):
            mint_line += f" ({m['mint_note']})"
        L.append(mint_line + f"  ·  Generated: {m['generated_at']}")
        if m["coin_url"]:
            L.append(f"CoinGecko: [{m['name']}]({m['coin_url']})  ·  "
                     f"GeckoTerminal: [token page]({m['gt_token_url']})")
        else:
            L.append("CoinGecko: no coin page for this token — onchain data only  ·  "
                     f"GeckoTerminal: [token page]({m['gt_token_url']})")
    L.append("")
    L.append(f"**Risk rating: {m['risk']}** — {m['verdict']}")
    L.append("")
    if m.get("trust_bar"):
        L.append(f"Trust: {m['trust_bar']}")
        L.append("")
    L.append("## Verdict")
    L.append("")
    if m["checks"]:
        L.append("| Check | Status | Note |")
        L.append("|---|---|---|")
        for c in m["checks"]:
            L.append(f"| {c['name']} | {c['status']} | {c['note']} |")
    else:
        L.append("No onchain checks apply to this token — market data only.")
    L.append("")
    L.append("## 1. Price & market")
    L.append("")
    L.append("| Metric | Value |")
    L.append("|---|---|")
    L.append(f"| Price (USD) | [{fmt_price(p['price'])}]({m['price_url']}) |")
    L.append(f"| Market cap | [{fmt_usd(p['market_cap'])}]({m['price_url']}) |")
    L.append(f"| Fully diluted valuation | {fmt_usd(p['fdv'])} |")
    L.append(f"| 24h volume | {fmt_usd(p['vol24'])} |")
    L.append(f"| 24h change | {fmt_pct(p['chg24'])} |")
    L.append(f"| 7d change | {fmt_pct(p['chg7'])} |")
    L.append(f"| 30d change | {fmt_pct(p['chg30'])} |")
    if p["range30"]:
        L.append(f"| 30d range | {fmt_price(p['range30']['low'])} – "
                 f"{fmt_price(p['range30']['high'])} |")
    L.append(f"| Circulating supply | {fmt_num(p['circulating'])} |")
    L.append(f"| Total supply | {fmt_num(p['total_supply'])} |")
    L.append(f"| Max supply | {fmt_num(p['max_supply']) if p['max_supply'] else 'n/a'} |")
    L.append("")
    if m["coin_data_missing"]:
        L.append("Market figures above come from GeckoTerminal onchain data — "
                 "this token has no CoinGecko coin page.")
        L.append("")
    L.append("## 2. Liquidity")
    L.append("")
    if liq["pools"]:
        L.append("| Pool | Reserve (USD) | 24h volume |")
        L.append("|---|---|---|")
        for pool in liq["pools"]:
            L.append(f"| [{pool['name']}]({pool['url']}) | "
                     f"{fmt_usd(pool['reserve_usd'])} | "
                     f"{fmt_usd(pool['volume_h24'])} |")
        L.append("")
        if liq["total_pool_reserve"]:
            L.append(f"Top {len(liq['pools'])} pools hold "
                     f"{fmt_usd(liq['total_pool_reserve'])} in reserves "
                     f"([pools]({m['gt_token_url']})).")
        if liq["sell_impact_10k"] is not None:
            L.append(f"A rough constant-product estimate: selling $10,000 on "
                     f"the deepest pool moves its price by about "
                     f"{liq['sell_impact_10k']:.2f}%.")
        L.append("")
    else:
        if m.get("coverage") == "market-only":
            L.append(f"No DEX pools — {m['name']} is not a Solana token; "
                     "onchain liquidity checks don't apply.")
        else:
            L.append("No DEX pools found for this token on CoinGecko's Solana index.")
        L.append("")
    L.append("## 3. Holders")
    L.append("")
    if m.get("coverage") == "market-only":
        L.append(f"Holder data is onchain-only and doesn't apply to "
                 f"{m['name']}.")
        L.append("")
    else:
        L.append(f"Total holders: **{fmt_num(h['count'])}**"
                 + (f" ([token page]({m['gt_token_url']}))" if h["count"] else ""))
    if h["top10_share"] is not None:
        L.append(f"Top 10 holders: **{h['top10_share']:.1f}%** of supply.")
    L.append("")
    if h["top_holders"]:
        L.append("| Rank | Holder | Share | Value (USD) |")
        L.append("|---|---|---|---|")
        for row in h["top_holders"][:5]:
            addr = row.get("address", "")
            note = (" (liquidity pool)"
                    if addr in h.get("pool_addresses", {}) else "")
            L.append(f"| {row.get('rank')} | "
                     f"`{_short_addr(addr)}`{note} | "
                     f"{_to_float(row.get('percentage')) or 0:.2f}% | "
                     f"{fmt_usd(_to_float(row.get('value')))} |")
        L.append("")
        L.append("Concentration alone doesn't say whether the big wallets are "
                 "locked, vesting or team wallets — check the addresses on "
                 "Solscan before concluding.")
        L.append("")
    L.append("## 4. Security")
    L.append("")
    if m.get("coverage") == "market-only":
        L.append("- Onchain security checks (mint authority, freeze authority, "
                 f"honeypot, RugCheck) don't apply — {m['name']} has no "
                 "Solana contract.")
    else:
        if sec["rpc_exists"]:
            L.append(f"- Mint authority (Solana RPC): "
                     f"**{'revoked' if not sec['rpc_mint_auth'] else sec['rpc_mint_auth']}**")
            L.append(f"- Freeze authority (Solana RPC): "
                     f"**{'revoked' if not sec['rpc_freeze_auth'] else sec['rpc_freeze_auth']}**")
        elif sec["rpc_note"]:
            L.append(f"- Solana RPC check failed: {sec['rpc_note']}")
        else:
            L.append("- Solana RPC: mint account not found.")
        if sec["info_mint_auth"] is not None or sec["info_freeze_auth"] is not None:
            L.append(f"- CoinGecko onchain info: mint_authority="
                     f"{sec['info_mint_auth']}, freeze_authority="
                     f"{sec['info_freeze_auth']}")
        if sec["rug_available"]:
            pct = sec["rug_lp_locked_pct"]
            pct_txt = f"**{pct:.1f}%**" if pct is not None else "n/a"
            L.append(f"- LP locked (RugCheck): {pct_txt} "
                     f"([full report]({sec['rug_report_url']}))")
        elif sec["rug_note"]:
            L.append(f"- RugCheck: {sec['rug_note']}")
        else:
            L.append("- RugCheck: no report yet for this token.")
        L.append(f"- Honeypot flag: **{_honeypot_label(sec['is_honeypot'])}**")
        if sec["gt_score"] is not None:
            L.append(f"- GeckoTerminal score: **{sec['gt_score']:.0f}/100**"
                     + (" (verified)" if sec["gt_verified"] else ""))
        if sec["dev_holding"] is not None:
            L.append(f"- Developer holding: **{float(sec['dev_holding']):.1f}%**")
    L.append("")
    L.append("## 5. Peer comparison")
    L.append("")
    if m["peers"]["items"]:
        cat_slug = m["peers"].get("category_id") or ""
        L.append(f"Category: {m['peers']['category']} "
                 f"([category page](https://www.coingecko.com/en/categories/"
                 f"{cat_slug})).")
        L.append("")
        L.append("| Token | Price | Market cap | 24h change |")
        L.append("|---|---|---|---|")
        L.append(f"| **{m['name']} ({m['symbol']})** | {fmt_price(p['price'])} "
                 f"| {fmt_usd(p['market_cap'])} | {fmt_pct(p['chg24'])} |")
        for peer in m["peers"]["items"]:
            L.append(f"| [{peer['name']} ({peer['symbol']})]({peer['url']}) | "
                     f"{fmt_price(peer['price'])} | {fmt_usd(peer['market_cap'])} "
                     f"| {fmt_pct(peer['chg24'])} |")
        L.append("")
        stacks = _stacks_up_line(m)
        if stacks:
            L.append(stacks)
            L.append("")
    else:
        L.append("No peer data available for this token's categories.")
        L.append("")
    L.append("## Sources & method")
    L.append("")
    if m["coin_id"]:
        L.append(f"- Market data: CoinGecko `/coins/{m['coin_id']}`, "
                 f"`/coins/{m['coin_id']}/market_chart` (30d), `/coins/markets`.")
    else:
        L.append("- Market data: no CoinGecko coin page — price, FDV and "
                 "volume come from GeckoTerminal onchain data.")
    if m.get("coverage") != "market-only":
        L.append("- Onchain data: CoinGecko `/onchain/networks/solana/tokens/"
                 f"{m['mint']}`, `/info`, `/top_holders`, `/pools`.")
        L.append("- Mint authority: read directly from Solana mainnet RPC "
                 "(`getAccountInfo`, SPL Token Mint layout).")
    L.append(f"- Generated {m['generated_at']}. {ATTRIBUTION}.")
    L.append("")
    L.append("_This memo is research, not investment advice. Figures change "
             "by the minute; open the linked CoinGecko pages to verify._")
    return "\n".join(L)


def _sparkline_svg(values: list[float], width: int = 520, height: int = 80) -> str:
    if len(values) < 2:
        return ""
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    pts = []
    for i, v in enumerate(values):
        x = i / (len(values) - 1) * (width - 10) + 5
        y = height - 8 - (v - lo) / span * (height - 16)
        pts.append(f"{x:.1f},{y:.1f}")
    color = "#059669" if values[-1] >= values[0] else "#dc2626"
    return (
        f'<svg width="100%" height="{height}" viewBox="0 0 {width} {height}" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" '
        f'stroke-width="2"/></svg>'
    )


def render_html(m: dict) -> str:
    """Render the memo as an HTML fragment (escaped)."""
    p, liq, h, sec = m["price"], m["liquidity"], m["holders"], m["security"]
    e = html.escape

    def risk_badge(risk: str) -> str:
        color = {"High": "#dc2626", "Medium": "#d97706", "Low": "#059669"}[risk]
        return (f'<span style="background:{color};color:#fff;padding:2px 10px;'
                f'border-radius:999px;font-weight:600">{e(risk)}</span>')

    parts = []
    parts.append(f"<h1>Due-Diligence Memo: {e(m['name'])} ({e(m['symbol'])})</h1>")
    if m.get("coverage") == "market-only":
        parts.append(
            f"<p class='meta'>Coverage: market data only — {e(m['name'])} has no "
            f"Solana contract, so onchain checks don't apply. · Generated: "
            f"{e(m['generated_at'])}<br>"
            f"<a href='{e(m['coin_url'])}'>CoinGecko page</a></p>"
        )
    else:
        if m["coin_url"]:
            cg_link = f"<a href='{e(m['coin_url'])}'>CoinGecko page</a> · "
        else:
            cg_link = "CoinGecko: no coin page · "
        mint_note = f" ({e(m['mint_note'])})" if m.get("mint_note") else ""
        parts.append(
            f"<p class='meta'>Mint: <code>{e(m['mint'])}</code>{mint_note} · Generated: "
            f"{e(m['generated_at'])}<br>"
            f"{cg_link}"
            f"<a href='{e(m['gt_token_url'])}'>GeckoTerminal token page</a></p>"
        )
    parts.append(f"<p><strong>Risk rating: {risk_badge(m['risk'])}</strong> "
                 f"{e(m['verdict'])}</p>")
    if m.get("trust_bar"):
        parts.append(f"<p class='trust'>Trust: {e(m['trust_bar'])}</p>")
    if p["spark"]:
        parts.append("<h3>30-day price</h3>" + _sparkline_svg(p["spark"]))

    parts.append("<h2>Verdict</h2>")
    if m["checks"]:
        parts.append("<div class='tiles'>")
        for c in m["checks"]:
            cls = {"Pass": "pass", "Warn": "warn", "Fail": "fail"}.get(c["status"], "na")
            parts.append(f"<div class='tile {cls}'><strong>{e(c['name'])}</strong>"
                         f"<span class='st'>{e(c['status'])}</span>"
                         f"<p>{e(c['note'])}</p></div>")
        parts.append("</div>")
    else:
        parts.append("<p>No onchain checks apply to this token — market data only.</p>")

    def table(rows):
        out = ["<table>"]
        for i, row in enumerate(rows):
            tag = "th" if i == 0 else "td"
            out.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in row) + "</tr>")
        out.append("</table>")
        return "".join(out)

    parts.append("<h2>1. Price &amp; market</h2>")
    coin_link = f"<a href='{e(m['price_url'])}'>{e(fmt_price(p['price']))}</a>"
    mcap_link = f"<a href='{e(m['price_url'])}'>{e(fmt_usd(p['market_cap']))}</a>"
    rows = [
        ["Metric", "Value"],
        ["Price (USD)", coin_link],
        ["Market cap", mcap_link],
        ["Fully diluted valuation", e(fmt_usd(p["fdv"]))],
        ["24h volume", e(fmt_usd(p["vol24"]))],
        ["24h change", e(fmt_pct(p["chg24"]))],
        ["7d change", e(fmt_pct(p["chg7"]))],
        ["30d change", e(fmt_pct(p["chg30"]))],
    ]
    if p["range30"]:
        rows.append(["30d range", e(f"{fmt_price(p['range30']['low'])} – {fmt_price(p['range30']['high'])}")])
    rows += [
        ["Circulating supply", e(fmt_num(p["circulating"]))],
        ["Total supply", e(fmt_num(p["total_supply"]))],
        ["Max supply", e(fmt_num(p["max_supply"]) if p["max_supply"] else "n/a")],
    ]
    parts.append(table(rows))
    if m["coin_data_missing"]:
        parts.append("<p>Market figures above come from GeckoTerminal onchain "
                     "data — this token has no CoinGecko coin page.</p>")

    parts.append("<h2>2. Liquidity</h2>")
    if liq["pools"]:
        rows = [["Pool", "Reserve (USD)", "24h volume"]]
        for pool in liq["pools"]:
            rows.append([
                f"<a href='{e(pool['url'])}'>{e(pool['name'] or pool['address'])}</a>",
                e(fmt_usd(pool["reserve_usd"])),
                e(fmt_usd(pool["volume_h24"])),
            ])
        parts.append(table(rows))
        if liq["total_pool_reserve"]:
            parts.append(f"<p>Top {len(liq['pools'])} pools hold "
                         f"<strong>{e(fmt_usd(liq['total_pool_reserve']))}</strong> "
                         f"in reserves.</p>")
        if liq["sell_impact_10k"] is not None:
            parts.append(f"<p>Rough constant-product estimate: selling $10,000 "
                         f"on the deepest pool moves its price by about "
                         f"<strong>{liq['sell_impact_10k']:.2f}%</strong>.</p>")
    else:
        if m.get("coverage") == "market-only":
            parts.append(f"<p>No DEX pools — {e(m['name'])} is not a Solana "
                         "token; onchain liquidity checks don't apply.</p>")
        else:
            parts.append("<p>No DEX pools found for this token on CoinGecko's Solana index.</p>")

    parts.append("<h2>3. Holders</h2>")
    if m.get("coverage") == "market-only":
        parts.append(f"<p>Holder data is onchain-only and doesn't apply to "
                     f"{e(m['name'])}.</p>")
    else:
        parts.append(f"<p>Total holders: <strong>{e(fmt_num(h['count']))}</strong>"
                     + (f" (<a href='{e(m['gt_token_url'])}'>token page</a>)" if h["count"] else "") + "</p>")
    if h["top10_share"] is not None:
        parts.append(f"<p>Top 10 holders: <strong>{h['top10_share']:.1f}%</strong> of supply.</p>")
    if h["top_holders"]:
        rows = [["Rank", "Holder", "Share", "Value (USD)"]]
        for row in h["top_holders"][:5]:
            addr = row.get("address", "")
            note = (" (liquidity pool)"
                    if addr in h.get("pool_addresses", {}) else "")
            rows.append([
                e(str(row.get("rank"))),
                f"<code>{e(_short_addr(addr))}</code>{e(note)}",
                e(f"{_to_float(row.get('percentage')) or 0:.2f}%"),
                e(fmt_usd(_to_float(row.get("value")))),
            ])
        parts.append(table(rows))
        parts.append("<p>Concentration alone doesn't say whether the big "
                     "wallets are locked, vesting or team wallets — check the "
                     "addresses on Solscan before concluding.</p>")

    parts.append("<h2>4. Security</h2><ul>")
    if m.get("coverage") == "market-only":
        parts.append(f"<li>Onchain security checks (mint authority, freeze "
                     f"authority, honeypot, RugCheck) don't apply — "
                     f"{e(m['name'])} has no Solana contract.</li>")
    else:
        if sec["rpc_exists"]:
            parts.append(f"<li>Mint authority (Solana RPC): <strong>"
                         f"{'revoked' if not sec['rpc_mint_auth'] else e(sec['rpc_mint_auth'])}</strong></li>")
            parts.append(f"<li>Freeze authority (Solana RPC): <strong>"
                         f"{'revoked' if not sec['rpc_freeze_auth'] else e(sec['rpc_freeze_auth'])}</strong></li>")
        elif sec["rpc_note"]:
            parts.append(f"<li>Solana RPC check failed: {e(sec['rpc_note'])}</li>")
        else:
            parts.append("<li>Solana RPC: mint account not found.</li>")
        if sec["info_mint_auth"] is not None or sec["info_freeze_auth"] is not None:
            parts.append(f"<li>CoinGecko onchain info: mint_authority="
                         f"{e(str(sec['info_mint_auth']))}, freeze_authority="
                         f"{e(str(sec['info_freeze_auth']))}</li>")
        if sec["rug_available"]:
            pct = sec["rug_lp_locked_pct"]
            pct_txt = f"<strong>{pct:.1f}%</strong>" if pct is not None else "n/a"
            parts.append(f"<li>LP locked (RugCheck): {pct_txt} "
                         f"(<a href='{e(sec['rug_report_url'])}'>full report</a>)</li>")
        elif sec["rug_note"]:
            parts.append(f"<li>RugCheck: {e(sec['rug_note'])}</li>")
        else:
            parts.append("<li>RugCheck: no report yet for this token.</li>")
        parts.append(f"<li>Honeypot flag: <strong>{e(_honeypot_label(sec['is_honeypot']))}</strong></li>")
        if sec["gt_score"] is not None:
            parts.append(f"<li>GeckoTerminal score: <strong>{sec['gt_score']:.0f}/100</strong>"
                         + (" (verified)" if sec["gt_verified"] else "") + "</li>")
        if sec["dev_holding"] is not None:
            parts.append(f"<li>Developer holding: <strong>{float(sec['dev_holding']):.1f}%</strong></li>")
    parts.append("</ul>")

    parts.append("<h2>5. Peer comparison</h2>")
    if m["peers"]["items"]:
        cat_slug = m["peers"].get("category_id") or ""
        parts.append(f"<p>Category: <a href='https://www.coingecko.com/en/categories/{e(cat_slug)}'>"
                     f"{e(m['peers']['category'] or '')}</a></p>")
        rows = [["Token", "Price", "Market cap", "24h change"]]
        rows.append([f"<strong>{e(m['name'])} ({e(m['symbol'])})</strong>",
                     e(fmt_price(p["price"])), e(fmt_usd(p["market_cap"])),
                     e(fmt_pct(p["chg24"]))])
        for peer in m["peers"]["items"]:
            rows.append([
                f"<a href='{e(peer['url'])}'>{e(peer['name'])} ({e(peer['symbol'])})</a>",
                e(fmt_price(peer["price"])), e(fmt_usd(peer["market_cap"])),
                e(fmt_pct(peer["chg24"])),
            ])
        parts.append(table(rows))
        stacks = _stacks_up_line(m)
        if stacks:
            parts.append(f"<p>{e(stacks)}</p>")
    else:
        parts.append("<p>No peer data available for this token's categories.</p>")

    parts.append("<h2>Sources &amp; method</h2><ul>")
    if m["coin_id"]:
        parts.append(f"<li>Market data: CoinGecko <code>/coins/{e(m['coin_id'])}</code>, "
                     f"<code>/coins/{e(m['coin_id'])}/market_chart</code> (30d), "
                     f"<code>/coins/markets</code>.</li>")
    else:
        parts.append("<li>Market data: no CoinGecko coin page — price, FDV "
                     "and volume come from GeckoTerminal onchain data.</li>")
    if m.get("coverage") != "market-only":
        parts.append(f"<li>Onchain data: CoinGecko <code>/onchain/networks/solana/tokens/"
                     f"{e(m['mint'])}</code>, <code>/info</code>, "
                     f"<code>/top_holders</code>, <code>/pools</code>.</li>")
        parts.append("<li>Mint authority: read directly from Solana mainnet RPC "
                     "(<code>getAccountInfo</code>, SPL Token Mint layout).</li>")
    parts.append(f"<li>Generated {e(m['generated_at'])}. {e(ATTRIBUTION)}.</li>")
    parts.append("</ul>")
    parts.append("<p><em>This memo is research, not investment advice. Figures "
                 "change by the minute; open the linked CoinGecko pages to verify.</em></p>")
    return "\n".join(parts)
