<div align="center">

# Maya Strix Halo + 双 RX 7900 XT 调优配方与实测

**在 128 GB 迷你主机 + 双 OCuLink 7900 XT 上，把 DeepSeek-V4.1-Flash-1214（512K 上下文）跑到 `1,724 tok/s` 读题 / `107 tok/s` 吐字**

[简体中文](README.md) | [English](README_EN.md) · [完整测速报告](docs/BENCHMARKS.md) · [本机实测经验笔记](docs/DEAD-ENDS.md) · [魔改源码分支](https://github.com/zyYuc/project-maya/tree/strix-halo-xt)

![ROCm](https://img.shields.io/badge/ROCm-10.2.0-ED1C24?style=flat-square&logo=amd&logoColor=white)
![Prefill](https://img.shields.io/badge/120K%20Prefill-1%2C724%20tok%2Fs-2E6F6B?style=flat-square)
![Decode](https://img.shields.io/badge/60K%20Decode-107.3%20tok%2Fs-3B5B8A?style=flat-square)
![Needles](https://img.shields.io/badge/5--Needle%20Recall-50%2F50%20(100%25)-2E6F6B?style=flat-square)
![Context](https://img.shields.io/badge/Context-512K%20EXL3--2.5bpw-6E685F?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-B87D2B?style=flat-square)

</div>

> **特别致谢**：本仓库完全建立在 [`mw00/project-maya`](https://github.com/mw00/project-maya) 维护者与 [`pepuscz`](https://github.com/pepuscz/strix-halo-llm) 等开源社区前辈的无私贡献之上——8060S 辅助池、DSpark 投机解码、`DS4_SETTLE_POOL`、`DS4_AR2` 与 Turbo 等核心基石均来自上游与社区。这里仅整理我们在 **Ryzen AI Max+ 395（128 GB 统一内存）+ 2 张 RX 7900 XT 20 GB（OCuLink 外接）+ Radeon 8060S** 上的开箱配置配方、双口径实测记录与适用边界笔记，供同好参考交流。
>
> - **合成标准长文（参考社区 `five-phrase` 口径）**：120K 无损暖态 **`1,724 tok/s`** 读题 / **`104.5 tok/s`** 吐字，60K 冷态吐字达 **`107.3 tok/s`**
> - **高唯一度真实代码库压测**：120K 单轮搬运 **3.2 万+ 个专家（读盘 107–112 GB）**，仍稳在 **`1,504–1,522 tok/s`** 读题 / **`84–86 tok/s`** 吐字
> - **质量与速度透明记录**：**50/50 轮**大海捞针暗号 **100% 满中**；日常推荐 **Turbo 2.0 均衡档（`b6_p4`）**，加权提速 **`+12.9%`** 而困惑度仅变动 **`+0.030%`**（`KL = 0.0040`）；追求更高手速可切 **Turbo 2.0 狂飙档（`b3_p2`）**，中文推理 **`+37.8%`**、三域加权 **`+25.4%`**（`74.0 tok/s`）

---

## 1. 合成标准长文测速（Standard 5-Phrase）

参考社区常用的循环模板长文口径（`five-phrase` 风格，每段带递增编号，token 8-gram 唯一度 `0.038–0.179`），**零 KV 缓存复用（`reused=0`）**，每档在 `5% / 25% / 50% / 75% / 95%` 埋入 5 个随机暗号。所有数字均为本机实测（`5c7e2934` + ROCm `10.2.0` + `thinking off` + `T=0`，原始 JSON：[`bench/showcase-20261229.json`](bench/showcase-20261229.json)）。

![DeepSeek-V4.1-Flash-1214 合成标准长文 5K-120K 冷暖测速](docs/benchmark-standard-5phrase.svg)

| 上下文长度（词元） | 冷态读题 (tok/s) | 暖态读题 (tok/s) | 冷态读盘 (GB) | 暖态读盘 (GB) | 冷态吐字 (tok/s) | 暖态吐字 (tok/s) | 5 暗号命中（冷/暖） |
|---|---:|---:|---:|---:|---:|---:|---:|
| **5K**（5,120） | 579.52 | **690.36** | 26.01 | 18.87 | 68.74 | **95.38** | **5/5** · **5/5** |
| **8K**（8,192） | 888.55 | **950.89** | 21.53 | 18.45 | 96.97 | **105.78** | **5/5** · **5/5** |
| **20K**（20,480） | 1,334.75 | **1,342.60** | 25.12 | 24.65 | **106.71** | 104.21 | **5/5** · **5/5** |
| **60K**（61,440） | 1,711.86 | **1,713.20** | 40.03 | 35.85 | **107.32** | 98.06 | **5/5** · **5/5** |
| **120K**（122,880） | 1,713.26 | **1,723.58** | 33.20 | 34.99 | 103.20 | **104.47** | **5/5** · **5/5** |

> **口径致谢**：本节的双口径测试思路（将循环模板长文与高唯一度真实代码分开记录）深受 [`pepuscz/strix-halo-llm`](https://github.com/pepuscz/strix-halo-llm) 启发，非常感谢其公开的优秀测速方法与经验分享。不同硬件、显卡和量化精度（例如 2.5 bpw 与 2.9 bpw）各有侧重与取舍，本表仅如实记录本机 EXL3-2.5 bpw 配置下的表现，供同好参考。
>
> **术语大白话**：「冷态」= 刚清空系统文件缓存、第一次硬读；「暖态」= 空闲等 20 秒让后台把热点专家提前搬进显存和 8060S 内存池后，再强制全量重读一遍（不走 KV 缓存复用）。

---

## 2. 真实代码库极限压测（高唯一度）

重复模板有助于观察算力与显存复用上限，真实开发场景则更接近**几乎不重复的源码与文档**。以下语料来自去重后的项目源码与技术文档（token 8-gram 唯一度 **`0.940–0.979`**），120K 单轮需跨 PCIe 和固态硬盘按需搬运 **32,795 个专家（读盘 111.85 GB）**——同样全程 `reused=0`、**5/5 暗号全中**。

![DeepSeek-V4.1-Flash-1214 真实代码库 5K-120K 极限压测](docs/benchmark-real-code.svg)

| 上下文长度（词元） | 8-gram 唯一度 | 冷态读题 (tok/s) | 暖态读题 (tok/s) | 读盘量 冷/暖 (GB) | 搬运专家数（冷） | 冷态吐字 (tok/s) | 暖态吐字 (tok/s) | 5 暗号命中 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **5K**（5,120） | 0.979 | 556.06 | **651.13** | 27.84 / 20.84 | 3,120 | 60.68 | **88.08** | **5/5** · **5/5** |
| **8K**（8,192） | 0.940 | 788.02 | **867.18** | 26.01 / 23.10 | 3,752 | 78.01 | **87.60** | **5/5** · **5/5** |
| **20K**（20,480） | 0.977 | 1,039.70 | **1,056.09** | 40.19 / 36.15 | 7,363 | 87.43 | **98.87** | **5/5** · **5/5** |
| **60K**（61,440） | 0.972 | **1,488.35** | 1,409.50 | 71.67 / 70.81 | 16,967 | 77.03 | **77.74** | **5/5** · **5/5** |
| **120K**（122,880） | 0.950 | 1,503.70 | **1,522.44** | 111.85 / 107.13 | 32,795 | 84.26 | **85.88** | **5/5** · **5/5** |

---

## 3. Turbo 0 / 1 / 2 速度与质量取舍参考

为了方便不同偏好的朋友按需在速度与精度之间取舍，感谢上游提供了灵活的 Turbo 开关。这里把 **4 档配置** 放在 **ROCm `10.2.0` 同一版本、同起跑线** 下测试：三域（通用 `all6` / 代码 `code_gen` / 中文推理 `zh_reason`，各 512 词元 `T=0`）测速度，4 域 **4,347 词元（`DS4_PPL_STEP=1`）** 测质量指标。

![Turbo 0/1/2 速度与质量帕累托图](docs/benchmark-turbo-pareto.svg)

| 档位（怎么理解） | 三域加权均速 | 较无损提速 | 每轮耗时 (ms/r) | 通用 `all6` | 代码 `code_gen` | 中文推理 `zh_reason` | 困惑度 `PPL`（变动） | 首词一致率 `Top-1` | 偏移度 `Mean KL` | 适用场景 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **不开 Turbo**（无损基准） | 59.00 tok/s | 0.0% | 49.03 | 59.44 | 64.67 | 53.86 | 3.2455（`+0.000%`） | **100.00%** | **0.0000** | 极限校验 |
| **Turbo 1.0**（`0.12 / rank≥3`） | 67.91 tok/s | +15.1% | 41.12 | 66.05 | 71.72 | 66.27 | 3.2813（`+1.105%`） | 95.40% | 0.0125 | 经典阈值档 |
| **★ Turbo 2.0 均衡**（`b6_p4`） | **66.63 tok/s** | **+12.9%** | 42.14 | 66.29 | 71.07 | 63.01 | **3.2465（`+0.030%`）** | **97.40%** | **0.0040** | **日常主力** |
| **Turbo 2.0 狂飙**（`b3_p2`） | **74.00 tok/s** | **+25.4%** | **35.85** | **69.90** | **78.37** | **74.22** | 3.2868（`+1.274%`） | 95.12% | 0.0147 | 追求极致手速 |

> **选档小建议**：在我们的实测语料上，**`Turbo 2.0 均衡（b6_p4）`** 兼顾了提速与高保真（`Mean KL 0.0040`、`ΔPPL +0.030%`、`Top-1 97.40%`）；经典阈值档 **Turbo 1.0** 在特定轻尾分布下依然简单好用，如果更追求写代码与中文推理的极致响应，也可以进一步尝试 **`Turbo 2.0 狂飙（b3_p2）`**（三域加权 `74.0 tok/s`，中文推理 `+37.8%`）。
>
> **读题侧参数参考（`FAST7` 与整包 `DS4_PROMPT_FAST=1`）**：现役 `FAST7` 子集 `Mean KL = 0.0063`（`ΔPPL +0.053%`, `Top-1 96.0%`，1,024 tok），适合希望尽量贴近基准分布的日常场景；若对速度更敏感且可接受更大分布偏移，上游也保留了整包 `DS4_PROMPT_FAST=1`（本机实测 `Mean KL = 0.1992`, `ΔPPL +1.766%`，5,426 tok）。

完整阶段 B 长文原始表、物理原因解释与复现实验步骤见 [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md)。

---

## 硬件与软件底座

| 部件 | 实测规格与说明 |
|---|---|
| 主机 / 处理器 | FEVM FAEX1 · AMD Ryzen AI Max+ 395（16C/32T，日常锁 `3.6 GHz + balance_power`） |
| 统一内存 | 128 GB LPDDR5x（实测带宽 ~229 GB/s，零 Swap / zram） |
| 双独显（TP2） | 2 × RX 7900 XT 20 GB（`gfx1100`，独立 OCuLink PCIe 4.0 ×4，~7.2 GB/s，无 Switch），常驻 ~2,480 个热专家 |
| 核显辅助池 | Radeon 8060S（`gfx1151`，DPM `auto`），常驻 110 GB 辅助池 |
| 存储 / 模型 | 1 TB NVMe · `DeepSeek-V4.1-Flash-1214 EXL3-2.5-derisked`（`--mmap-experts on`） |
| 系统 / 驱动 | Ubuntu 26.04.1 LTS（内核 `7.0.0`）· ROCm `10.2.0` |

---

## 这套配方的关键提速拼图（致敬上游与社区）

核心引擎能力大多由 `mw00/project-maya` 上游与社区前辈打造，本仓在此基础上做了针对双 7900 XT + Strix Halo 的参数组合实测与少量补丁贡献：

1. **上游与社区核心基石**（衷心感谢！）：`DS4_HELPER=2`（8060S 辅助池）、`DS4_AR2=2`、`DS4_SETTLE_POOL=1`（空闲预热，二轮追问收益显著）、DSpark 投机解码以及灵活的 Turbo 1.0 / 2.0 开关。
2. **V2 四件套**（本仓补丁实测）：`DS4_PREROT_DOWN=1` + `DS4_FUSED_MOE_ACC=1` + `DS4_EXL3_WIN_PREROT=1` + `DS4_LIGHT_BATCH=1`，60K 读题 `-5.94%`、20K `-4.60%`。
3. **`DS4_PROMPT_CPU_LIGHT=4`**（本仓补丁实测）：核显池放不下的冷轻专家交 Zen 5 AVX-512 并行算，短追问 `56..304` 提速 **`-23.47%`**，搬运专家少 **`-55.78%`**。
4. **`DS4_READ_SLICE=1`**（本仓补丁，参考社区多线程读盘思路）：单文件连续 EXL3 专家按 1 MiB 切片并发读盘，8K 冷/暖读题快 **`10%+`**（纯无损 `KL=0`）。
5. **Turbo 2.0 `b6_p4`**（上游机制 + 本机选型）：按排名与层保护跳过极轻尾专家，三域加权 **`+12.9%`** 且 `ΔPPL` 仅 **`+0.030%`**。
6. **`FAST7` 精细组合**：保留 7 个近无损读题快开关（20K `-4.23%`，`KL 0.0063`）。
7. **`DS4_SHORT_MARK=1` + `DS4_MK_SPLIT_SAMPLE=1`**：极短追问省 14–15 ms（`KL=0`）+ 双卡随机采样并行草稿头。
8. **宿主机 90W/88°C 静音策略**：`CPU 3.6 GHz + balance_power` + `8060S auto` + 双 RX 7900 XT `-60 mV`，省 ~20W、CPU 降温 **`8.1°C`**、8060S 主频反升 **`+81 MHz`**。

> 想了解本机实测中哪些改动没有带来净收益及各自适用边界，欢迎参阅 [`docs/DEAD-ENDS.md`](docs/DEAD-ENDS.md)。

---

## 仓库结构与快速上手

```text
config/server.template.json         # 现役启动参数与全量 env 脱敏模板
host-policy/strix-host-policy.sh    # FEVM FAEX1 + 双 RX 7900 XT 功耗/风扇策略
scripts/render_charts.py            # 从 JSON 一键重绘 3 张浅色风 SVG 图表
scripts/push-maya-fork.sh           # 推送魔改源码前的自动隐私扫描脚本
docs/BENCHMARKS.md                  # 完整口径说明、原始长文数据表与复现方法
docs/DEAD-ENDS.md                   # 本机实测无增益方向与适用边界笔记
docs/benchmark-*.svg                # 首页 3 张高清矢量图表
bench/                              # 8 份本机实测原始 JSON（含 showcase-20261229.json）
```

### 一键重绘所有图表

```bash
python3 scripts/render_charts.py
```

### 已向官方 [`mw00/project-maya`](https://github.com/mw00/project-maya) 提交的 PR

非常感谢维护者花时间评审与收编社区补丁：

| PR | 内容 | 当前状态 |
|---|---|---|
| [#2078](https://github.com/mw00/project-maya/pull/2078) | RDNA3 WMMA 稠密读题核 + `K2=6/8` 路径 | **已合入 `v1.2.37`** |
| [#2364](https://github.com/mw00/project-maya/pull/2364) | `MAYA_DS4_READ_SLICE`（1 MiB 切片并行读盘） | `OPEN / MERGEABLE` |
| [#2365](https://github.com/mw00/project-maya/pull/2365) | `MAYA_DS4_SHORT_MARK`（2–7 词元单窗口检查点） | `OPEN / MERGEABLE` |
| [#2211](https://github.com/mw00/project-maya/pull/2211) | HIP RDNA3 `PREROT_DOWN` / `FUSED_MOE_ACC` / `WIN_PREROT` / `SetArgs::eptr` | `OPEN / CONFLICTING`（待评审） |
| [#2204](https://github.com/mw00/project-maya/pull/2204) | `MAYA_DS4_PROMPT_CPU_LIGHT`（离池冷轻专家 CPU 分流） | `OPEN / CONFLICTING`（待评审） |
| [#2081](https://github.com/mw00/project-maya/pull/2081) | `DS4_ATTN_WIN_MMA`（HIP 解码窗口注意力拆分矩阵核） | `OPEN / CONFLICTING`（待评审） |

---

## 协议与致谢

衷心感谢所有让本地大模型跑得更快、更稳、更省心的开发者与开源项目：

- **[`mw00/project-maya`](https://github.com/mw00/project-maya)**：感谢项目作者与所有维护者打造了如此出色的异构 MoE 推理引擎，并开源了 8060S 辅助池、DSpark、Turbo 等大量精妙设计（根目录与 `src/ds4/` 为 MIT 协议，仅 `src/qwen4moe/` 遵循上游专属贡献条款）。
- **[`pepuscz/strix-halo-llm`](https://github.com/pepuscz/strix-halo-llm)**：特别感谢 `pepuscz` 长期在 Strix Halo 与 RDNA3 双卡生态里毫无保留地分享调优思路、基准测试方法与大量高质量上游 PR（`DS4_HELPER`、`DS4_AR2`、`DS4_SETTLE_POOL`、`DS4_READ_SLICE` 切片读盘等思路都让我们受益良多）。
- **DeepSeek 团队、EXL3 量化作者与 ROCm / TheRock 社区**：感谢开放权重模型、高质量量化方案及持续进化的 AMD 工具链。
- 本仓库的配置模板、脚本、实测数据与文档采用 **MIT License**，欢迎自由参考与交流。
