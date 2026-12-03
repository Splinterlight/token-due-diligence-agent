# 尽调简报：Solana（SOL）

合约地址（Mint）： `So11111111111111111111111111111111111111112` (Wrapped SOL（wSOL）——SOL 本身没有 SPL Mint)  ·  生成时间：2026-12-03 14:08 UTC
CoinGecko: [Solana](https://www.coingecko.com/en/coins/solana)  ·  GeckoTerminal: [代币页](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112)

**风险评级：高**——前十持有人掌控流通量的 60.4%——这是当前最大的风险。Solana（SOL）现价 $66.1500，市值 $39.22B。原生代币：它没有 SPL Mint 可审计——以下链上数据来自 Wrapped SOL（wSOL），即 SOL 的 SPL 形态。增发权限与冻结权限均已在链上撤销。30 天涨跌：-28.98%。

信任条：增发 ✓ 已撤销 · 冻结 ✓ 已撤销 · 前十 60.4%

## 大白话解读

两个最关键的安全开关都关了：没人能多印币，也没人能冻结你的币。10 个大户攥着 60.4% 的币，他们几个人一卖，价格就会跳水。

## 结论

| 检查项 | 结果 | 说明 |
|---|---|---|
| 增发权限 | 通过 | 链上已撤销 — 印钞机已经关了——没人能多印币。 |
| 冻结权限 | 通过 | 链上已撤销 — 没人能冻结你的币。 |
| 前十持有人 | 不通过 | 占流通量 60.4%（共 4,352,063 个持有人） — 几个大户拿着大部分币，他们能把价格砸动很大。 |
| 蜜罐 | 通过 | 未被标记 — 没发现陷阱——买了就能卖。 |
| 流动性 | 通过 | 最深池子 $2.09B — 买卖池子里钱很足，买进卖出都容易。 |
| GT 评分 | 通过 | GT 评分 90/100 — 第三方评分认为这个币正常。 |

## 1. 价格与市值

| 指标 | 数值 |
|---|---|
| 现价（美元） | [$66.1500](https://www.coingecko.com/en/coins/solana) |
| 市值 | [$39.22B](https://www.coingecko.com/en/coins/solana) |
| 完全稀释估值 | $42.25B |
| 24 小时成交额 | $6.36B |
| 24 小时涨跌 | -8.34% |
| 7 天涨跌 | -7.04% |
| 30 天涨跌 | -28.98% |
| 30 天价格区间 | $63.2047 – $96.7814 |
| 流通量 | 592,946,204 |
| 总量 | 638,650,196 |
| 最大供应量 | n/a |

## 2. 流动性

| 池子 | 储备金（美元） | 24 小时成交额 |
|---|---|---|
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/8cMgHPCdGTUxRgxtbBWss47dVK7Qeqi6F6Y4sPmDkatZ) | $2.09B | $2.24M |
| [SOL / USDC](https://www.geckoterminal.com/solana/pools/Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE) | $16.82M | $143.34M |
| [XRP / SOL](https://www.geckoterminal.com/solana/pools/9wMeqFAU2S3ac9qkzgfiVcw2T6d8NsEhpwQWkpwmqh9b) | $737.04M | $1.05M |
| [MONERO / SOL](https://www.geckoterminal.com/solana/pools/uuWsyu7hG5dxzjtMNeh9U3SCsh2uDLEnprh59DQxwmm) | $2.09B | $253.79K |
| [BUFFETT / SOL](https://www.geckoterminal.com/solana/pools/J6rGND9Jqm8EnaLfrTAQwTqHVfPK8vjM7bPq3EE2gqAF) | $159.64M | $2.29M |

前 5 大池子共持有 $5.10B 储备金（[池子列表](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112)）。
粗略估算：在最深池子卖出 $10,000，大约会让价格波动 0.00%。

## 3. 持有人

持有人总数：**4,352,063** ([代币页](https://www.geckoterminal.com/solana/tokens/So11111111111111111111111111111111111111112))
前十持有人：占流通量 **60.4%**。

| 排名 | 持有人 | 占比 | 价值（美元） |
|---|---|---|---|
| 1 | `5Q544f...pge4j1` | 30.19% | $278.08M |
| 2 | `AVzP2G...NWQK49` | 8.56% | $78.85M |
| 3 | `7s1da8...h4or2Z` | 4.08% | $37.58M |
| 4 | `GpMZbS...TvxFbL` | 3.61% | $33.23M |
| 5 | `GugU1t...rnMD2m` | 3.31% | $30.51M |

光看集中度无法判断大户钱包是锁定、归属期还是团队钱包——下结论前请先去 Solscan 上查这些地址。

## 4. 安全检查

- 增发权限（Solana RPC）：**已撤销**
- 冻结权限（Solana RPC）：**已撤销**
- CoinGecko 链上信息：mint_authority=no，freeze_authority=no
- RugCheck：不适用——流动性锁定不适用于原生 Mint
- 蜜罐标记：**未知（未被标记）**
- GeckoTerminal 评分：**90/100**（已验证）

## 5. 同类对比

类别：Layer 1 (L1)（[类别页](https://www.coingecko.com/en/categories/layer-1)）。

| 代币 | 价格 | 市值 | 24 小时涨跌 |
|---|---|---|---|
| **Solana (SOL)** | $66.1500 | $39.22B | -8.34% |
| [Bitcoin (BTC)](https://www.coingecko.com/en/coins/bitcoin) | $53,028.00 | $1,066.92B | -10.90% |
| [Ethereum (ETH)](https://www.coingecko.com/en/coins/ethereum) | $1,563.65 | $191.19B | -6.31% |
| [BNB (BNB)](https://www.coingecko.com/en/coins/binancecoin) | $515.30 | $67.77B | -8.19% |

对比结论：$39.22B 的市值是同类中位数（$191.19B）的 0.2 倍；24 小时涨跌 -8.34%，同类中位数是 -8.19%。

## 数据来源与方法

- 行情数据：CoinGecko `/coins/solana`、`/coins/solana/market_chart`（30 天）、`/coins/markets`。
- 链上数据：CoinGecko `/onchain/networks/solana/tokens/So11111111111111111111111111111111111111112`、`/info`、`/top_holders`、`/pools`。
- 增发权限：直接从 Solana 主网 RPC 读取（`getAccountInfo`，SPL Token Mint 结构）。
- 生成于 2026-12-03 14:08 UTC。数据由 CoinGecko API 提供。

_本简报仅为研究参考，不是投资建议。数字每分钟都在变，请打开链接的 CoinGecko 页面核对。_