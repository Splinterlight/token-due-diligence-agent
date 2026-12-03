# 尽调简报：Bonk（BONK）

合约地址（Mint）： `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`  ·  生成时间：2026-12-03 14:08 UTC
CoinGecko: [Bonk](https://www.coingecko.com/en/coins/bonk)  ·  GeckoTerminal: [代币页](https://www.geckoterminal.com/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263)

**风险评级：中**——前十持有人掌控流通量的 40.6%。Bonk（BONK）现价 $0.00000207，市值 $182.11M。增发权限与冻结权限均已在链上撤销。30 天涨跌：-27.11%。

信任条：增发 ✓ 已撤销 · 冻结 ✓ 已撤销 · 流动性锁定 22% · 前十 40.6%

## 大白话解读

两个最关键的安全开关都关了：没人能多印币，也没人能冻结你的币。10 个大户攥着 40.6% 的币，筹码很集中，他们卖出时价格会跌得很快。买卖池子里只有 21.9% 的钱是锁死的，剩下的理论上能被抽走，抽走后币就很难卖掉了。

## 结论

| 检查项 | 结果 | 说明 |
|---|---|---|
| 增发权限 | 通过 | 链上已撤销 — 印钞机已经关了——没人能多印币。 |
| 冻结权限 | 通过 | 链上已撤销 — 没人能冻结你的币。 |
| 流动性锁定 | 警告 | 仅 21.9% 的流动性被锁定（RugCheck） — 池子里只有一部分钱锁死了，剩下的能被抽走。 |
| 前十持有人 | 警告 | 占流通量 40.6%（共 1,021,266 个持有人） — 几个大户拿着很大一块，他们一卖价格就跌得快。 |
| 蜜罐 | 通过 | 未被标记 — 没发现陷阱——买了就能卖。 |
| 流动性 | 通过 | 最深池子 $191.91K — 买卖池子里钱很足，买进卖出都容易。 |
| GT 评分 | 通过 | GT 评分 62/100 — 第三方评分认为这个币正常。 |

## 1. 价格与市值

| 指标 | 数值 |
|---|---|
| 现价（美元） | [$0.00000207](https://www.coingecko.com/en/coins/bonk) |
| 市值 | [$182.11M](https://www.coingecko.com/en/coins/bonk) |
| 完全稀释估值 | $182.11M |
| 24 小时成交额 | $30.18M |
| 24 小时涨跌 | -5.46% |
| 7 天涨跌 | -5.25% |
| 30 天涨跌 | -27.11% |
| 30 天价格区间 | $0.0000019758 – $0.0000031389 |
| 流通量 | 87,994,263,807,040 |
| 总量 | 87,994,263,812,040 |
| 最大供应量 | 87,995,282,867,001 |

## 2. 流动性

| 池子 | 储备金（美元） | 24 小时成交额 |
|---|---|---|
| [Bonk / USDC](https://www.geckoterminal.com/solana/pools/31p1hptjhFo6ZD8oBqkfutNXQKGGPyi7YcEAfsyKW777) | $191.91K | $545.34K |
| [Bonk / SOL](https://www.geckoterminal.com/solana/pools/5zpyutJu9ee6jFymDGoK7F6S5Kczqtc9FomP3ueKuyA9) | $205.95K | $404.69K |
| [Bonk / USDC](https://www.geckoterminal.com/solana/pools/5Dp922oSaj9rdLHTxZzq1B7QV7KmwY7U7K1JNCRhc45J) | $63.58K | $28.62K |
| [Bonk / SOL](https://www.geckoterminal.com/solana/pools/AtcGozT6i1GR3wJAjVwRwmt7qbHqZrBUqKs2DcMAKoVe) | $47.67K | $15.87K |
| [Bonk / SOL](https://www.geckoterminal.com/solana/pools/3ne4mWqdYuNiYrYZC9TrA3FcfuFdErghH97vNPbjicr1) | $52.15K | $5.97K |

前 5 大池子共持有 $561.26K 储备金（[池子列表](https://www.geckoterminal.com/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263)）。
粗略估算：在最深池子卖出 $10,000，大约会让价格波动 4.95%。

## 3. 持有人

持有人总数：**1,021,266** ([代币页](https://www.geckoterminal.com/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263))
前十持有人：占流通量 **40.6%**。

| 排名 | 持有人 | 占比 | 价值（美元） |
|---|---|---|---|
| 1 | `51yZyD...bmQU5j` | 10.40% | $18.94M |
| 2 | `9WzDXw...YtAWWM` | 9.49% | $17.28M |
| 3 | `5Lncei...iXYzA7` | 4.84% | $8.82M |
| 4 | `8Mm46C...zrMZQH` | 2.94% | $5.36M |
| 5 | `3B7XAQ...hhei9z` | 2.91% | $5.31M |

光看集中度无法判断大户钱包是锁定、归属期还是团队钱包——下结论前请先去 Solscan 上查这些地址。

## 4. 安全检查

- 增发权限（Solana RPC）：**已撤销**
- 冻结权限（Solana RPC）：**已撤销**
- CoinGecko 链上信息：mint_authority=no，freeze_authority=no
- 流动性锁定（RugCheck）：**21.9%**（[完整报告](https://rugcheck.xyz/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263)）
- 蜜罐标记：**未知（未被标记）**
- GeckoTerminal 评分：**62/100**（已验证）
- 开发者持仓：**0.0%**

## 5. 同类对比

类别：Solana Meme（[类别页](https://www.coingecko.com/en/categories/solana-meme-coins)）。

| 代币 | 价格 | 市值 | 24 小时涨跌 |
|---|---|---|---|
| **Bonk (BONK)** | $0.00000207 | $182.11M | -5.46% |
| [Pudgy Penguins (PENGU)](https://www.coingecko.com/en/coins/pudgy-penguins) | $0.00412602 | $259.36M | -8.07% |
| [Official Trump (TRUMP)](https://www.coingecko.com/en/coins/official-trump) | $0.823685 | $242.05M | +4.11% |
| [dogwifhat (WIF)](https://www.coingecko.com/en/coins/dogwifcoin) | $0.134824 | $134.68M | -3.88% |

对比结论：$182.11M 的市值是同类中位数（$242.05M）的 0.8 倍；24 小时涨跌 -5.46%，同类中位数是 -3.88%。

## 数据来源与方法

- 行情数据：CoinGecko `/coins/bonk`、`/coins/bonk/market_chart`（30 天）、`/coins/markets`。
- 链上数据：CoinGecko `/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`、`/info`、`/top_holders`、`/pools`。
- 增发权限：直接从 Solana 主网 RPC 读取（`getAccountInfo`，SPL Token Mint 结构）。
- 生成于 2026-12-03 14:08 UTC。数据由 CoinGecko API 提供。

_本简报仅为研究参考，不是投资建议。数字每分钟都在变，请打开链接的 CoinGecko 页面核对。_