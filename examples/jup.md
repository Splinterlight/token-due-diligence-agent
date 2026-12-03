# Due-Diligence Memo: Jupiter (JUP)

Mint: `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`  ·  Generated: 2026-12-03 18:30 UTC
CoinGecko: [Jupiter](https://www.coingecko.com/en/coins/jupiter-exchange-solana)  ·  GeckoTerminal: [token page](https://www.geckoterminal.com/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN)

**Risk rating: High** — Top 10 holders control 64.6% of supply — the single biggest risk here. Jupiter (JUP) trades at $0.220555 with a market cap of $732.10M. Both mint and freeze authority are revoked on-chain. 30-day change: -10.61%.

Key signals: Mint ✓ revoked · Freeze ✓ revoked · LP locked 2% (very low) · Top 10 64.6% (very high)

## Overall assessment

Overall, the checks turned up some serious problems, so the risk is high. The items below are worth reading one by one.

- Mint authority: revoked. The issuer cannot mint new tokens, so existing holders' shares cannot be diluted.
- Freeze authority: revoked. The issuer cannot freeze holder accounts, so assets cannot be locked.
- Liquidity: The deepest pool holds $1.54M. Of the pool's funds, only 1.5% is locked. A lock ratio around 80% is generally considered sound, and the current level still falls well short. If the pool's funds were withdrawn, selling would become more difficult.
- Holder concentration: the 10 largest wallets together hold 64.6% of the supply. As a rule, a top-10 share above 30% calls for attention to concentration risk, and this token is well past that level; large sales could move the price considerably.
- Sell restrictions: no trap preventing sales was found; trading can proceed normally.

Recent trend: over the past 30 days the price has fallen about 10.6%. Over the past 24 hours it has fallen about 6.3%. Over the same period, the median 24-hour move of its peers was -9.07%; this token performed better than its peers.

## Verdict

| Check | Status | Note |
|---|---|---|
| Mint authority | Pass | Revoked on-chain — The money printer is off — no new coins can be printed. |
| Freeze authority | Pass | Revoked on-chain — Nobody can freeze your coins. |
| LP locked | Fail | Only 1.5% of LP locked (RugCheck) — Almost none of the pool money is locked — it could be pulled out at any time. |
| Top 10 holders | Fail | 64.6% of supply (825,256 holders) — A few big wallets hold most of the coins — their trades can move the price substantially. |
| Honeypot | Pass | Not flagged — No trap found — you can sell what you buy. |
| Liquidity | Pass | Deepest pool $1.54M — There's plenty of money in the trading pools — buying and selling is easy. |
| GT score | Pass | GT score 90/100 — An independent score rates this token as normal. |

## 1. Price & market

| Metric | Value |
|---|---|
| Price (USD) | [$0.220555](https://www.coingecko.com/en/coins/jupiter-exchange-solana) |
| Market cap | [$732.10M](https://www.coingecko.com/en/coins/jupiter-exchange-solana) |
| Fully diluted valuation | $1.51B |
| 24h volume | $56.48M |
| 24h change | -6.35% |
| 7d change | -6.61% |
| 30d change | -10.61% |
| 30d range | $0.208414 – $0.270100 |
| Circulating supply | 3,319,369,204 |
| Total supply | 6,861,485,487 |
| Max supply | 10,000,000,000 |

## 2. Liquidity

| Pool | Reserve (USD) | 24h volume |
|---|---|---|
| [JUP / SOL](https://www.geckoterminal.com/solana/pools/C8Gr6AUuq9hEdSYJzoEpNcdjpojPZwqG5MtQbeouNNwg) | $1.54M | $1.81M |
| [JUP / SOL](https://www.geckoterminal.com/solana/pools/C1MgLojNLWBKADvu9BHdtgzz1oZX4dZ5zGdGcgvvW8Wz) | $451.29K | $1.70M |
| [JUP / USDC](https://www.geckoterminal.com/solana/pools/HfgjZDmexhFVD28Vkb1NbQwWeXP3uDcVTLPjSGHmRHhL) | $190.48K | $376.02K |
| [JUP / USDC](https://www.geckoterminal.com/solana/pools/Et6HnPjetV8AzmxNAfzKJ6ax5VM82ZB7phY465Ns5iZW) | $66.83K | $668.57K |
| [JUP / JitoSOL](https://www.geckoterminal.com/solana/pools/2QrWsSWrGvoAqkDC5XSGqjS752RWLaopqAaGrbugSxBL) | $333.08K | $105.05K |

Top 5 pools hold $2.58M in reserves ([pools](https://www.geckoterminal.com/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN)).
A rough constant-product estimate: selling $10,000 on the deepest pool moves its price by about 0.65%.

## 3. Holders

Total holders: **825,256** ([token page](https://www.geckoterminal.com/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN))
Top 10 holders: **64.6%** of supply.

| Rank | Holder | Share | Value (USD) |
|---|---|---|---|
| 1 | `EXJHiM...7yHm6T` | 24.78% | $375.21M |
| 2 | `61aq58...s5xHXV` | 24.52% | $371.39M |
| 3 | `6tZT9A...LVNsFX` | 2.87% | $43.50M |
| 4 | `FVhQ3Q...iKfekf` | 2.53% | $38.27M |
| 5 | `6DByue...xrWA3P` | 2.33% | $35.29M |

Concentration alone doesn't say whether the big wallets are locked, vesting or team wallets — check the addresses on Solscan before concluding.

## 4. Security

- Mint authority (Solana RPC): **revoked**
- Freeze authority (Solana RPC): **revoked**
- CoinGecko onchain info: mint_authority=no, freeze_authority=no
- LP locked (RugCheck): **1.5%** ([full report](https://rugcheck.xyz/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN))
- Honeypot flag: **unknown (not flagged)**
- GeckoTerminal score: **90/100** (verified)
- Developer holding: **0.0%**

## 5. Peer comparison

Category: Decentralized Exchange (DEX) ([category page](https://www.coingecko.com/en/categories/decentralized-exchange)).

| Token | Price | Market cap | 24h change |
|---|---|---|---|
| **Jupiter (JUP)** | $0.220555 | $732.10M | -6.35% |
| [Hyperliquid (HYPE)](https://www.coingecko.com/en/coins/hyperliquid) | $64.2700 | $15.27B | -2.67% |
| [Uniswap (UNI)](https://www.coingecko.com/en/coins/uniswap) | $4.4000 | $2.67B | -9.07% |
| [Aster (ASTER)](https://www.coingecko.com/en/coins/aster-2) | $0.394974 | $1.02B | -17.39% |

How it stacks up: $732.10M market cap is 0.3× the median peer ($2.67B); 24h change -6.35% vs peer median -9.07%.

## Sources & method

- Market data: CoinGecko `/coins/jupiter-exchange-solana`, `/coins/jupiter-exchange-solana/market_chart` (30d), `/coins/markets`.
- Onchain data: CoinGecko `/onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`, `/info`, `/top_holders`, `/pools`.
- Mint authority: read directly from Solana mainnet RPC (`getAccountInfo`, SPL Token Mint layout).
- Generated 2026-12-03 18:30 UTC. Data by CoinGecko API.

_This memo is research, not investment advice. Figures change by the minute; open the linked CoinGecko pages to verify._