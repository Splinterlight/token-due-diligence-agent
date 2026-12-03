"""Assemble a due-diligence memo from CoinGecko + Solana RPC data.

Every figure in the memo is taken from a live API response and carries a
link back to the CoinGecko / GeckoTerminal page it came from. Nothing is
invented: if a data point is unavailable, the memo says so.
"""
from __future__ import annotations

import html
from datetime import datetime, timezone

from .coingecko import CoinGeckoClient, NotFound
from .i18n import FLAG_PLAIN, risk_label, status_label, tr
from .resolve import NotSolanaToken, resolve
from .rugcheck import (
    REPORT_URL as RUGCHECK_REPORT_URL,
)
from .rugcheck import RugCheckError, get_summary as get_rugcheck_summary
from .solana_rpc import SolanaRpcError, get_mint_info

COINGECKO_COIN_URL = "https://www.coingecko.com/en/coins/{coin_id}"
GECKO_TERMINAL_TOKEN_URL = "https://www.geckoterminal.com/solana/tokens/{mint}"
GECKO_TERMINAL_POOL_URL = "https://www.geckoterminal.com/solana/pools/{pool}"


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


def _honeypot_label(value, lang: str = "en") -> str:
    """Render the honeypot field honestly: True means flagged, anything
    else means not flagged (the API often returns the string "unknown")."""
    if value is True:
        return tr(lang, "hp_flagged")
    if value is False:
        return tr(lang, "hp_no")
    return tr(lang, "hp_unknown")


def _lead_sentence(flag, top10_share, top1_share, dev_holding, gt_score,
                   top_pool, lang: str = "en", chg30=None) -> str:
    """One-sentence bottom line from the worst red flag found. Dispatches
    on the flag's stable key, not its display title, so it works in every
    language."""
    _, key, _, _ = flag
    if key == "honeypot":
        return tr(lang, "lead_honeypot")
    if key == "mint_active":
        return tr(lang, "lead_mint")
    if key == "freeze_active":
        return tr(lang, "lead_freeze")
    if key == "top10_half":
        return tr(lang, "lead_top10_half", pct=top10_share)
    if key == "top10_high":
        return tr(lang, "lead_top10", pct=top10_share)
    if key == "top1":
        return tr(lang, "lead_top1", pct=top1_share)
    if key == "dev":
        return tr(lang, "lead_dev", pct=float(dev_holding))
    if key == "gt":
        return tr(lang, "lead_gt", score=gt_score)
    if key == "thin":
        return tr(lang, "lead_thin",
                   usd=fmt_usd(top_pool['reserve_usd']))
    if key == "decline" and chg30 is not None:
        return tr(lang, "lead_decline", pct=abs(chg30))
    if key == "mint_not_found":
        return tr(lang, "lead_notfound")
    return ""


def _plain_words(lang, *, rpc_exists, mint_live, freeze_live, rpc_note,
                 is_honeypot, top10_share, rug_lp_locked, has_pools,
                 top_pool_reserve, chg30, market_only=False) -> list[str]:
    """2–4 plain-language sentences from the same facts as the verdict.
    No jargon, no invented numbers, no advice — just what the checks mean
    for a reader who has never bought crypto."""
    if market_only:
        s = [tr(lang, "plain_market_only")]
        if chg30 is not None and chg30 <= -30:
            s.append(tr(lang, "plain_decline", pct=abs(chg30)))
        return s
    s = []
    if rpc_exists:
        if not mint_live and not freeze_live:
            s.append(tr(lang, "plain_both_revoked"))
        else:
            if mint_live:
                s.append(tr(lang, "plain_mint_live"))
            if freeze_live:
                s.append(tr(lang, "plain_freeze_live"))
    elif rpc_note:
        s.append(tr(lang, "plain_rpc_fail"))
    if is_honeypot is True:
        s.append(tr(lang, "plain_honeypot"))
    if top10_share is not None and top10_share >= 50:
        s.append(tr(lang, "plain_top10_half", pct=top10_share))
    elif top10_share is not None and top10_share >= 35:
        s.append(tr(lang, "plain_top10_high", pct=top10_share))
    if has_pools and rug_lp_locked is not None and rug_lp_locked < 50:
        s.append(tr(lang, "plain_lp_low", pct=rug_lp_locked))
    if top_pool_reserve and top_pool_reserve < 100_000:
        s.append(tr(lang, "plain_thin", usd=fmt_usd(top_pool_reserve)))
    if chg30 is not None and chg30 <= -30:
        s.append(tr(lang, "plain_decline", pct=abs(chg30)))
    if not s:
        s.append(tr(lang, "plain_clean"))
    return s[:4]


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


