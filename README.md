# 秒连云（Miaolianyun）机场流媒体解锁分流笔记与观影流量预算脚本

围绕 **秒连云（Miaolianyun）** 机场整理的流媒体解锁分流实务笔记、Shadowrocket / Quantumult X 规则片段集，以及观影流量按月折算脚本。

把流媒体看顺、看稳，核心不是无脑切全局，而是把「能解锁该平台的地区节点」与「不走代理的本地流量」拆开。秒连云全线采用 AnyTLS 专线架构，覆盖香港、新加坡、日本、美国、台湾五个常用片库区，全档位标称限速 160 Mbps，月付 8 元起步，同时提供年付活动档与不限时流量包。

👉 **[秒连云官网开户入口](https://mly518.com/#/register?code=6XrOwFZW)** — 建议先开 Air 120G（¥8/月）或按观影频次选不限时包，配合本仓库规则验证常用剧集区解锁效果。

---

## 实务笔记：五个片库区的解锁特征与分工

基于 27 条 AnyTLS 专线节点的留存解锁采样（香港 10、新加坡 5、日本 5、美国 5、台湾 2，延迟区间 116–194 ms、中位数 130 ms），不同地区在流媒体与 AI 服务上的命中率差异明显，分流时建议按平台拆组而不是混在一个自动测速组里：

- **新加坡（5 条）与美国（5 条）—— Netflix / Disney+ / HBO Max 主力组**
  美区与新区的 Netflix 命中率最高（美区 4/5、新区高覆盖），且 Disney+、HBO Max、Spotify、Steam 普遍可放行；适合作为 `StreamingMedia` 策略组的默认选区。
- **香港（10 条）—— 低延迟日常与 TVBAnywhere / 巴哈姆特兼顾组**
  节点数量最多、延迟集中在 117–155 ms；YouTube、Disney+、Spotify、Bilibili 港澳台与 TVBAnywhere 表现均衡，适合挂载 `HKMedia` 与日常网页浏览。
- **日本（5 条）—— 番剧与 Hulu JP 专用组**
  延迟 117–151 ms，5 条节点中有 4 条命中 Netflix，且多数节点支持 ChatGPT 与 Hulu JP；建议归入 `AnimeUnlock` 策略组。
- **台湾（2 条）—— 轻量补位**
  节点数较少，适合作为港日繁忙时的备用出口，不建议作为单一主力。

### 解锁采样速览（27 条节点合计命中数）

- 影音流媒体：Hulu JP `23/27` · Spotify `20/27` · Bahamut `20/27` · Disney+ `19/27` · HBO Max `19/27` · TVBAnywhere `19/27` · YouTube `18/27` · Bilibili `18/27` · TikTok `17/27` · Netflix `16/27`
- 辅助生态：Steam `23/27` · ChatGPT `18/27`

> 注：流媒体风控名单会随 IP 段动态刷新，建议在客户端里把同一片库区的 2–3 条已验证节点放进 `fallback` 或手动优选组，避免单条节点失效时频繁切区导致账号风控。

---

## Shadowrocket 与 Quantumult X 规则片段接入

规则清单位于 [`rules/streaming_media.list`](rules/streaming_media.list)，已按 `StreamingMedia`（综合长视频/音乐）、`AnimeUnlock`（巴哈姆特/Hulu JP）、`ShortVideo`（TikTok）、`HKMedia`（TVBAnywhere）四个策略名做好分组。

### Shadowrocket 接入方式

1. 在客户端「配置」页新建或编辑当前 `.conf` 文件，找到 `[Rule]` 区块。
2. 将 `rules/streaming_media.list` 中的规则条目粘贴到 `[Rule]` 顶部（位于 `FINAL` 之前），或通过远程 `RULE-SET` 引用本文件原始链接。
3. 在节点分组中分别建立 `StreamingMedia`（选美/新节点）、`AnimeUnlock`（选日/港节点）、`ShortVideo`（选美/日/新节点）、`HKMedia`（选香港节点）。

### Quantumult X 接入方式

在配置文件的 `[filter_remote]` 区块添加如下一行（或直接复制到 `[filter_local]` 并把策略名改成你现有的策略组名）：

```ini
[filter_remote]
https://raw.githubusercontent.com/stormjilua/miaolian-streaming-unlock-notes/main/rules/streaming_media.list, tag=Miaolian-Streaming, force-policy=StreamingMedia, update-interval=86400, opt-parser=false, enabled=true
```

如果需要保留清单内四套独立策略名，将 `force-policy=StreamingMedia` 删除即可按规则末列自动路由。

---

## 观影预算与套餐档位按月折算

秒连云共提供 9 个公开档位（全档限速 160 Mbps），分为**周期月付**、**年付活动**与**不限时流量包**三类：

### 周期付（月 / 季 / 半年 / 年）

- **Air 120G**：¥8/月 · ¥24/季 · ¥48/半年 · ¥96/年（折 ¥8.00/月）—— 适合日均 1 小时 1080p 观影与日常浏览。
- **Base 220G**：¥15/月 · ¥45/季 · ¥90/半年 · ¥180/年（折 ¥15.00/月）—— 适合日均 2 小时 1080p 或轻度 4K。
- **Pro 320G**：¥22/月 · ¥66/季 · ¥132/半年 · ¥262/年（折 ¥21.83/月）—— 适合多终端家庭共享追剧。
- **Max 520G**：¥28/月 · ¥82/季 · ¥162/半年 · ¥320/年（折 ¥26.67/月）—— 适合高频 4K HDR 观影与大流量同步。

### 年付活动档（按年一次性结算）

- **150G/月 年付活动**：¥118/年（折 ¥9.83/月，单价约 ¥0.0655/GB）。
- **220G/月 年付活动**：¥168/年（折 ¥14.00/月，比 Base 220G 原年付省 ¥12）。

### 不限时流量包（用完为止，无月底清零）

- **120G 不限时**：¥38（约 ¥0.3167/GB）—— 适合出差或周末偶尔追剧。
- **320G 不限时**：¥78（约 ¥0.2438/GB）—— 适合跨季度备用片库线路。
- **980G 不限时**：¥198（约 ¥0.2020/GB）—— 适合长期备用池与低频 4K 观影。

### 运行本地折算脚本

仓库内置纯标准库脚本 [`scripts/bandwidth_budget.py`](scripts/bandwidth_budget.py)，直接按画质与日均观影时长测算各档位是否够用及月均花费：

```bash
# 默认测算：1080p 画质、日均 1.5 小时（约 126 GB/月）
python3 scripts/bandwidth_budget.py

# 4K 追剧场景：日均 2 小时（约 420 GB/月）
python3 scripts/bandwidth_budget.py --quality 4k --hours 2.0

# 直接指定月耗流量并输出 JSON
python3 scripts/bandwidth_budget.py --monthly-gb 180 --json
```

---

## 仓库清单与开通指引

- `README.md`：流媒体分流实务笔记、规则接入说明与档位解析。
- `rules/streaming_media.list`：Shadowrocket / Quantumult X 通用流媒体分流规则集。
- `scripts/bandwidth_budget.py`：观影码率与月均预算折算工具。
- `LICENSE`：MIT 开源许可。

👉 **[前往秒连云官网选购档位](https://mly518.com/#/register?code=6XrOwFZW)** — 建议先运行 `bandwidth_budget.py` 算清月均观影流量，再挑选最贴合预算的周期档或不限时包。实时在售档位与价格以官网下单页为准。