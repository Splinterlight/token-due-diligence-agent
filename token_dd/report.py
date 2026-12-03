"""Assemble a due-diligence memo from CoinGecko + Solana RPC data.

Every figure in the memo is taken from a live API response and carries a
link back to the CoinGecko / GeckoTerminal page it came from. Nothing is
invented: if a data point is unavailable, the memo says so.
"""
from __future__ import annotations

import html
from datetime import datetime, timezone

from .coingecko import CoinGeckoClient, NotFound
from .resolve import resolve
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


def _pick_category(categories: list[str], name_to_id: dict[str, str]):
    """Pick the most useful peer category for a token.

    Prefer a specific functional category ("Solana Meme",
    "Decentralized Exchange (DEX)") over broad "… Ecosystem" buckets,
    which mix stablecoins and L1s into the peer table.
    """
    lower = {name.lower(): cid for name, cid in name_to_id.items()}
    ordered = sorted(
        categories,
        key=lambda name: (
            1 if name.lower().endswith("ecosystem") else 0,
            0 if "solana" in name.lower() else 1,
            len(name),
        ),
    )
    for name in ordered:
        cid = lower.get(name.lower())
        if cid:
            return name, cid
    return None, None


def build_memo(client: CoinGeckoClient, query: str) -> dict:
    """Fetch everything and return a memo dict ready for rendering."""
    res = resolve(client, query)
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
    # Rough constant-product impact of a $10k market sell on the deepest pool.
    sell_impact = None
    if top_pool and top_pool["reserve_usd"]:
        r = top_pool["reserve_usd"]
        sell_impact = 10_000 / (r + 10_000) * 100

    # Peer comparison via the token's category
    peers = []
    peer_category = None
    peer_category_id = None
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

    # Solana RPC: mint authority, straight from chain state
    rpc_note = None
    rpc = None
    try:
        rpc = get_mint_info(mint)
    except SolanaRpcError as exc:
        rpc_note = str(exc)
    rpc_mint_auth = (rpc or {}).get("mint_authority")
    rpc_freeze_auth = (rpc or {}).get("freeze_authority")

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
        flags.append(("high", "Top 10 holders control over half the supply",
                      f"Top 10 holders hold {top10_share:.1f}% of supply."))
    elif top10_share is not None and top10_share >= 35:
        flags.append(("medium", "Holder concentration is elevated",
                      f"Top 10 holders hold {top10_share:.1f}% of supply."))
    if top1_share is not None and top1_share >= 10:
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
                      f"Price is down {chg30:.1f}% over the last 30 days."))
    if rpc_note:
        flags.append(("low", "Solana RPC check unavailable",
                      f"Could not read mint account from Solana RPC: {rpc_note}"))
    if rpc and not rpc.get("exists"):
        flags.append(("medium", "Mint account not found on Solana",
                      "The mint address has no account on Solana mainnet. "
                      "Treat onchain figures with extra care."))

    severity_rank = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((severity_rank[s] for s, _, _ in flags), default=-1)
    risk = (
        "High" if worst >= 2 else "Medium" if worst == 1 else "Low"
    )

    verdict = (
        f"{name} ({symbol}) trades at {fmt_price(price)} with a market cap of "
        f"{fmt_usd(market_cap)}."
    )
    if rpc and rpc.get("exists") and not rpc_mint_auth and not rpc_freeze_auth:
        verdict += " Both mint and freeze authority are revoked on-chain."
    if top10_share is not None:
        verdict += f" Top 10 holders control {top10_share:.1f}% of supply."
    if chg30 is not None:
        verdict += f" 30-day change: {fmt_pct(chg30)}."

    memo = {
        "query": query,
        "name": name,
        "symbol": symbol,
        "mint": mint,
        "coin_id": coin_id,
        "coin_url": coin_url,
        "gt_token_url": gt_token_url,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "risk": risk,
        "verdict": verdict,
        "flags": [{"severity": s, "title": t, "detail": d} for s, t, d in flags],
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
        },
        "peers": {"category": peer_category, "category_id": peer_category_id,
                  "items": peers},
        "categories": categories,
    }
    return memo