def build_memo(client: CoinGeckoClient, query: str, lang: str = "en") -> dict:
    """Fetch everything and return a memo dict ready for rendering.
    ``lang`` is "en" or "zh"; every user-facing string in the memo is
    produced in that language (numbers, links and addresses unchanged)."""
    T = lambda k, **kw: tr(lang, k, **kw)
    try:
        res = resolve(client, query)
    except NotSolanaToken as exc:
        return build_market_memo(client, query, exc.coin_id, exc.name,
                                 exc.symbol, lang)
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
        rug_note = T("rug_na")
    else:
        try:
            rug = get_rugcheck_summary(mint)
        except RugCheckError as exc:
            rug_note = T("rug_failed", exc=exc)
    rug_lp_locked = _to_float((rug or {}).get("lpLockedPct"))
    rug_risks = (rug or {}).get("risks") or []

    # ---- red flags ----------------------------------------------------
    # Each flag is (severity, key, title, detail). The key is the stable
    # internal id — lead sentence, tile dedup and plain words dispatch on
    # it; title/detail are the translated display strings.
    flags = []
    if is_honeypot is True:
        flags.append(("critical", "honeypot", T("f_honeypot"),
                      T("fd_honeypot")))
    if rpc and rpc.get("exists") and rpc_mint_auth:
        flags.append(("high", "mint_active", T("f_mint"),
                      T("fd_mint", addr=_short_addr(rpc_mint_auth))))
    if rpc and rpc.get("exists") and rpc_freeze_auth:
        flags.append(("high", "freeze_active", T("f_freeze"),
                      T("fd_freeze", addr=_short_addr(rpc_freeze_auth))))
    if top10_share is not None and top10_share >= 50:
        detail = T("fd_top10", pct=top10_share)
        if holder_count:
            detail += T("fd_top10_holders", n=holder_count)
        if top1_pool_name:
            detail += T("fd_top10_pool", pool=top1_pool_name)
        flags.append(("high", "top10_half", T("f_top10_half"), detail))
    elif top10_share is not None and top10_share >= 35:
        detail = T("fd_top10", pct=top10_share)
        if holder_count:
            detail += T("fd_top10_holders", n=holder_count)
        if top1_pool_name:
            detail += T("fd_top10_pool", pool=top1_pool_name)
        flags.append(("medium", "top10_high", T("f_top10_high"), detail))
    if top1_share is not None and top1_share >= 10 and not top1_pool_name:
        flags.append(("medium", "top1", T("f_top1"),
                      T("fd_top1", pct=top1_share)))
    if dev_holding is not None and _to_float(dev_holding) and _to_float(dev_holding) > 5:
        flags.append(("medium", "dev", T("f_dev"),
                      T("fd_dev", pct=float(dev_holding))))
    if gt_score is not None and gt_score < 40:
        flags.append(("medium", "gt", T("f_gt"),
                      T("fd_gt", score=gt_score)))
    if top_pool and top_pool["reserve_usd"] and top_pool["reserve_usd"] < 100_000:
        flags.append(("medium", "thin", T("f_thin"),
                      T("fd_thin", usd=fmt_usd(top_pool["reserve_usd"]))))
    if vol24 and market_cap and vol24 / market_cap < 0.01:
        flags.append(("low", "turnover", T("f_turnover"),
                      T("fd_turnover", pct=vol24 / market_cap * 100)))
    if chg30 is not None and chg30 <= -30:
        flags.append(("low", "decline", T("f_decline"),
                      T("fd_decline", pct=abs(chg30))))
    if rpc_note:
        flags.append(("low", "rpc_unavailable", T("f_rpc"),
                      T("fd_rpc", note=rpc_note)))
    if rpc and not rpc.get("exists"):
        flags.append(("medium", "mint_not_found", T("f_mint_notfound"),
                      T("fd_mint_notfound")))
    # RugCheck LP lock: only meaningful when the token actually has pools.
    if pools and rug_lp_locked is not None and rug_lp_locked < 10:
        flags.append(("medium", "lp_low", T("f_lp_low"),
                      T("fd_lp_low", pct=rug_lp_locked)))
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
        detail = T("fd_rug",
                   desc=(r.get("description") or ""),
                   value=(f" ({r.get('value')})" if r.get("value") else ""))
        if level == "danger":
            # Danger names come from RugCheck itself; keep them as-is.
            flags.append(("high", "rug_danger", rname, detail))
        elif level == "warn" and rname == "Copycat token":
            flags.append(("medium", "copycat", T("f_copycat"), detail))

    severity_rank = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((severity_rank[s] for s, _, _, _ in flags), default=-1)
    risk = (
        "High" if worst >= 2 else "Medium" if worst == 1 else "Low"
    )

    # Bottom line: lead with the single most important finding, so the
    # first sentence a reader sees is the conclusion, not a price quote.
    lead = ""
    worst_flag = None
    if flags:
        worst_flag = max(flags, key=lambda f: severity_rank[f[0]])
        lead = _lead_sentence(worst_flag, top10_share, top1_share,
                              dev_holding, gt_score, top_pool, lang, chg30)
    lead_covers_top10 = bool(worst_flag) and worst_flag[1] in (
        "top10_half", "top10_high")
    parts = []
    if lead:
        parts.append(lead)
    parts.append(T("v_trades", name=name, symbol=symbol,
                   price=fmt_price(price), mcap=fmt_usd(market_cap)))
    if is_native:
        parts.append(T("v_native"))
    if rpc and rpc.get("exists") and not rpc_mint_auth and not rpc_freeze_auth:
        parts.append(T("v_revoked"))
    if top10_share is not None and not lead_covers_top10:
        parts.append(T("v_top10", pct=top10_share))
    if chg30 is not None:
        parts.append(T("v_chg30", pct=fmt_pct(chg30)))
    verdict = "".join(parts) if lang == "zh" else " ".join(parts)

    # Verdict tiles: the same findings, as Pass / Warn / Fail checks, plus
    # a one-line trust bar for the memo header. Every tile carries a
    # "plain" one-liner — the same finding in everyday language.
    checks = []
    if rpc and rpc.get("exists"):
        checks.append({
            "name": T("c_mint"),
            "status": "Fail" if rpc_mint_auth else "Pass",
            "note": (T("note_mint_live", addr=_short_addr(rpc_mint_auth))
                     if rpc_mint_auth else T("note_mint_revoked")),
            "plain": T("p_mint_fail") if rpc_mint_auth else T("p_mint_pass"),
        })
        checks.append({
            "name": T("c_freeze"),
            "status": "Fail" if rpc_freeze_auth else "Pass",
            "note": (T("note_freeze_live", addr=_short_addr(rpc_freeze_auth))
                     if rpc_freeze_auth else T("note_freeze_revoked")),
            "plain": (T("p_freeze_fail") if rpc_freeze_auth
                      else T("p_freeze_pass")),
        })
    elif rpc_note:
        checks.append({"name": T("c_mint"), "status": "—",
                       "note": T("note_mint_unavailable"),
                       "plain": T("p_mint_na")})
        checks.append({"name": T("c_freeze"), "status": "—",
                       "note": T("note_mint_unavailable"),
                       "plain": T("p_mint_na")})
    else:
        checks.append({"name": T("c_mint"), "status": "Warn",
                       "note": T("note_mint_notfound"),
                       "plain": T("p_mint_warn")})
        checks.append({"name": T("c_freeze"), "status": "Warn",
                       "note": T("note_mint_notfound"),
                       "plain": T("p_mint_warn")})
    if pools and not is_native:
        if rug_lp_locked is None:
            checks.append({"name": T("c_lp"), "status": "—",
                           "note": T("note_lp_none"),
                           "plain": T("p_lp_na")})
        elif rug_lp_locked >= 50:
            checks.append({"name": T("c_lp"), "status": "Pass",
                           "note": T("note_lp_pass", pct=rug_lp_locked),
                           "plain": T("p_lp_pass")})
        elif rug_lp_locked >= 10:
            checks.append({"name": T("c_lp"), "status": "Warn",
                           "note": T("note_lp_low", pct=rug_lp_locked),
                           "plain": T("p_lp_warn")})
        else:
            checks.append({"name": T("c_lp"), "status": "Fail",
                           "note": T("note_lp_low", pct=rug_lp_locked),
                           "plain": T("p_lp_fail")})
    if top10_share is None:
        checks.append({"name": T("c_top10"), "status": "—",
                       "note": T("note_no_holders"),
                       "plain": T("p_top10_na")})
    else:
        note = T("note_top10", pct=top10_share)
        if holder_count:
            note += T("note_top10_holders", n=holder_count)
        if top1_pool_name:
            note += T("note_top10_pool")
        _top10_status = ("Fail" if top10_share >= 50 else
                         "Warn" if top10_share >= 35 else "Pass")
        checks.append({
            "name": T("c_top10"),
            "status": _top10_status,
            "note": note,
            "plain": (T("p_top10_fail") if _top10_status == "Fail" else
                      T("p_top10_warn") if _top10_status == "Warn" else
                      T("p_top10_pass")),
        })
    checks.append({
        "name": T("c_honeypot"),
        "status": "Fail" if is_honeypot is True else "Pass",
        "note": (T("note_hp_flagged") if is_honeypot is True
                 else T("note_hp_ok")),
        "plain": T("p_hp_fail") if is_honeypot is True else T("p_hp_pass"),
    })
    if not pools:
        checks.append({"name": T("c_liquidity"), "status": "Fail",
                       "note": T("note_liq_none"),
                       "plain": T("p_liq_fail")})
    elif top_pool["reserve_usd"] and top_pool["reserve_usd"] < 100_000:
        checks.append({"name": T("c_liquidity"), "status": "Warn",
                       "note": T("note_liq_thin",
                                 usd=fmt_usd(top_pool["reserve_usd"])),
                       "plain": T("p_liq_warn")})
    else:
        checks.append({"name": T("c_liquidity"), "status": "Pass",
                       "note": T("note_liq_ok",
                                 usd=fmt_usd(top_pool["reserve_usd"])),
                       "plain": T("p_liq_pass")})
    if gt_score is None:
        checks.append({"name": T("c_gt"), "status": "—",
                       "note": T("note_gt_none"),
                       "plain": T("p_gt_na")})
    else:
        checks.append({"name": T("c_gt"),
                       "status": "Warn" if gt_score < 40 else "Pass",
                       "note": T("note_gt", score=gt_score),
                       "plain": (T("p_gt_warn") if gt_score < 40
                                 else T("p_gt_pass"))})
    # Any flag not already represented by a tile above becomes its own tile.
    _tiled = {
        "honeypot", "mint_active", "freeze_active",
        "top10_half", "top10_high", "top1", "thin", "gt",
        "mint_not_found", "rpc_unavailable", "lp_low",
    }
    for sev, key, title, detail in flags:
        if key in _tiled:
            continue
        plain_key = FLAG_PLAIN.get(key)
        checks.append({
            "name": title,
            "status": "Fail" if sev in ("critical", "high") else "Warn",
            "note": detail,
            "plain": T(plain_key) if plain_key else "",
        })

    trust_bits = []
    if rpc and rpc.get("exists"):
        trust_bits.append(T("trust_mint_revoked") if not rpc_mint_auth
                          else T("trust_mint_live"))
        trust_bits.append(T("trust_freeze_revoked") if not rpc_freeze_auth
                          else T("trust_freeze_live"))
    if rug_lp_locked is not None:
        trust_bits.append(T("trust_lp", pct=rug_lp_locked))
    if top10_share is not None:
        trust_bits.append(T("trust_top10", pct=top10_share))
    trust_bar = " · ".join(trust_bits)

    plain = _plain_words(
        lang,
        rpc_exists=bool(rpc and rpc.get("exists")),
        mint_live=bool(rpc_mint_auth),
        freeze_live=bool(rpc_freeze_auth),
        rpc_note=rpc_note,
        is_honeypot=is_honeypot,
        top10_share=top10_share,
        rug_lp_locked=rug_lp_locked,
        has_pools=bool(pools),
        top_pool_reserve=top_pool["reserve_usd"] if top_pool else None,
        chg30=chg30,
    )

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
        "lang": lang,
        "risk": risk,
        "verdict": verdict,
        "flags": [{"severity": s, "title": t, "detail": d}
                  for s, _k, t, d in flags],
        "checks": checks,
        "trust_bar": trust_bar,
        "plain": plain,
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
        "mint_note": (T("mint_note") if is_native else None),
    }
    return memo


