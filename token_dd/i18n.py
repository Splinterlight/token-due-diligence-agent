"""English / Chinese strings for memo copy.

Every user-facing fixed string in a memo (and in the web form around it)
lives here, keyed by language. Numbers, links and addresses are never
translated — only the words around them. ``tr()`` falls back to English
when a key is missing, so a gap never breaks a memo.
"""
from __future__ import annotations

LANGS = ("en", "zh")

STRINGS = {
    "en": {
        # Risk / status labels
        "risk_high": "High",
        "risk_medium": "Medium",
        "risk_low": "Low",
        "st_pass": "Pass",
        "st_warn": "Warn",
        "st_fail": "Fail",
        # Header
        "risk_rating": "Risk rating",
        "memo_title": "Due-Diligence Memo: {name} ({symbol})",
        "trust": "Trust",
        "trust_mint_revoked": "Mint ✓ revoked",
        "trust_mint_live": "Mint ✗ live",
        "trust_freeze_revoked": "Freeze ✓ revoked",
        "trust_freeze_live": "Freeze ✗ live",
        "trust_lp": "LP locked {pct:.0f}%",
        "trust_top10": "Top 10 {pct:.1f}%",
        # Section headings
        "h_verdict": "Verdict",
        "h_plain": "In plain words",
        "h_price": "1. Price & market",
        "h_liquidity": "2. Liquidity",
        "h_holders": "3. Holders",
        "h_security": "4. Security",
        "h_peers": "5. Peer comparison",
        "h_sources": "Sources & method",
        "h_spark": "30-day price",
        # Table headers
        "th_check": "Check",
        "th_status": "Status",
        "th_note": "Note",
        "th_metric": "Metric",
        "th_value": "Value",
        "th_pool": "Pool",
        "th_reserve": "Reserve (USD)",
        "th_vol24": "24h volume",
        "th_rank": "Rank",
        "th_holder": "Holder",
        "th_share": "Share",
        "th_value_usd": "Value (USD)",
        "th_token": "Token",
        "th_price": "Price",
        "th_mcap": "Market cap",
        "th_chg24": "24h change",
        # Price metrics
        "m_price": "Price (USD)",
        "m_mcap": "Market cap",
        "m_fdv": "Fully diluted valuation",
        "m_vol24": "24h volume",
        "m_chg24": "24h change",
        "m_chg7": "7d change",
        "m_chg30": "30d change",
        "m_range": "30d range",
        "m_circ": "Circulating supply",
        "m_total": "Total supply",
        "m_max": "Max supply",
        # Check names
        "c_mint": "Mint authority",
        "c_freeze": "Freeze authority",
        "c_lp": "LP locked",
        "c_top10": "Top 10 holders",
        "c_honeypot": "Honeypot",
        "c_liquidity": "Liquidity",
        "c_gt": "GT score",
        # Check notes
        "note_mint_revoked": "Revoked on-chain",
        "note_mint_live": "Live ({addr}) — new supply can be printed",
        "note_freeze_revoked": "Revoked on-chain",
        "note_freeze_live": "Live ({addr}) — holder accounts can be frozen",
        "note_mint_unavailable": "RPC check unavailable",
        "note_mint_notfound": "Mint account not found on Solana",
        "note_lp_none": "No RugCheck report yet",
        "note_lp_pass": "{pct:.0f}% of LP locked (RugCheck)",
        "note_lp_low": "Only {pct:.1f}% of LP locked (RugCheck)",
        "note_top10": "{pct:.1f}% of supply",
        "note_top10_holders": " ({n:,} holders)",
        "note_top10_pool": " — largest holder is a liquidity pool",
        "note_no_holders": "No holder data",
        "note_hp_flagged": "Flagged by CoinGecko onchain data",
        "note_hp_ok": "Not flagged",
        "note_liq_none": "No DEX pools found",
        "note_liq_thin": "Deepest pool only {usd}",
        "note_liq_ok": "Deepest pool {usd}",
        "note_gt_none": "No score",
        "note_gt": "GT score {score:.0f}/100",
        # Flag titles
        "f_honeypot": "Honeypot flag set",
        "f_mint": "Mint authority still active",
        "f_freeze": "Freeze authority still active",
        "f_top10_half": "Top 10 holders control over half the supply",
        "f_top10_high": "Holder concentration is elevated",
        "f_top1": "Single largest holder is large",
        "f_dev": "Developer wallets hold a large share",
        "f_gt": "Low GeckoTerminal score",
        "f_thin": "Thin liquidity in the deepest pool",
        "f_turnover": "Very low 24h turnover",
        "f_decline": "Sharp 30-day decline",
        "f_rpc": "Solana RPC check unavailable",
        "f_mint_notfound": "Mint account not found on Solana",
        "f_lp_low": "Little LP locked",
        "f_copycat": "Copycat token",
        # Flag details
        "fd_honeypot": ("CoinGecko's onchain info marks this token as a "
                        "honeypot (is_honeypot = true)."),
        "fd_mint": ("On-chain mint authority is set ({addr}). "
                    "The issuer can mint new supply at will."),
        "fd_freeze": ("On-chain freeze authority is set ({addr}). "
                      "The issuer can freeze holder accounts."),
        "fd_top10": "Top 10 holders hold {pct:.1f}% of supply.",
        "fd_top10_holders": " ({n:,} holders total.)",
        "fd_top10_pool": (" Largest holder is the {pool} liquidity pool "
                          "itself — pooled reserves, not a single wallet."),
        "fd_top1": "Largest holder holds {pct:.1f}% of supply.",
        "fd_dev": "Developer holding: {pct:.1f}% of supply.",
        "fd_gt": "GT score is {score:.0f}/100.",
        "fd_thin": "Deepest pool holds only {usd} in reserves.",
        "fd_turnover": "24h volume is only {pct:.1f}% of market cap.",
        "fd_decline": "Price is down {pct:.1f}% over the last 30 days.",
        "fd_rpc": "Could not read mint account from Solana RPC: {note}",
        "fd_mint_notfound": ("The mint address has no account on Solana "
                             "mainnet. Treat onchain figures with extra care."),
        "fd_lp_low": ("Only {pct:.1f}% of liquidity-pool tokens are locked "
                      "(RugCheck) — most LP could be pulled."),
        "fd_rug": "{desc}{value} — via RugCheck.",
        # Lead sentences (one-sentence bottom line)
        "lead_honeypot": "CoinGecko's onchain data flags this token as a honeypot.",
        "lead_mint": ("The mint authority is still live — new supply can be "
                      "printed at will."),
        "lead_freeze": ("The freeze authority is still live — holder accounts "
                        "can be frozen."),
        "lead_top10_half": ("Top 10 holders control {pct:.1f}% of supply — "
                            "the single biggest risk here."),
        "lead_top10": "Top 10 holders control {pct:.1f}% of supply.",
        "lead_top1": "One wallet holds {pct:.1f}% of supply.",
        "lead_dev": "Developer wallets hold {pct:.1f}% of supply.",
        "lead_gt": "GeckoTerminal scores it {score:.0f}/100.",
        "lead_thin": ("Liquidity is thin — the deepest pool holds only {usd}."),
        "lead_decline": "Price is down {pct:.1f}% over the last 30 days.",
        "lead_notfound": "The mint account isn't found on Solana mainnet.",
        # Verdict sentences
        "v_trades": "{name} ({symbol}) trades at {price} with a market cap of {mcap}.",
        "v_native": ("Native token: there is no SPL mint to audit — the "
                     "onchain figures below are for Wrapped SOL (wSOL), the "
                     "SPL representation of SOL."),
        "v_revoked": "Both mint and freeze authority are revoked on-chain.",
        "v_top10": "Top 10 holders control {pct:.1f}% of supply.",
        "v_chg30": "30-day change: {pct}.",
        "v_market_only": ("Onchain checks don't apply — {name} is not a "
                          "Solana token, so there is no SPL mint to audit."),
        # Header / coverage lines
        "coverage_line": ("Coverage: market data only — {name} has no Solana "
                          "contract, so onchain checks don't apply.  ·  "
                          "Generated: {ts}"),
        "mint_label": "Mint:",
        "mint_note": "Wrapped SOL (wSOL) — SOL has no SPL mint of its own",
        "generated": "Generated: {ts}",
        "no_coin_page": ("CoinGecko: no coin page for this token — onchain "
                         "data only"),
        "coin_page": "CoinGecko page",
        "token_page": "token page",
        "no_checks": "No onchain checks apply to this token — market data only.",
        "coin_data_missing_note": ("Market figures above come from "
                                   "GeckoTerminal onchain data — this token "
                                   "has no CoinGecko coin page."),
        "pools_total": ("Top {n} pools hold {usd} in reserves "
                        "([pools]({url}))."),
        "pools_total_html": ("Top {n} pools hold <strong>{usd}</strong> "
                             "in reserves."),
        "sell_impact_html": ("Rough constant-product estimate: selling "
                             "$10,000 on the deepest pool moves its price by "
                             "about <strong>{pct:.2f}%</strong>."),
        "sell_impact": ("A rough constant-product estimate: selling $10,000 "
                        "on the deepest pool moves its price by about "
                        "{pct:.2f}%."),
        "no_pools_market": ("No DEX pools — {name} is not a Solana token; "
                            "onchain liquidity checks don't apply."),
        "no_pools": ("No DEX pools found for this token on CoinGecko's "
                     "Solana index."),
        "holders_total": "Total holders: **{n}**",
        "holders_total_html": "Total holders: <strong>{n}</strong>",
        "holders_top10": "Top 10 holders: **{pct:.1f}%** of supply.",
        "holders_top10_html": "Top 10 holders: <strong>{pct:.1f}%</strong> of supply.",
        "holders_market_only": ("Holder data is onchain-only and doesn't "
                                "apply to {name}."),
        "pool_note": " (liquidity pool)",
        "concentration_note": ("Concentration alone doesn't say whether the "
                               "big wallets are locked, vesting or team "
                               "wallets — check the addresses on Solscan "
                               "before concluding."),
        "sec_mint": "Mint authority (Solana RPC): **{value}**",
        "sec_mint_html": "Mint authority (Solana RPC): <strong>{value}</strong>",
        "sec_freeze": "Freeze authority (Solana RPC): **{value}**",
        "sec_freeze_html": "Freeze authority (Solana RPC): <strong>{value}</strong>",
        "sec_revoked": "revoked",
        "sec_rpc_failed": "Solana RPC check failed: {note}",
        "sec_rpc_notfound": "Solana RPC: mint account not found.",
        "sec_info": ("CoinGecko onchain info: mint_authority={a}, "
                     "freeze_authority={b}"),
        "sec_lp": "LP locked (RugCheck): {pct} ([full report]({url}))",
        "sec_lp_html": "LP locked (RugCheck): {pct} (<a href='{url}'>full report</a>)",
        "sec_rug_note": "RugCheck: {note}",
        "sec_rug_none": "RugCheck: no report yet for this token.",
        "sec_hp": "Honeypot flag: **{label}**",
        "sec_hp_html": "Honeypot flag: <strong>{label}</strong>",
        "hp_flagged": "flagged as honeypot",
        "hp_no": "no",
        "hp_unknown": "unknown (not flagged)",
        "sec_gt": "GeckoTerminal score: **{score:.0f}/100**",
        "sec_gt_html": "GeckoTerminal score: <strong>{score:.0f}/100</strong>",
        "sec_gt_verified": " (verified)",
        "sec_dev": "Developer holding: **{pct:.1f}%**",
        "sec_dev_html": "Developer holding: <strong>{pct:.1f}%</strong>",
        "sec_market_only": ("Onchain security checks (mint authority, freeze "
                            "authority, honeypot, RugCheck) don't apply — "
                            "{name} has no Solana contract."),
        "peers_category": "Category: {cat} ([category page]({url})).",
        "peers_category_html": "Category: <a href='{url}'>{cat}</a>",
        "peers_stacks": "How it stacks up: {bits}.",
        "peers_stacks_mcap": ("{mcap} market cap is {x:.1f}× the median peer "
                              "({med})"),
        "peers_stacks_chg": "24h change {a} vs peer median {b}",
        "peers_none": "No peer data available for this token's categories.",
        "src_market": ("Market data: CoinGecko `/coins/{coin}`, "
                       "`/coins/{coin}/market_chart` (30d), `/coins/markets`."),
        "src_market_html": ("Market data: CoinGecko <code>/coins/{coin}</code>, "
                            "<code>/coins/{coin}/market_chart</code> (30d), "
                            "<code>/coins/markets</code>."),
        "src_market_none": ("Market data: no CoinGecko coin page — price, FDV "
                            "and volume come from GeckoTerminal onchain data."),
        "src_onchain": ("Onchain data: CoinGecko "
                        "`/onchain/networks/solana/tokens/{mint}`, `/info`, "
                        "`/top_holders`, `/pools`."),
        "src_onchain_html": ("Onchain data: CoinGecko "
                             "<code>/onchain/networks/solana/tokens/{mint}</code>, "
                             "<code>/info</code>, <code>/top_holders</code>, "
                             "<code>/pools</code>."),
        "src_mint": ("Mint authority: read directly from Solana mainnet RPC "
                     "(`getAccountInfo`, SPL Token Mint layout)."),
        "src_mint_html": ("Mint authority: read directly from Solana mainnet "
                          "RPC (<code>getAccountInfo</code>, SPL Token Mint "
                          "layout)."),
        "src_generated": "Generated {ts}. {attr}.",
        "attribution": "Data by CoinGecko API",
        "disclaimer": ("This memo is research, not investment advice. Figures "
                       "change by the minute; open the linked CoinGecko "
                       "pages to verify."),
        "rug_na": ("not applicable — LP lock does not apply to the native "
                   "mint"),
        "rug_failed": "check failed ({exc})",
        # ---- Plain words (no jargon, everyday analogies) ----
        "plain_both_revoked": ("The two big safety switches are both off: "
                               "nobody can print new coins, and nobody can "
                               "freeze your coins."),
        "plain_mint_live": ("The money printer is still on — the issuer can "
                            "print new coins whenever they want, which would "
                            "water down the coins you hold."),
        "plain_freeze_live": ("There is a freeze switch — the issuer can lock "
                              "holder accounts so their coins can't move."),
        "plain_rpc_fail": ("The onchain check couldn't run this time, so some "
                           "checks above are missing."),
        "plain_honeypot": ("This looks like a trap: you can buy the coin, "
                           "but you can't sell it."),
        "plain_top10_half": ("The 10 biggest wallets hold {pct:.1f}% of all "
                             "coins — if a few of them sell at once, the price "
                             "can crash."),
        "plain_top10_high": ("The 10 biggest wallets hold {pct:.1f}% of the "
                             "coins — that's a lot in a few hands, and if "
                             "they sell, the price drops fast."),
        "plain_lp_low": ("Only {pct:.1f}% of the trading pool's money is "
                         "locked — the rest could in theory be pulled out, "
                         "which would make the coin hard to sell."),
        "plain_thin": ("The biggest trading pool only holds {usd} — even a "
                       "small sale moves the price a lot."),
        "plain_decline": ("The price has fallen {pct:.1f}% over the last 30 "
                          "days — sellers have been in charge lately."),
        "plain_clean": ("None of these checks found the usual scam setups. "
                        "That doesn't mean the price can't fall — it just "
                        "means the common traps aren't here."),
        "plain_market_only": ("This coin doesn't run on Solana, so the onchain "
                              "safety checks don't apply. What follows is only "
                              "about its price, how it has been moving, and "
                              "how it compares with similar coins."),
        # Plain one-liners for verdict tiles
        "p_mint_pass": "The money printer is off — no new coins can be printed.",
        "p_mint_fail": "The money printer is on — the issuer can print more coins at will.",
        "p_mint_warn": "This token's account couldn't be found on Solana.",
        "p_mint_na": "The check couldn't run — the network didn't answer.",
        "p_freeze_pass": "Nobody can freeze your coins.",
        "p_freeze_fail": "The issuer can freeze holder accounts.",
        "p_lp_pass": "Most of the pool's money is locked in — it can't be quietly pulled out.",
        "p_lp_warn": "Only some of the pool money is locked — part of it could be pulled out.",
        "p_lp_fail": "Almost none of the pool money is locked — it could be pulled out at any time.",
        "p_lp_na": "No report yet — we don't know how much pool money is locked.",
        "p_top10_pass": "Ownership is spread out — no small group controls the price.",
        "p_top10_warn": "A few big wallets hold a big chunk — if they sell, the price drops fast.",
        "p_top10_fail": "A few big wallets hold most of the coins — they can move the price a lot.",
        "p_top10_na": "No holder data available.",
        "p_hp_pass": "No trap found — you can sell what you buy.",
        "p_hp_fail": "Trap: you can buy this coin, but you can't sell it.",
        "p_liq_pass": "There's plenty of money in the trading pools — buying and selling is easy.",
        "p_liq_warn": "The trading pools are shallow — even a modest sale moves the price.",
        "p_liq_fail": "No pools found — this token may be hard to sell at all.",
        "p_gt_pass": "An independent score rates this token as normal.",
        "p_gt_warn": "An independent score rates this token poorly.",
        "p_gt_na": "No score available.",
        "p_turnover": "Almost nobody is trading this token — it may be hard to sell quickly.",
        "p_decline": "The price has dropped a lot in the last month.",
        "p_dev": "The people who made this token still hold a big chunk of it.",
        "p_top1": "One single wallet holds a big chunk of the supply.",
        "p_rpc_fail": "The check couldn't run — the network didn't answer.",
        "p_mint_notfound": "This token's account couldn't be found on Solana.",
        "p_copycat": "This token copies the name of a better-known one.",
        "p_rug_danger": "An independent checker flagged this as a serious risk.",
        # Web form
        "ui_title": "Token Due-Diligence Agent",
        "ui_subtitle": ("Enter a Solana token ticker or mint address. Every "
                        "figure in the memo links back to the CoinGecko page "
                        "it came from."),
        "ui_placeholder": "BONK, JUP, or a mint address…",
        "ui_button": "Generate memo",
        "ui_generating": "Generating…",
        "ui_try": "Try:",
        "ui_share": "Share this memo:",
        "ui_copy": "Copy link",
        "ui_copied": "Copied!",
        "ui_copy_failed": "Copy failed",
        "ui_footer": ("Data by CoinGecko API · Mint authority read directly "
                      "from Solana mainnet RPC · Research, not investment "
                      "advice."),
        "ui_lang": "Language",
        "err_empty": ("Enter a ticker (e.g. BONK) or a Solana mint address."),
        "err_build": "Could not build a memo for '{query}': {exc}",
    },
    "zh": {
        # Risk / status labels
        "risk_high": "高",
        "risk_medium": "中",
        "risk_low": "低",
        "st_pass": "通过",
        "st_warn": "警告",
        "st_fail": "不通过",
        # Header
        "risk_rating": "风险评级",
        "memo_title": "尽调简报：{name}（{symbol}）",
        "trust": "信任条",
        "trust_mint_revoked": "增发 ✓ 已撤销",
        "trust_mint_live": "增发 ✗ 仍有效",
        "trust_freeze_revoked": "冻结 ✓ 已撤销",
        "trust_freeze_live": "冻结 ✗ 仍有效",
        "trust_lp": "流动性锁定 {pct:.0f}%",
        "trust_top10": "前十 {pct:.1f}%",
        # Section headings
        "h_verdict": "结论",
        "h_plain": "大白话解读",
        "h_price": "1. 价格与市值",
        "h_liquidity": "2. 流动性",
        "h_holders": "3. 持有人",
        "h_security": "4. 安全检查",
        "h_peers": "5. 同类对比",
        "h_sources": "数据来源与方法",
        "h_spark": "30 天价格走势",
        # Table headers
        "th_check": "检查项",
        "th_status": "结果",
        "th_note": "说明",
        "th_metric": "指标",
        "th_value": "数值",
        "th_pool": "池子",
        "th_reserve": "储备金（美元）",
        "th_vol24": "24 小时成交额",
        "th_rank": "排名",
        "th_holder": "持有人",
        "th_share": "占比",
        "th_value_usd": "价值（美元）",
        "th_token": "代币",
        "th_price": "价格",
        "th_mcap": "市值",
        "th_chg24": "24 小时涨跌",
        # Price metrics
        "m_price": "现价（美元）",
        "m_mcap": "市值",
        "m_fdv": "完全稀释估值",
        "m_vol24": "24 小时成交额",
        "m_chg24": "24 小时涨跌",
        "m_chg7": "7 天涨跌",
        "m_chg30": "30 天涨跌",
        "m_range": "30 天价格区间",
        "m_circ": "流通量",
        "m_total": "总量",
        "m_max": "最大供应量",
        # Check names
        "c_mint": "增发权限",
        "c_freeze": "冻结权限",
        "c_lp": "流动性锁定",
        "c_top10": "前十持有人",
        "c_honeypot": "蜜罐",
        "c_liquidity": "流动性",
        "c_gt": "GT 评分",
        # Check notes
        "note_mint_revoked": "链上已撤销",
        "note_mint_live": "仍有效（{addr}）——可随时增发",
        "note_freeze_revoked": "链上已撤销",
        "note_freeze_live": "仍有效（{addr}）——可冻结持有人账户",
        "note_mint_unavailable": "链上检查未能完成",
        "note_mint_notfound": "在 Solana 上找不到该代币账户",
        "note_lp_none": "暂无 RugCheck 报告",
        "note_lp_pass": "流动性已锁定 {pct:.0f}%（RugCheck）",
        "note_lp_low": "仅 {pct:.1f}% 的流动性被锁定（RugCheck）",
        "note_top10": "占流通量 {pct:.1f}%",
        "note_top10_holders": "（共 {n:,} 个持有人）",
        "note_top10_pool": "——最大持有人是流动性池本身",
        "note_no_holders": "无持有人数据",
        "note_hp_flagged": "CoinGecko 链上数据已标记",
        "note_hp_ok": "未被标记",
        "note_liq_none": "未找到 DEX 池子",
        "note_liq_thin": "最深池子仅 {usd}",
        "note_liq_ok": "最深池子 {usd}",
        "note_gt_none": "无评分",
        "note_gt": "GT 评分 {score:.0f}/100",
        # Flag titles
        "f_honeypot": "蜜罐标记",
        "f_mint": "增发权限仍有效",
        "f_freeze": "冻结权限仍有效",
        "f_top10_half": "前十持有人掌控过半流通量",
        "f_top10_high": "持有人集中度偏高",
        "f_top1": "单一最大持有人占比过大",
        "f_dev": "开发者钱包持有比例过高",
        "f_gt": "GeckoTerminal 评分偏低",
        "f_thin": "最深池子流动性不足",
        "f_turnover": "24 小时换手率极低",
        "f_decline": "30 天跌幅过大",
        "f_rpc": "Solana RPC 检查不可用",
        "f_mint_notfound": "在 Solana 上找不到 Mint 账户",
        "f_lp_low": "流动性锁定比例过低",
        "f_copycat": "仿冒代币",
        # Flag details
        "fd_honeypot": "CoinGecko 链上数据将该代币标记为蜜罐（is_honeypot = true）。",
        "fd_mint": "链上增发权限仍在（{addr}），发行方可随时增发。",
        "fd_freeze": "链上冻结权限仍在（{addr}），发行方可冻结持有人账户。",
        "fd_top10": "前十持有人持有流通量的 {pct:.1f}%。",
        "fd_top10_holders": "（共 {n:,} 个持有人。）",
        "fd_top10_pool": " 最大持有人是 {pool} 流动性池本身——那是池子里的钱，不是某个人的钱包。",
        "fd_top1": "最大持有人持有流通量的 {pct:.1f}%。",
        "fd_dev": "开发者持仓：流通量的 {pct:.1f}%。",
        "fd_gt": "GT 评分为 {score:.0f}/100。",
        "fd_thin": "最深池子储备仅 {usd}。",
        "fd_turnover": "24 小时成交额仅为市值的 {pct:.1f}%。",
        "fd_decline": "过去 30 天价格下跌了 {pct:.1f}%。",
        "fd_rpc": "无法从 Solana RPC 读取 Mint 账户：{note}",
        "fd_mint_notfound": "该 Mint 地址在 Solana 主网上没有账户，链上数据需格外谨慎对待。",
        "fd_lp_low": "仅 {pct:.1f}% 的流动性池代币被锁定（RugCheck），大部分流动性可能被抽走。",
        "fd_rug": "{desc}{value}——来自 RugCheck。",
        # Lead sentences
        "lead_honeypot": "CoinGecko 链上数据将该代币标记为蜜罐。",
        "lead_mint": "增发权限仍然有效——可以随时增发新币。",
        "lead_freeze": "冻结权限仍然有效——可以冻结持有人账户。",
        "lead_top10_half": "前十持有人掌控流通量的 {pct:.1f}%——这是当前最大的风险。",
        "lead_top10": "前十持有人掌控流通量的 {pct:.1f}%。",
        "lead_top1": "一个钱包持有流通量的 {pct:.1f}%。",
        "lead_dev": "开发者钱包持有流通量的 {pct:.1f}%。",
        "lead_gt": "GeckoTerminal 评分为 {score:.0f}/100。",
        "lead_thin": "流动性很薄——最深池子仅有 {usd}。",
        "lead_decline": "过去 30 天价格下跌了 {pct:.1f}%。",
        "lead_notfound": "在 Solana 主网上找不到该 Mint 账户。",
        # Verdict sentences
        "v_trades": "{name}（{symbol}）现价 {price}，市值 {mcap}。",
        "v_native": "原生代币：它没有 SPL Mint 可审计——以下链上数据来自 Wrapped SOL（wSOL），即 SOL 的 SPL 形态。",
        "v_revoked": "增发权限与冻结权限均已在链上撤销。",
        "v_top10": "前十持有人掌控流通量的 {pct:.1f}%。",
        "v_chg30": "30 天涨跌：{pct}。",
        "v_market_only": "链上检查不适用——{name} 不是 Solana 代币，没有 SPL Mint 可审计。",
        # Header / coverage lines
        "coverage_line": "覆盖范围：仅市场数据——{name} 没有 Solana 合约，链上检查不适用。· 生成时间：{ts}",
        "mint_label": "合约地址（Mint）：",
        "mint_note": "Wrapped SOL（wSOL）——SOL 本身没有 SPL Mint",
        "generated": "生成时间：{ts}",
        "no_coin_page": "CoinGecko：该代币没有页面——仅链上数据",
        "coin_page": "CoinGecko 页面",
        "token_page": "代币页",
        "no_checks": "该代币不适用链上检查——仅市场数据。",
        "coin_data_missing_note": "以上行情数据来自 GeckoTerminal 链上数据——该代币没有 CoinGecko 页面。",
        "pools_total": "前 {n} 大池子共持有 {usd} 储备金（[池子列表]({url})）。",
        "pools_total_html": "前 {n} 大池子共持有 <strong>{usd}</strong> 储备金。",
        "sell_impact_html": "粗略估算：在最深池子卖出 $10,000，大约会让价格波动 <strong>{pct:.2f}%</strong>。",
        "sell_impact": "粗略估算：在最深池子卖出 $10,000，大约会让价格波动 {pct:.2f}%。",
        "no_pools_market": "没有 DEX 池子——{name} 不是 Solana 代币，链上流动性检查不适用。",
        "no_pools": "在 CoinGecko 的 Solana 索引中未找到该代币的 DEX 池子。",
        "holders_total": "持有人总数：**{n}**",
        "holders_total_html": "持有人总数：<strong>{n}</strong>",
        "holders_top10": "前十持有人：占流通量 **{pct:.1f}%**。",
        "holders_top10_html": "前十持有人：占流通量 <strong>{pct:.1f}%</strong>。",
        "holders_market_only": "持有人数据仅来自链上，不适用于 {name}。",
        "pool_note": "（流动性池）",
        "concentration_note": "光看集中度无法判断大户钱包是锁定、归属期还是团队钱包——下结论前请先去 Solscan 上查这些地址。",
        "sec_mint": "增发权限（Solana RPC）：**{value}**",
        "sec_mint_html": "增发权限（Solana RPC）：<strong>{value}</strong>",
        "sec_freeze": "冻结权限（Solana RPC）：**{value}**",
        "sec_freeze_html": "冻结权限（Solana RPC）：<strong>{value}</strong>",
        "sec_revoked": "已撤销",
        "sec_rpc_failed": "Solana RPC 检查失败：{note}",
        "sec_rpc_notfound": "Solana RPC：未找到 Mint 账户。",
        "sec_info": "CoinGecko 链上信息：mint_authority={a}，freeze_authority={b}",
        "sec_lp": "流动性锁定（RugCheck）：{pct}（[完整报告]({url})）",
        "sec_lp_html": "流动性锁定（RugCheck）：{pct}（<a href='{url}'>完整报告</a>）",
        "sec_rug_note": "RugCheck：{note}",
        "sec_rug_none": "RugCheck：该代币暂无报告。",
        "sec_hp": "蜜罐标记：**{label}**",
        "sec_hp_html": "蜜罐标记：<strong>{label}</strong>",
        "hp_flagged": "标记为蜜罐",
        "hp_no": "否",
        "hp_unknown": "未知（未被标记）",
        "sec_gt": "GeckoTerminal 评分：**{score:.0f}/100**",
        "sec_gt_html": "GeckoTerminal 评分：<strong>{score:.0f}/100</strong>",
        "sec_gt_verified": "（已验证）",
        "sec_dev": "开发者持仓：**{pct:.1f}%**",
        "sec_dev_html": "开发者持仓：<strong>{pct:.1f}%</strong>",
        "sec_market_only": "链上安全检查（增发权限、冻结权限、蜜罐、RugCheck）不适用——{name} 没有 Solana 合约。",
        "peers_category": "类别：{cat}（[类别页]({url})）。",
        "peers_category_html": "类别：<a href='{url}'>{cat}</a>",
        "peers_stacks": "对比结论：{bits}。",
        "peers_stacks_mcap": "{mcap} 的市值是同类中位数（{med}）的 {x:.1f} 倍",
        "peers_stacks_chg": "24 小时涨跌 {a}，同类中位数是 {b}",
        "peers_none": "该代币的类别暂无同类数据。",
        "src_market": "行情数据：CoinGecko `/coins/{coin}`、`/coins/{coin}/market_chart`（30 天）、`/coins/markets`。",
        "src_market_html": "行情数据：CoinGecko <code>/coins/{coin}</code>、<code>/coins/{coin}/market_chart</code>（30 天）、<code>/coins/markets</code>。",
        "src_market_none": "行情数据：没有 CoinGecko 页面——价格、FDV 与成交量来自 GeckoTerminal 链上数据。",
        "src_onchain": "链上数据：CoinGecko `/onchain/networks/solana/tokens/{mint}`、`/info`、`/top_holders`、`/pools`。",
        "src_onchain_html": "链上数据：CoinGecko <code>/onchain/networks/solana/tokens/{mint}</code>、<code>/info</code>、<code>/top_holders</code>、<code>/pools</code>。",
        "src_mint": "增发权限：直接从 Solana 主网 RPC 读取（`getAccountInfo`，SPL Token Mint 结构）。",
        "src_mint_html": "增发权限：直接从 Solana 主网 RPC 读取（<code>getAccountInfo</code>，SPL Token Mint 结构）。",
        "src_generated": "生成于 {ts}。{attr}。",
        "attribution": "数据由 CoinGecko API 提供",
        "disclaimer": "本简报仅为研究参考，不是投资建议。数字每分钟都在变，请打开链接的 CoinGecko 页面核对。",
        "rug_na": "不适用——流动性锁定不适用于原生 Mint",
        "rug_failed": "检查失败（{exc}）",
        # ---- Plain words ----
        "plain_both_revoked": "两个最关键的安全开关都关了：没人能多印币，也没人能冻结你的币。",
        "plain_mint_live": "印钞机还开着——项目方随时能多印币，你手里的币会被印贬值。",
        "plain_freeze_live": "有个冻结开关——项目方能锁住持有人的账户，让币转不出去。",
        "plain_rpc_fail": "这次没能从链上读到数据，所以上面有些检查没跑成。",
        "plain_honeypot": "这是个陷阱：币能买进来，但卖不出去。",
        "plain_top10_half": "10 个大户攥着 {pct:.1f}% 的币，他们几个人一卖，价格就会跳水。",
        "plain_top10_high": "10 个大户攥着 {pct:.1f}% 的币，筹码很集中，他们卖出时价格会跌得很快。",
        "plain_lp_low": "买卖池子里只有 {pct:.1f}% 的钱是锁死的，剩下的理论上能被抽走，抽走后币就很难卖掉了。",
        "plain_thin": "最大的买卖池子里只有 {usd}，卖一点点就能把价格砸动。",
        "plain_decline": "过去 30 天价格跌了 {pct:.1f}%，最近一直在跌。",
        "plain_clean": "这些检查里没发现常见的骗局套路。这不代表价格不会跌，只是说常见的陷阱不在这里。",
        "plain_market_only": "这不是 Solana 上的币，所以链上那些安全检查用不上。下面说的只是它的价格走势和跟同类币的对比。",
        # Plain one-liners for verdict tiles
        "p_mint_pass": "印钞机已经关了——没人能多印币。",
        "p_mint_fail": "印钞机还开着——项目方能随时多印币。",
        "p_mint_warn": "在 Solana 上找不到这个代币的账户。",
        "p_mint_na": "检查没跑成——网络没有回应。",
        "p_freeze_pass": "没人能冻结你的币。",
        "p_freeze_fail": "项目方能冻结持有人的账户。",
        "p_lp_pass": "池子里大部分钱都锁死了，悄悄抽不走。",
        "p_lp_warn": "池子里只有一部分钱锁死了，剩下的能被抽走。",
        "p_lp_fail": "池子里的钱几乎都没锁，随时可能被抽走。",
        "p_lp_na": "暂无报告——不知道池子里锁了多少钱。",
        "p_top10_pass": "币分得很散——没有小团体能控制价格。",
        "p_top10_warn": "几个大户拿着很大一块，他们一卖价格就跌得快。",
        "p_top10_fail": "几个大户拿着大部分币，他们能把价格砸动很大。",
        "p_top10_na": "没有持有人数据。",
        "p_hp_pass": "没发现陷阱——买了就能卖。",
        "p_hp_fail": "陷阱：这个币能买不能卖。",
        "p_liq_pass": "买卖池子里钱很足，买进卖出都容易。",
        "p_liq_warn": "买卖池子很浅，卖一点点价格就动。",
        "p_liq_fail": "找不到买卖池子——这个币可能很难卖掉。",
        "p_gt_pass": "第三方评分认为这个币正常。",
        "p_gt_warn": "第三方评分认为这个币不太好。",
        "p_gt_na": "没有评分。",
        "p_turnover": "几乎没人交易这个币——想卖的时候可能卖不掉。",
        "p_decline": "过去一个月价格跌了很多。",
        "p_dev": "做这个币的人自己还拿着很大一块。",
        "p_top1": "一个钱包就拿着很大一块。",
        "p_rpc_fail": "检查没跑成——网络没有回应。",
        "p_mint_notfound": "在 Solana 上找不到这个代币的账户。",
        "p_copycat": "这个币在模仿一个更有名的币的名字。",
        "p_rug_danger": "第三方检查把这一项标为严重风险。",
        # Web form
        "ui_title": "代币尽调助手",
        "ui_subtitle": "输入 Solana 代币代码或合约地址。简报里的每个数字都能点开，回到它出处的 CoinGecko 页面。",
        "ui_placeholder": "BONK、JUP，或合约地址…",
        "ui_button": "生成简报",
        "ui_generating": "生成中…",
        "ui_try": "试试：",
        "ui_share": "分享这份简报：",
        "ui_copy": "复制链接",
        "ui_copied": "已复制！",
        "ui_copy_failed": "复制失败",
        "ui_footer": "数据由 CoinGecko API 提供 · 增发权限直接从 Solana 主网 RPC 读取 · 仅为研究参考，不是投资建议。",
        "ui_lang": "语言",
        "err_empty": "请输入代币代码（如 BONK）或 Solana 合约地址。",
        "err_build": "无法为“{query}”生成简报：{exc}",
    },
}


