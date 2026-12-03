# Token Due-Diligence Agent

A due-diligence memo agent for Solana tokens, built for the
**Long Tail hackathon** (CoinGecko API × Superteam, 1–15 Dec 2026, AI Agents
track).

Give it a ticker (`BONK`) or a Solana mint address and it produces a
one-to-two-page memo: price & market, DEX liquidity depth, holder
concentration, on-chain security flags, and a peer comparison. **Every
figure links back to the CoinGecko / GeckoTerminal page it came from** —
nothing is invented. Mint and freeze authority are read directly from
Solana mainnet RPC, not from an indexer.

![Home page](screenshots/01-home.svg)

## Quickstart

```bash
pip install -r requirements.txt
cp .env.example .env   # then put your key in .env
python app.py          # open http://127.0.0.1:5000
```

Or from the command line:

```bash
python cli.py BONK
python cli.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --out memo.md
```

## API key

The app reads the CoinGecko Pro API key from `COINGECKO_API_KEY`, falling
back to `~/.coingecko/api-key`. `.env` is git-ignored; the repo only ships
`.env.example` with a placeholder. Never commit a real key — a leaked key
disqualifies the entry.

Built against the complimentary **Analyst** plan issued for the hackathon
(500k calls, 500 RPM, free until 31 Dec 2026). Any Pro key works.

## What a memo contains

![BONK memo](screenshots/02-memo-bonk.svg)

1. **Price & market** — price, market cap, FDV, 24h volume, 24h/7d/30d
   change, 30d range with sparkline, circulating / total / max supply.
2. **Liquidity** — top 5 DEX pools with reserves and 24h volume, plus a
   rough constant-product estimate of what a $10,000 market sell does to
   the deepest pool.
3. **Holders** — total holder count, top-10 share, top-5 holders.
4. **Security** — mint authority and freeze authority read from the SPL
   Token mint account on Solana RPC, cross-checked against CoinGecko's
   onchain info; honeypot flag, GeckoTerminal score, developer holding.
5. **Peer comparison** — three peers from the token's most specific
   CoinGecko category, with price, market cap and 24h change.
6. **Red flags & risk rating** — Low / Medium / High, each flag citing the
   figure behind it.

![JUP memo](screenshots/03-memo-jup.svg)

Sample memos: [`examples/bonk.md`](examples/bonk.md),
[`examples/jup.md`](examples/jup.md),
[`examples/ray.md`](examples/ray.md).

## How CoinGecko API is used

Base URL `https://pro-api.coingecko.com/api/v3`, header
`x-cg-pro-api-key`. Endpoints actually called:

| Endpoint | Used for |
|---|---|
| `GET /search?query=` | Resolve a ticker/name to a CoinGecko coin id |
| `GET /coins/{id}` | Price, market cap, FDV, volume, 24h/7d/30d change, supply, categories, Solana mint address |
| `GET /coins/{id}/market_chart?vs_currency=usd&days=30` | 30-day range + sparkline |
| `GET /coins/categories` | Map category names to ids for peer lookup |
| `GET /coins/markets?category=&order=market_cap_desc` | Peer comparison |
| `GET /onchain/networks/solana/tokens/{address}` | Onchain price, FDV, reserves, `coingecko_coin_id` |
| `GET /onchain/networks/solana/tokens/{address}/info` | Holder count & distribution, GT score, honeypot flag, mint/freeze authority (indexer view) |
| `GET /onchain/networks/solana/tokens/{address}/top_holders` | Top-10 holders and shares |
| `GET /onchain/networks/solana/tokens/{address}/pools` | Top DEX pools by token, with reserves and 24h volume |
| `GET /onchain/search/pools` | Fallback pool lookup |
| `GET /simple/price` | (available; used in early probes) |

Notes from live testing (3 Dec 2026):

- The mint address used for onchain calls is taken from the coin's
  `platforms.solana` field — that is the address as indexed by
  CoinGecko/GeckoTerminal, which is what the onchain endpoints accept.
- `/onchain/networks/solana/pools/megafilter` returns 404 on the live Pro
  API, so liquidity depth uses `/tokens/{address}/pools` instead.
- `/coins/markets` needs a real category id (e.g. `solana-meme-coins`,
  not `solana-meme`); an unknown id returns 404.
- The onchain `info` endpoint's `is_honeypot` field can be the string
  `"unknown"` rather than a boolean — it is only treated as a flag when
  it is boolean `true`.

## How Solana is used

Beyond CoinGecko's onchain data, the agent reads the token's SPL Token
mint account directly from Solana mainnet RPC
(`https://api.mainnet-beta.solana.com`, `getAccountInfo`, base64) and
parses the 82-byte Mint layout:

- bytes 0–3: mint-authority option; bytes 4–35: mint authority
- bytes 36–43: supply; byte 44: decimals
- bytes 46–49: freeze-authority option; bytes 50–81: freeze authority

A live mint or freeze authority is a High-severity flag: the issuer can
inflate supply or freeze holder accounts. The result is cross-checked
against CoinGecko's `info` endpoint. The RPC has two public fallbacks
(PublicNode, OnFinality) if the primary endpoint does not answer.

## Project layout

```
app.py                 # Flask web UI (form in, memo out)
cli.py                 # CLI: python cli.py BONK [--out memo.md]
token_dd/
  coingecko.py         # Pro API client
  resolve.py           # ticker/address -> coin id + mint
  solana_rpc.py        # Mint-account parsing via Solana RPC
  report.py            # memo assembly, flags, Markdown/HTML rendering
templates/index.html   # web UI
examples/              # sample memos (BONK, JUP, RAY)
screenshots/            # web UI screenshots
```

No database, no background jobs, no Telegram/Discord. Python 3.11+,
`requests` + `flask` only.

## Attribution

Data by CoinGecko API. This memo is research, not investment advice.