def build_market_memo(client: CoinGeckoClient, query: str, coin_id: str,
                      name: str, symbol: str, lang: str = "en") -> dict:
    """Market-only memo for a coin with a CoinGecko page but no Solana
    contract (e.g. ZEC, NEAR). Onchain checks don't apply; the memo says
    so and gives the market data and peer comparison it can."""
    T = lambda k, **kw: tr(lang, k, **kw)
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
        flags.append(("low", "turnover", T("f_turnover"),
                      T("fd_turnover", pct=vol24 / market_cap * 100)))
    if chg30 is not None and chg30 <= -30:
        flags.append(("low", "decline", T("f_decline"),
                      T("fd_decline", pct=abs(chg30))))
    severity_rank = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((severity_rank[s] for s, _, _, _ in flags), default=-1)
    risk = "High" if worst >= 2 else "Medium" if worst == 1 else "Low"

    lead = ""
    if flags:
        worst_flag = max(flags, key=lambda f: severity_rank[f[0]])
        lead = _lead_sentence(worst_flag, None, None, None, None, None,
                              lang, chg30)
    parts = []
    if lead:
        parts.append(lead)
    parts.append(T("v_trades", name=name, symbol=symbol,
                   price=fmt_price(price), mcap=fmt_usd(market_cap)))
    parts.append(T("v_market_only", name=name))
    if chg30 is not None:
        parts.append(T("v_chg30", pct=fmt_pct(chg30)))
    verdict = "".join(parts) if lang == "zh" else " ".join(parts)

    checks = []
    for sev, key, title, detail in flags:
        plain_key = FLAG_PLAIN.get(key)
        checks.append({
            "name": title,
            "status": "Fail" if sev in ("critical", "high") else "Warn",
            "note": detail,
            "plain": T(plain_key) if plain_key else "",
        })

    plain = _plain_words(
        lang,
        rpc_exists=False, mint_live=False, freeze_live=False, rpc_note=None,
        is_honeypot=None, top10_share=None, rug_lp_locked=None,
        has_pools=False, top_pool_reserve=None, chg30=chg30,
        market_only=True,
    )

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
        "lang": lang,
        "risk": risk,
        "verdict": verdict,
        "flags": [{"severity": s, "title": t, "detail": d}
                  for s, _k, t, d in flags],
        "checks": checks,
        "trust_bar": "",
        "plain": plain,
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
    lang = m.get("lang", "en")
    peers = m["peers"]
    med_mcap = peers.get("median_mcap")
    med_chg = peers.get("median_chg24")
    if med_mcap is None and med_chg is None:
        return ""
    bits = []
    mcap = m["price"]["market_cap"]
    if med_mcap and mcap:
        bits.append(tr(lang, "peers_stacks_mcap", mcap=fmt_usd(mcap),
                       x=mcap / med_mcap, med=fmt_usd(med_mcap)))
    if med_chg is not None and m["price"]["chg24"] is not None:
        bits.append(tr(lang, "peers_stacks_chg",
                       a=fmt_pct(m["price"]["chg24"]), b=fmt_pct(med_chg)))
    if not bits:
        return ""
    sep = "；" if lang == "zh" else "; "
    return tr(lang, "peers_stacks", bits=sep.join(bits))


