# Due-Diligence Memo: Solana (SOL)

Mint: `So11111111111111111111111111111111111111112` (Wrapped SOL (wSOL) — SOL has no SPL mint of its own)  ·  Generated: 2026-12-03 13:54 UTC
CoinGecko: [Solana](https://www.coingecko.com/en/coins/solana)  ·  GeckoTerminal: [token page](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112)

**Risk rating: High** — Top 10 holders control 60.4% of supply — the single biggest risk here. Solana (SOL) trades at $65.3000 with a market cap of $38.72B. Native token: there is no SPL mint to audit — the onchain figures below are for Wrapped SOL (wSOL), the SPL representation of SOL. Both mint and freeze authority are revoked on-chain. 30-day change: -29.77%.

Trust: Mint ✓ revoked · Freeze ✓ revoked · Top 10 60.4%

## Verdict

| Check | Status | Note |
|---|---|---|
| Mint authority | Pass | Revoked on-chain |
| Freeze authority | Pass | Revoked on-chain |
| Top 10 holders | Fail | 60.4% of supply (4,352,051 holders) |
| Honeypot | Pass | Not flagged |
| Liquidity | Pass | Deepest pool $2.05B |
| GT score | Pass | GT score 90/100 |

## 1. Price & market

| Metric | Value |
|---|---|
| Price (USD) | [$65.3000](https://www.coingecko.com/en/coins/solana) |
| Market cap | [$38.72B](https://www.coingecko.com/en/coins/solana) |
| Fully diluted valuation | $41.70B |
| 24h volume | $5.85B |
| 24h change | -9.79% |
| 7d change | -7.90% |
| 30d change | -29.77% |
| 30d range | $63.2047 – $96.7814 |
| Circulating supply | 592,946,190 |
| Total supply | 638,650,195 |
| Max supply | n/a |

## 2. Liquidity

| Pool | Reserve (USD) | 24h volume |
|---|---|---|
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/8cMgHPCdGTUxRgxtbBWss47dVK7Qeqi6F6Y4sPmDkatZ) | $2.05B | $2.18M |
| [SOL / USDC](https://www.geckoterminal.com/solana/pools/Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE) | $16.67M | $140.49M |
| [XRP / SOL](https://www.geckoterminal.com/solana/pools/9wMeqFAU2S3ac9qkzgfiVcw2T6d8NsEhpwQWkpwmqh9b) | $711.41M | $997.64K |
| [ABR / SOL](https://www.geckoterminal.com/solana/pools/5ogNiNC1Qv7cDojsGgJnPUBGDfyW1g8n177FGjpi1UQb) | $2.89B | $189.13K |
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/uuWsyu7hG5dxzjtMNeh9U3SCsh2uDLEnprh59DQxwmm) | $2.05B | $253.81K |

Top 5 pools hold $7.72B in reserves ([pools](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112)).
A rough constant-product estimate: selling $10,000 on the deepest pool moves its price by about 0.00%.

## 3. Holders

Total holders: **4,352,051** ([token page](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112))
Top 10 holders: **60.4%** of supply.

| Rank | Holder | Share | Value (USD) |
|---|---|---|---|
| 1 | `5Q544f...pge4j1` | 30.20% | $265.28M |
| 2 | `AVzP2G...NWQK49` | 8.53% | $74.94M |
| 3 | `7s1da8...h4or2Z` | 4.08% | $35.81M |
| 4 | `GpMZbS...TvxFbL` | 3.61% | $31.68M |
| 5 | `GugU1t...rnMD2m` | 3.31% | $29.09M |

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
| **Solana (SOL)** | $65.3000 | $38.72B | -9.79% |
| [Bitcoin (BTC)](https://www.coingecko.com/en/coins/bitcoin) | $52,554.00 | $1,058.36B | -11.97% |
| [Ethereum (ETH)](https://www.coingecko.com/en/coins/ethereum) | $1,548.25 | $189.55B | -7.58% |
| [BNB (BNB)](https://www.coingecko.com/en/coins/binancecoin) | $512.30 | $67.42B | -9.04% |

How it stacks up: $38.72B market cap is 0.2× the median peer ($189.55B); 24h change -9.79% vs peer median -9.04%.

## Sources & method

- Market data: CoinGecko `/coins/solana`, `/coins/solana/market_chart` (30d), `/coins/markets`.
- Onchain data: CoinGecko `/onchain/networks/solana/tokens/So11111111111111111111111111111111111111112`, `/info`, `/top_holders`, `/pools`.
- Mint authority: read directly from Solana mainnet RPC (`getAccountInfo`, SPL Token Mint layout).
- Generated 2026-12-03 13:54 UTC. Data by CoinGecko API.

_This memo is research, not investment advice. Figures change by the minute; open the linked CoinGecko pages to verify._