def tr(lang: str, key: str, **kwargs) -> str:
    """Translate ``key`` into ``lang`` ("en" or "zh"), formatting any
    placeholders. Unknown languages and missing keys fall back to English;
    a totally unknown key is returned as-is so a memo never crashes."""
    table = STRINGS.get(lang) or STRINGS["en"]
    text = table.get(key)
    if text is None:
        text = STRINGS["en"].get(key, key)
    if kwargs:
        return text.format(**kwargs)
    return text


def risk_label(lang: str, risk: str) -> str:
    """Internal risk values are always English ("High"/"Medium"/"Low");
    this is the display form."""
    return tr(lang, {"High": "risk_high", "Medium": "risk_medium",
                     "Low": "risk_low"}.get(risk, "risk_low"))


def status_label(lang: str, status: str) -> str:
    """Internal check statuses are always English; this is the display form.
    Unknown statuses (e.g. "—" for unavailable) pass through unchanged."""
    key = {"Pass": "st_pass", "Warn": "st_warn",
           "Fail": "st_fail"}.get(status)
    return tr(lang, key) if key else status


# Stable internal keys for red flags. The memo shows the translated title;
# the key is what the lead sentence, tile dedup and plain-words lookup use.
FLAG_KEYS = {
    "honeypot", "mint_active", "freeze_active", "top10_half", "top10_high",
    "top1", "dev", "gt", "thin", "turnover", "decline", "rpc_unavailable",
    "mint_not_found", "lp_low", "copycat", "rug_danger",
}

# Plain one-liner for an extra verdict tile, looked up by flag key.
FLAG_PLAIN = {
    "turnover": "p_turnover",
    "decline": "p_decline",
    "dev": "p_dev",
    "top1": "p_top1",
    "rpc_unavailable": "p_rpc_fail",
    "mint_not_found": "p_mint_notfound",
    "copycat": "p_copycat",
    "rug_danger": "p_rug_danger",
}

# Flag title string key, by flag key.
FLAG_TITLE_KEY = {
    "honeypot": "f_honeypot",
    "mint_active": "f_mint",
    "freeze_active": "f_freeze",
    "top10_half": "f_top10_half",
    "top10_high": "f_top10_high",
    "top1": "f_top1",
    "dev": "f_dev",
    "gt": "f_gt",
    "thin": "f_thin",
    "turnover": "f_turnover",
    "decline": "f_decline",
    "rpc_unavailable": "f_rpc",
    "mint_not_found": "f_mint_notfound",
    "lp_low": "f_lp_low",
    "copycat": "f_copycat",
}