def render_markdown(m: dict) -> str:
    lang = m.get("lang", "en")
    T = lambda k, **kw: tr(lang, k, **kw)
    p, liq, h, sec = m["price"], m["liquidity"], m["holders"], m["security"]
    L = []
    L.append("# " + T("memo_title", name=m['name'], symbol=m['symbol']))
    L.append("")
    if m.get("coverage") == "market-only":
        L.append(T("coverage_line", name=m['name'], ts=m['generated_at']))
        L.append(f"CoinGecko: [{m['name']}]({m['coin_url']})")
    else:
        mint_line = f"{T('mint_label')} `{m['mint']}`"
        if m.get("mint_note"):
            mint_line += f" ({m['mint_note']})"
        L.append(mint_line + f"  ·  {T('generated', ts=m['generated_at'])}")
        if m["coin_url"]:
            L.append(f"CoinGecko: [{m['name']}]({m['coin_url']})  ·  "
                     f"GeckoTerminal: [{T('token_page')}]({m['gt_token_url']})")
        else:
            L.append(f"{T('no_coin_page')}  ·  "
                     f"GeckoTerminal: [{T('token_page')}]({m['gt_token_url']})")
    L.append("")
    _colon = "：" if lang == "zh" else ": "
    _dash = "——" if lang == "zh" else " — "
    L.append(f"**{T('risk_rating')}{_colon}{risk_label(lang, m['risk'])}**{_dash}{m['verdict']}")
    L.append("")
    if m.get("trust_bar"):
        L.append(f"{T('trust')}{_colon}{m['trust_bar']}")
        L.append("")
    if m.get("plain"):
        L.append(f"## {T('h_plain')}")
        L.append("")
        L.append("".join(m["plain"]) if lang == "zh" else " ".join(m["plain"]))
        L.append("")
    L.append(f"## {T('h_verdict')}")
    L.append("")
    if m["checks"]:
        L.append(f"| {T('th_check')} | {T('th_status')} | {T('th_note')} |")
        L.append("|---|---|---|")
        for c in m["checks"]:
            note = c['note']
            if c.get("plain"):
                note = f"{note} — {c['plain']}"
            L.append(f"| {c['name']} | {status_label(lang, c['status'])} | {note} |")
    else:
        L.append(T("no_checks"))
    L.append("")
    L.append(f"## {T('h_price')}")
    L.append("")
    L.append(f"| {T('th_metric')} | {T('th_value')} |")
    L.append("|---|---|")
    L.append(f"| {T('m_price')} | [{fmt_price(p['price'])}]({m['price_url']}) |")
    L.append(f"| {T('m_mcap')} | [{fmt_usd(p['market_cap'])}]({m['price_url']}) |")
    L.append(f"| {T('m_fdv')} | {fmt_usd(p['fdv'])} |")
    L.append(f"| {T('m_vol24')} | {fmt_usd(p['vol24'])} |")
    L.append(f"| {T('m_chg24')} | {fmt_pct(p['chg24'])} |")
    L.append(f"| {T('m_chg7')} | {fmt_pct(p['chg7'])} |")
    L.append(f"| {T('m_chg30')} | {fmt_pct(p['chg30'])} |")
    if p["range30"]:
        L.append(f"| {T('m_range')} | {fmt_price(p['range30']['low'])} – "
                 f"{fmt_price(p['range30']['high'])} |")
    L.append(f"| {T('m_circ')} | {fmt_num(p['circulating'])} |")
    L.append(f"| {T('m_total')} | {fmt_num(p['total_supply'])} |")
    L.append(f"| {T('m_max')} | {fmt_num(p['max_supply']) if p['max_supply'] else 'n/a'} |")
    L.append("")
    if m["coin_data_missing"]:
        L.append(T("coin_data_missing_note"))
        L.append("")
    L.append(f"## {T('h_liquidity')}")
    L.append("")
    if liq["pools"]:
        L.append(f"| {T('th_pool')} | {T('th_reserve')} | {T('th_vol24')} |")
        L.append("|---|---|---|")
        for pool in liq["pools"]:
            L.append(f"| [{pool['name']}]({pool['url']}) | "
                     f"{fmt_usd(pool['reserve_usd'])} | "
                     f"{fmt_usd(pool['volume_h24'])} |")
        L.append("")
        if liq["total_pool_reserve"]:
            L.append(T("pools_total", n=len(liq['pools']),
                       usd=fmt_usd(liq['total_pool_reserve']),
                       url=m['gt_token_url']))
        if liq["sell_impact_10k"] is not None:
            L.append(T("sell_impact", pct=liq['sell_impact_10k']))
        L.append("")
    else:
        if m.get("coverage") == "market-only":
            L.append(T("no_pools_market", name=m['name']))
        else:
            L.append(T("no_pools"))
        L.append("")
    L.append(f"## {T('h_holders')}")
    L.append("")
    if m.get("coverage") == "market-only":
        L.append(T("holders_market_only", name=m['name']))
        L.append("")
    else:
        L.append(T("holders_total", n=fmt_num(h['count']))
                 + (f" ([{T('token_page')}]({m['gt_token_url']}))" if h["count"] else ""))
    if h["top10_share"] is not None:
        L.append(T("holders_top10", pct=h['top10_share']))
    L.append("")
    if h["top_holders"]:
        L.append(f"| {T('th_rank')} | {T('th_holder')} | {T('th_share')} | {T('th_value_usd')} |")
        L.append("|---|---|---|---|")
        for row in h["top_holders"][:5]:
            addr = row.get("address", "")
            note = (T("pool_note")
                    if addr in h.get("pool_addresses", {}) else "")
            L.append(f"| {row.get('rank')} | "
                     f"`{_short_addr(addr)}`{note} | "
                     f"{_to_float(row.get('percentage')) or 0:.2f}% | "
                     f"{fmt_usd(_to_float(row.get('value')))} |")
        L.append("")
        L.append(T("concentration_note"))
        L.append("")
    L.append(f"## {T('h_security')}")
    L.append("")
    if m.get("coverage") == "market-only":
        L.append("- " + T("sec_market_only", name=m['name']))
    else:
        if sec["rpc_exists"]:
            L.append("- " + T("sec_mint", value=T("sec_revoked") if not sec['rpc_mint_auth'] else sec['rpc_mint_auth']))
            L.append("- " + T("sec_freeze", value=T("sec_revoked") if not sec['rpc_freeze_auth'] else sec['rpc_freeze_auth']))
        elif sec["rpc_note"]:
            L.append("- " + T("sec_rpc_failed", note=sec['rpc_note']))
        else:
            L.append("- " + T("sec_rpc_notfound"))
        if sec["info_mint_auth"] is not None or sec["info_freeze_auth"] is not None:
            L.append("- " + T("sec_info", a=sec['info_mint_auth'],
                              b=sec['info_freeze_auth']))
        if sec["rug_available"]:
            pct = sec["rug_lp_locked_pct"]
            pct_txt = f"**{pct:.1f}%**" if pct is not None else "n/a"
            L.append("- " + T("sec_lp", pct=pct_txt,
                              url=sec['rug_report_url']))
        elif sec["rug_note"]:
            L.append("- " + T("sec_rug_note", note=sec['rug_note']))
        else:
            L.append("- " + T("sec_rug_none"))
        L.append("- " + T("sec_hp", label=_honeypot_label(sec['is_honeypot'], lang)))
        if sec["gt_score"] is not None:
            L.append("- " + T("sec_gt", score=sec['gt_score'])
                     + (T("sec_gt_verified") if sec["gt_verified"] else ""))
        if sec["dev_holding"] is not None:
            L.append("- " + T("sec_dev", pct=float(sec['dev_holding'])))
    L.append("")
    L.append(f"## {T('h_peers')}")
    L.append("")
    if m["peers"]["items"]:
        cat_slug = m["peers"].get("category_id") or ""
        L.append(T("peers_category", cat=m['peers']['category'],
                   url=f"https://www.coingecko.com/en/categories/{cat_slug}"))
        L.append("")
        L.append(f"| {T('th_token')} | {T('th_price')} | {T('th_mcap')} | {T('th_chg24')} |")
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
        L.append(T("peers_none"))
        L.append("")
    L.append(f"## {T('h_sources')}")
    L.append("")
    if m["coin_id"]:
        L.append("- " + T("src_market", coin=m['coin_id']))
    else:
        L.append("- " + T("src_market_none"))
    if m.get("coverage") != "market-only":
        L.append("- " + T("src_onchain", mint=m['mint']))
        L.append("- " + T("src_mint"))
    L.append("- " + T("src_generated", ts=m['generated_at'],
                      attr=T("attribution")))
    L.append("")
    L.append(f"_{T('disclaimer')}_")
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
    lang = m.get("lang", "en")
    T = lambda k, **kw: tr(lang, k, **kw)
    p, liq, h, sec = m["price"], m["liquidity"], m["holders"], m["security"]
    e = html.escape

    def risk_badge(risk: str) -> str:
        color = {"High": "#dc2626", "Medium": "#d97706", "Low": "#059669"}[risk]
        return (f'<span style="background:{color};color:#fff;padding:2px 10px;'
                f'border-radius:999px;font-weight:600">'
                f"{e(risk_label(lang, risk))}</span>")

    parts = []
    parts.append(f"<h1>{e(T('memo_title', name=m['name'], symbol=m['symbol']))}</h1>")
    if m.get("coverage") == "market-only":
        parts.append(
            f"<p class='meta'>{e(T('coverage_line', name=m['name'], ts=m['generated_at']))}<br>"
            f"<a href='{e(m['coin_url'])}'>{e(T('coin_page'))}</a></p>"
        )
    else:
        if m["coin_url"]:
            cg_link = f"<a href='{e(m['coin_url'])}'>{e(T('coin_page'))}</a> · "
        else:
            cg_link = f"{e(T('no_coin_page'))} · "
        mint_note = f" ({e(m['mint_note'])})" if m.get("mint_note") else ""
        parts.append(
            f"<p class='meta'>{e(T('mint_label'))} <code>{e(m['mint'])}</code>{mint_note} · "
            f"{e(T('generated', ts=m['generated_at']))}<br>"
            f"{cg_link}"
            f"<a href='{e(m['gt_token_url'])}'>{e(T('token_page'))}</a></p>"
        )
    _colon = "：" if lang == "zh" else ": "
    _dash = "——" if lang == "zh" else " — "
    parts.append(f"<p><strong>{e(T('risk_rating'))}{_colon}{risk_badge(m['risk'])}</strong>{_dash}"
                 f"{e(m['verdict'])}</p>")
    if m.get("trust_bar"):
        parts.append(f"<p class='trust'>{e(T('trust'))}{_colon}{e(m['trust_bar'])}</p>")
    if m.get("plain"):
        parts.append(f"<h2>{e(T('h_plain'))}</h2>")
        _plain_text = "".join(m["plain"]) if lang == "zh" else " ".join(m["plain"])
        parts.append(f"<div class='plain'><p>{e(_plain_text)}</p></div>")
    if p["spark"]:
        parts.append(f"<h3>{e(T('h_spark'))}</h3>" + _sparkline_svg(p["spark"]))

    parts.append(f"<h2>{e(T('h_verdict'))}</h2>")
    if m["checks"]:
        parts.append("<div class='tiles'>")
        for c in m["checks"]:
            cls = {"Pass": "pass", "Warn": "warn", "Fail": "fail"}.get(c["status"], "na")
            tile = (f"<div class='tile {cls}'><strong>{e(c['name'])}</strong>"
                    f"<span class='st'>{e(status_label(lang, c['status']))}</span>"
                    f"<p>{e(c['note'])}</p>")
            if c.get("plain"):
                tile += f"<p class='plain'>{e(c['plain'])}</p>"
            tile += "</div>"
            parts.append(tile)
        parts.append("</div>")
    else:
        parts.append(f"<p>{e(T('no_checks'))}</p>")

    def table(rows):
        out = ["<table>"]
        for i, row in enumerate(rows):
            tag = "th" if i == 0 else "td"
            out.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in row) + "</tr>")
        out.append("</table>")
        return "".join(out)

    parts.append(f"<h2>{e(T('h_price'))}</h2>")
    coin_link = f"<a href='{e(m['price_url'])}'>{e(fmt_price(p['price']))}</a>"
    mcap_link = f"<a href='{e(m['price_url'])}'>{e(fmt_usd(p['market_cap']))}</a>"
    rows = [
        [e(T("th_metric")), e(T("th_value"))],
        [e(T("m_price")), coin_link],
        [e(T("m_mcap")), mcap_link],
        [e(T("m_fdv")), e(fmt_usd(p["fdv"]))],
        [e(T("m_vol24")), e(fmt_usd(p["vol24"]))],
        [e(T("m_chg24")), e(fmt_pct(p["chg24"]))],
        [e(T("m_chg7")), e(fmt_pct(p["chg7"]))],
        [e(T("m_chg30")), e(fmt_pct(p["chg30"]))],
    ]
    if p["range30"]:
        rows.append([e(T("m_range")), e(f"{fmt_price(p['range30']['low'])} – {fmt_price(p['range30']['high'])}")])
    rows += [
        [e(T("m_circ")), e(fmt_num(p["circulating"]))],
        [e(T("m_total")), e(fmt_num(p["total_supply"]))],
        [e(T("m_max")), e(fmt_num(p["max_supply"]) if p["max_supply"] else "n/a")],
    ]
    parts.append(table(rows))
    if m["coin_data_missing"]:
        parts.append(f"<p>{e(T('coin_data_missing_note'))}</p>")

    parts.append(f"<h2>{e(T('h_liquidity'))}</h2>")
    if liq["pools"]:
        rows = [[e(T("th_pool")), e(T("th_reserve")), e(T("th_vol24"))]]
        for pool in liq["pools"]:
            rows.append([
                f"<a href='{e(pool['url'])}'>{e(pool['name'] or pool['address'])}</a>",
                e(fmt_usd(pool["reserve_usd"])),
                e(fmt_usd(pool["volume_h24"])),
            ])
        parts.append(table(rows))
        if liq["total_pool_reserve"]:
            parts.append(f"<p>{T('pools_total_html', n=len(liq['pools']), usd=e(fmt_usd(liq['total_pool_reserve'])))}</p>")
        if liq["sell_impact_10k"] is not None:
            parts.append(f"<p>{T('sell_impact_html', pct=liq['sell_impact_10k'])}</p>")
    else:
        if m.get("coverage") == "market-only":
            parts.append(f"<p>{e(T('no_pools_market', name=m['name']))}</p>")
        else:
            parts.append(f"<p>{e(T('no_pools'))}</p>")

    parts.append(f"<h2>{e(T('h_holders'))}</h2>")
    if m.get("coverage") == "market-only":
        parts.append(f"<p>{e(T('holders_market_only', name=m['name']))}</p>")
    else:
        parts.append(f"<p>{T('holders_total_html', n=e(fmt_num(h['count'])))}"
                     + (f" (<a href='{e(m['gt_token_url'])}'>{e(T('token_page'))}</a>)" if h["count"] else "") + "</p>")
    if h["top10_share"] is not None:
        parts.append(f"<p>{T('holders_top10_html', pct=h['top10_share'])}</p>")
    if h["top_holders"]:
        rows = [[e(T("th_rank")), e(T("th_holder")), e(T("th_share")), e(T("th_value_usd"))]]
        for row in h["top_holders"][:5]:
            addr = row.get("address", "")
            note = (T("pool_note")
                    if addr in h.get("pool_addresses", {}) else "")
            rows.append([
                e(str(row.get("rank"))),
                f"<code>{e(_short_addr(addr))}</code>{e(note)}",
                e(f"{_to_float(row.get('percentage')) or 0:.2f}%"),
                e(fmt_usd(_to_float(row.get("value")))),
            ])
        parts.append(table(rows))
        parts.append(f"<p>{e(T('concentration_note'))}</p>")

    parts.append(f"<h2>{e(T('h_security'))}</h2><ul>")
    if m.get("coverage") == "market-only":
        parts.append(f"<li>{e(T('sec_market_only', name=m['name']))}</li>")
    else:
        if sec["rpc_exists"]:
            parts.append(f"<li>{T('sec_mint_html', value=e(T('sec_revoked')) if not sec['rpc_mint_auth'] else e(sec['rpc_mint_auth']))}</li>")
            parts.append(f"<li>{T('sec_freeze_html', value=e(T('sec_revoked')) if not sec['rpc_freeze_auth'] else e(sec['rpc_freeze_auth']))}</li>")
        elif sec["rpc_note"]:
            parts.append(f"<li>{e(T('sec_rpc_failed', note=sec['rpc_note']))}</li>")
        else:
            parts.append(f"<li>{e(T('sec_rpc_notfound'))}</li>")
        if sec["info_mint_auth"] is not None or sec["info_freeze_auth"] is not None:
            parts.append(f"<li>{e(T('sec_info', a=sec['info_mint_auth'], b=sec['info_freeze_auth']))}</li>")
        if sec["rug_available"]:
            pct = sec["rug_lp_locked_pct"]
            pct_txt = f"<strong>{pct:.1f}%</strong>" if pct is not None else "n/a"
            parts.append(f"<li>{T('sec_lp_html', pct=pct_txt, url=e(sec['rug_report_url']))}</li>")
        elif sec["rug_note"]:
            parts.append(f"<li>{e(T('sec_rug_note', note=sec['rug_note']))}</li>")
        else:
            parts.append(f"<li>{e(T('sec_rug_none'))}</li>")
        parts.append(f"<li>{T('sec_hp_html', label=e(_honeypot_label(sec['is_honeypot'], lang)))}</li>")
        if sec["gt_score"] is not None:
            parts.append(f"<li>{T('sec_gt_html', score=sec['gt_score'])}"
                         + (e(T("sec_gt_verified")) if sec["gt_verified"] else "") + "</li>")
        if sec["dev_holding"] is not None:
            parts.append(f"<li>{T('sec_dev_html', pct=float(sec['dev_holding']))}</li>")
    parts.append("</ul>")

    parts.append(f"<h2>{e(T('h_peers'))}</h2>")
    if m["peers"]["items"]:
        cat_slug = m["peers"].get("category_id") or ""
        parts.append(f"<p>{T('peers_category_html', url=e(f'https://www.coingecko.com/en/categories/{cat_slug}'), cat=e(m['peers']['category'] or ''))}</p>")
        rows = [[e(T("th_token")), e(T("th_price")), e(T("th_mcap")), e(T("th_chg24"))]]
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
        parts.append(f"<p>{e(T('peers_none'))}</p>")

    parts.append(f"<h2>{e(T('h_sources'))}</h2><ul>")
    if m["coin_id"]:
        parts.append(f"<li>{T('src_market_html', coin=e(m['coin_id']))}</li>")
    else:
        parts.append(f"<li>{e(T('src_market_none'))}</li>")
    if m.get("coverage") != "market-only":
        parts.append(f"<li>{T('src_onchain_html', mint=e(m['mint']))}</li>")
        parts.append(f"<li>{T('src_mint_html')}</li>")
    parts.append(f"<li>{e(T('src_generated', ts=m['generated_at'], attr=T('attribution')))}</li>")
    parts.append("</ul>")
    parts.append(f"<p><em>{e(T('disclaimer'))}</em></p>")
    return "\n".join(parts)