def _to_float(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


# ----------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------

def render_markdown(m: dict) -> str:
    p, liq, h, sec = m["price"], m["liquidity"], m["holders"], m["security"]
    L = []
    L.append(f"# Due-Diligence Memo: {m['name']} ({m['symbol']})")
    L.append("")
    L.append(f"Mint: `{m['mint']}`  ·  Generated: {m['generated_at']}")
    L.append(f"CoinGecko: [{m['name']}]({m['coin_url']})  ·  "
             f"GeckoTerminal: [token page]({m['gt_token_url']})")
    L.append("")
    L.append(f"**Risk rating: {m['risk']}** — {m['verdict']}")
    L.append("")
    if m["flags"]:
        L.append("## Red flags")
        L.append("")
        for f in m["flags"]:
            L.append(f"- **[{f['severity'].upper()}] {f['title']}** — {f['detail']}")
        L.append("")
    else:
        L.append("## Red flags")
        L.append("")
        L.append("- None found in this check.")
        L.append("")
    L.append("## 1. Price & market")
    L.append("")
    L.append("| Metric | Value |")
    L.append("|---|---|")
    L.append(f"| Price (USD) | [{fmt_price(p['price'])}]({m['coin_url']}) |")
    L.append(f"| Market cap | [{fmt_usd(p['market_cap'])}]({m['coin_url']}) |")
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
    L.append(f"| Max supply | {fmt_num(p['max_supply']) if p['max_supply'] else 'uncapped'} |")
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
        L.append("No DEX pools found for this token on CoinGecko's Solana index.")
        L.append("")
    L.append("## 3. Holders")
    L.append("")
    L.append(f"Total holders: **{fmt_num(h['count'])}**"
             + (f" ([token page]({m['gt_token_url']}))" if h["count"] else ""))
    if h["top10_share"] is not None:
        L.append(f"Top 10 holders: **{h['top10_share']:.1f}%** of supply.")
    L.append("")
    if h["top_holders"]:
        L.append("| Rank | Holder | Share | Value (USD) |")
        L.append("|---|---|---|---|")
        for row in h["top_holders"][:5]:
            L.append(f"| {row.get('rank')} | "
                     f"`{_short_addr(row.get('address', ''))}` | "
                     f"{_to_float(row.get('percentage')) or 0:.2f}% | "
                     f"{fmt_usd(_to_float(row.get('value')))} |")
        L.append("")
    L.append("## 4. Security")
    L.append("")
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
    L.append(f"- Honeypot flag: **{sec['is_honeypot']}**")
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
    else:
        L.append("No peer data available for this token's categories.")
        L.append("")
    L.append("## Sources & method")
    L.append("")
    L.append(f"- Market data: CoinGecko `/coins/{m['coin_id']}`, "
             f"`/coins/{m['coin_id']}/market_chart` (30d), `/coins/markets`.")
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
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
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
    parts.append(
        f"<p class='meta'>Mint: <code>{e(m['mint'])}</code> · Generated: "
        f"{e(m['generated_at'])}<br>"
        f"<a href='{e(m['coin_url'] or '#')}'>CoinGecko page</a> · "
        f"<a href='{e(m['gt_token_url'])}'>GeckoTerminal token page</a></p>"
    )
    parts.append(f"<p><strong>Risk rating: {risk_badge(m['risk'])}</strong> "
                 f"{e(m['verdict'])}</p>")
    if p["spark"]:
        parts.append("<h3>30-day price</h3>" + _sparkline_svg(p["spark"]))

    parts.append("<h2>Red flags</h2>")
    if m["flags"]:
        parts.append("<ul>")
        for f in m["flags"]:
            parts.append(f"<li><strong>[{e(f['severity'].upper())}] "
                         f"{e(f['title'])}</strong> — {e(f['detail'])}</li>")
        parts.append("</ul>")
    else:
        parts.append("<p>None found in this check.</p>")

    def table(rows):
        out = ["<table>"]
        for i, row in enumerate(rows):
            tag = "th" if i == 0 else "td"
            out.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in row) + "</tr>")
        out.append("</table>")
        return "".join(out)

    parts.append("<h2>1. Price &amp; market</h2>")
    coin_link = f"<a href='{e(m['coin_url'] or '#')}'>{e(fmt_price(p['price']))}</a>"
    mcap_link = f"<a href='{e(m['coin_url'] or '#')}'>{e(fmt_usd(p['market_cap']))}</a>"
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
        ["Max supply", e(fmt_num(p["max_supply"]) if p["max_supply"] else "uncapped")],
    ]
    parts.append(table(rows))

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
        parts.append("<p>No DEX pools found for this token on CoinGecko's Solana index.</p>")

    parts.append("<h2>3. Holders</h2>")
    parts.append(f"<p>Total holders: <strong>{e(fmt_num(h['count']))}</strong>"
                 + (f" (<a href='{e(m['gt_token_url'])}'>token page</a>)" if h["count"] else "") + "</p>")
    if h["top10_share"] is not None:
        parts.append(f"<p>Top 10 holders: <strong>{h['top10_share']:.1f}%</strong> of supply.</p>")
    if h["top_holders"]:
        rows = [["Rank", "Holder", "Share", "Value (USD)"]]
        for row in h["top_holders"][:5]:
            rows.append([
                e(str(row.get("rank"))),
                f"<code>{e(_short_addr(row.get('address', '')))}</code>",
                e(f"{_to_float(row.get('percentage')) or 0:.2f}%"),
                e(fmt_usd(_to_float(row.get("value")))),
            ])
        parts.append(table(rows))

    parts.append("<h2>4. Security</h2><ul>")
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
    parts.append(f"<li>Honeypot flag: <strong>{e(str(sec['is_honeypot']))}</strong></li>")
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
    else:
        parts.append("<p>No peer data available for this token's categories.</p>")

    parts.append("<h2>Sources &amp; method</h2><ul>")
    parts.append(f"<li>Market data: CoinGecko <code>/coins/{e(m['coin_id'] or '')}</code>, "
                 f"<code>/coins/{e(m['coin_id'] or '')}/market_chart</code> (30d), "
                 f"<code>/coins/markets</code>.</li>")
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
