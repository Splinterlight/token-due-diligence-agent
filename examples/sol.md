# Due-Diligence Memo: Solana (SOL)

Mint: `So11111111111111111111111111111111111111112` (Wrapped SOL (wSOL) — SOL has no SPL mint of its own)  ·  Generated: 2026-12-03 14:08 UTC
CoinGecko: [Solana](https://www.coingecko.com/en/coins/solana)  ·  GeckoTerminal: [token page](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112)

**Risk rating: High** — Top 10 holders control 60.4% of supply — the single biggest risk here. Solana (SOL) trades at $66.1500 with a market cap of $39.22B. Native token: there is no SPL mint to audit — the onchain figures below are for Wrapped SOL (wSOL), the SPL representation of SOL. Both mint and freeze authority are revoked on-chain. 30-day change: -28.98%.

Trust: Mint ✓ revoked · Freeze ✓ revoked · Top 10 60.4%

## In plain words

The two big safety switches are both off: nobody can print new coins, and nobody can freeze your coins. The 10 biggest wallets hold 60.4% of all coins — if a few of them sell at once, the price can crash.

## Verdict

| Check | Status | Note |
|---|---|---|
| Mint authority | Pass | Revoked on-chain — The money printer is off — no new coins can be printed. |
| Freeze authority | Pass | Revoked on-chain — Nobody can freeze your coins. |
| Top 10 holders | Fail | 60.4% of supply (4,352,063 holders) — A few big wallets hold most of the coins — they can move the price a lot. |
| Honeypot | Pass | Not flagged — No trap found — you can sell what you buy. |
| Liquidity | Pass | Deepest pool $2.09B — There's plenty of money in the trading pools — buying and selling is easy. |
| GT score | Pass | GT score 90/100 — An independent score rates this token as normal. |

## 1. Price & market

| Metric | Value |
|---|---|
| Price (USD) | [$66.1500](https://www.coingecko.com/en/coins/solana) |
| Market cap | [$39.22B](https://www.coingecko.com/en/coins/solana) |
| Fully diluted valuation | $42.25B |
| 24h volume | $6.36B |
| 24h change | -8.34% |
| 7d change | -7.04% |
| 30d change | -28.98% |
| 30d range | $63.2047 – $96.7814 |
| Circulating supply | 592,946,204 |
| Total supply | 638,650,196 |
| Max supply | n/a |

## 2. Liquidity

| Pool | Reserve (USD) | 24h volume |
|---|---|---|
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/8cMgHPCdGTUxRgxtbBWss47dVK7Qeqi6F6Y4sPmDkatZ) | $2.09B | $2.24M |
| [SOL / USDC](https://www.geckoterminal.com/solana/pools/Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE) | $16.82M | $143.34M |
| [XRP / SOL](https://www.geckoterminal.com/solana/pools/9wMeqFAU2S3ac9qkzgfiVcw2T6d8NsEhpwQWkpwmqh9b) | $737.04M | $1.05M |
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/uuWsyu7hG5dxzjtMNeh9U3SCsh2uDLEnprh59DQxwmm) | $2.09B | $253.79K |
| [BUFFETT / SOL](https://www.geckoterminal.com/solana/pools/J6rGND9Jqm8EnaLfrTAQwTqHVfPK8vjM7bPq3EE2gqAF) | $159.64M | $2.29M |

Top 5 pools hold $5.10B in reserves ([pools](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112)).
A rough constant-product estimate: selling $10,000 on the deepest pool moves its price by about 0.00%.

## 3. Holders

Total holders: **4,352,063** ([token page](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112))
Top 10 holders: **60.4%** of supply.

| Rank | Holder | Share | Value (USD) |
|---|---|---|---|
| 1 | `5Q544f...pge4j1` | 30.19% | $278.08M |
| 2 | `AVzP2G...NWQK49` | 8.56% | $78.85M |
| 3 | `7s1da8...h4or2Z` | 4.08% | $37.58M |
| 4 | `GpMZbS...TvxFbL` | 3.61% | $33.23M |
| 5 | `GugU1t...rnMD2m` | 3.31% | $30.51M |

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
| **Solana (SOL)** | $66.1500 | $39.22B | -8.34% |
| [Bitcoin (BTC)](https://www.coingecko.com/en/coins/bitcoin) | $53,028.00 | $1,066.92B | -10.90% |
| [Ethereum (ETH)](https://www.coingecko.com/en/coins/ethereum) | $1,563.65 | $191.19B | -6.31% |
| [BNB (BNB)](https://www.coingecko.com/en/coins/binancecoin) | $515.30 | $67.77B | -8.19% |

How it stacks up: $39.22B market cap is 0.2× the median peer ($191.19B); 24h change -8.34% vs peer median -8.19%.

## Sources & method

- Market data: CoinGecko `/coins/solana`, `/coins/solana/market_chart` (30d), `/coins/markets`.
- Onchain data: CoinGecko `/onchain/networks/solana/tokens/So11111111111111111111111111111111111111112`, `/info`, `/top_holders`, `/pools`.
- Mint authority: read directly from Solana mainnet RPC (`getAccountInfo`, SPL Token Mint layout).
- Generated 2026-12-03 14:08 UTC. Data by CoinGecko API.

_This memo is research, not investment advice. Figures change by the minute; open the linked CoinGecko pages to verify._