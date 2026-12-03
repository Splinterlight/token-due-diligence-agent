# Due-Diligence Memo: Solana (SOL)

Mint: `So11111111111111111111111111111111111111112` (Wrapped SOL (wSOL) — SOL has no SPL mint of its own)  ·  Generated: 2026-12-03 18:27 UTC
CoinGecko: [Solana](https://www.coingecko.com/en/coins/solana)  ·  GeckoTerminal: [token page](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112)

**Risk rating: High** — Top 10 holders control 60.3% of supply — the single biggest risk here. Solana (SOL) trades at $66.6600 with a market cap of $39.53B. Native token: there is no SPL mint to audit — the onchain figures below are for Wrapped SOL (wSOL), the SPL representation of SOL. Both mint and freeze authority are revoked on-chain. 30-day change: -28.54%.

Key signals: Mint ✓ revoked · Freeze ✓ revoked · Top 10 60.3% (very high)

## Overall assessment

Overall, the checks turned up some serious problems, so the risk is high. The items below are worth reading one by one.

- Mint authority: revoked. The issuer cannot mint new tokens, so existing holders' shares cannot be diluted.
- Freeze authority: revoked. The issuer cannot freeze holder accounts, so assets cannot be locked.
- Liquidity: The deepest pool holds $2.14B. This is Solana's native token, so the locked-share check does not apply to it.
- Holder concentration: the 10 largest wallets together hold 60.3% of the supply. As a rule, a top-10 share above 30% calls for attention to concentration risk, and this token is well past that level; large sales could move the price considerably. (That figure is for Wrapped SOL, not for all SOL in circulation.)
- Sell restrictions: no trap preventing sales was found; trading can proceed normally.

Recent trend: over the past 30 days the price has fallen about 28.5%. Over the past 24 hours it has fallen about 7.4%. Over the same period, the median 24-hour move of its peers was -9.72%; this token performed better than its peers.

## Verdict

| Check | Status | Note |
|---|---|---|
| Mint authority | Pass | Revoked on-chain — The money printer is off — no new coins can be printed. |
| Freeze authority | Pass | Revoked on-chain — Nobody can freeze your coins. |
| Top 10 holders | Fail | 60.3% of supply (4,352,910 holders) — A few big wallets hold most of the coins — their trades can move the price substantially. |
| Honeypot | Pass | Not flagged — No trap found — you can sell what you buy. |
| Liquidity | Pass | Deepest pool $2.14B — There's plenty of money in the trading pools — buying and selling is easy. |
| GT score | Pass | GT score 90/100 — An independent score rates this token as normal. |

## 1. Price & market

| Metric | Value |
|---|---|
| Price (USD) | [$66.6600](https://www.coingecko.com/en/coins/solana) |
| Market cap | [$39.53B](https://www.coingecko.com/en/coins/solana) |
| Fully diluted valuation | $42.58B |
| 24h volume | $7.67B |
| 24h change | -7.43% |
| 7d change | -6.12% |
| 30d change | -28.54% |
| 30d range | $63.2047 – $96.7814 |
| Circulating supply | 592,946,078 |
| Total supply | 638,650,103 |
| Max supply | n/a |

## 2. Liquidity

| Pool | Reserve (USD) | 24h volume |
|---|---|---|
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/EmcrVz9WW3pWc6Zty1QMQ76RCjHnSdNpj54Muv6NMvNp) | $2.14B | $2.47M |
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/BuUSrDuiEm6a2ARqvyuFeJLXBa33Hokj4mAHFBWYuHay) | $2.15B | $1.80M |
| [XMR / SOL](https://www.geckoterminal.com/solana/pools/2rf6SFCnqczznYW4ZZyF4xotCEkytbCDXuiZjM3XCgY5) | $2.19B | $1.75M |
| [SOL / USDC](https://www.geckoterminal.com/solana/pools/Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE) | $16.86M | $172.41M |
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/8cMgHPCdGTUxRgxtbBWss47dVK7Qeqi6F6Y4sPmDkatZ) | $2.14B | $779.55K |

Top 5 pools hold $8.64B in reserves ([pools](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112)).
A rough constant-product estimate: selling $10,000 on the deepest pool moves its price by about 0.00%.

## 3. Holders

Total holders: **4,352,910** ([token page](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112))
Top 10 holders: **60.3%** of supply.

| Rank | Holder | Share | Value (USD) |
|---|---|---|---|
| 1 | `5Q544f...pge4j1` | 30.26% | $284.67M |
| 2 | `AVzP2G...NWQK49` | 8.63% | $81.17M |
| 3 | `7s1da8...h4or2Z` | 3.90% | $36.72M |
| 4 | `GpMZbS...TvxFbL` | 3.62% | $34.04M |
| 5 | `GugU1t...rnMD2m` | 3.33% | $31.29M |

Concentration alone doesn't say whether the big wallets are locked, vesting or team wallets — check the addresses on Solscan before concluding.

## 4. Security

- Mint authority (Solana RPC): **revoked**
- Freeze authority (Solana RPC): **revoked**
- CoinGecko onchain info: mint_authority=no, freeze_authority=no
- RugCheck: not applicable — LP lock does not apply to the native mint
- Honeypot flag: **unknown (not flagged)**
- GeckoTerminal score: **90/100** (verified)

## 5. Peer comparison

Category: Layer 1 (L1) ([category page](https://www.coingecko.com/en/categories/layer-1)).

| Token | Price | Market cap | 24h change |
|---|---|---|---|
| **Solana (SOL)** | $66.6600 | $39.53B | -7.43% |
| [Bitcoin (BTC)](https://www.coingecko.com/en/coins/bitcoin) | $52,007.00 | $1,046.37B | -12.33% |
| [Ethereum (ETH)](https://www.coingecko.com/en/coins/ethereum) | $1,578.91 | $193.06B | -5.11% |
| [BNB (BNB)](https://www.coingecko.com/en/coins/binancecoin) | $508.22 | $66.84B | -9.72% |

How it stacks up: $39.53B market cap is 0.2× the median peer ($193.06B); 24h change -7.43% vs peer median -9.72%.

## Sources & method

- Market data: CoinGecko `/coins/solana`, `/coins/solana/market_chart` (30d), `/coins/markets`.
- Onchain data: CoinGecko `/onchain/networks/solana/tokens/So11111111111111111111111111111111111111112`, `/info`, `/top_holders`, `/pools`.
- Mint authority: read directly from Solana mainnet RPC (`getAccountInfo`, SPL Token Mint layout).
- Generated 2026-12-03 18:27 UTC. Data by CoinGecko API.

_This memo is research, not investment advice. Figures change by the minute; open the linked CoinGecko pages to verify._