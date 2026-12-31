<div align="center">

![Maya Strix Halo + Dual RX 7900 XT](docs/hero-banner.svg)

# Maya Strix Halo + Dual RX 7900 XT

**DeepSeek-V4.1-Flash-1214（512K 上下文）在 128 GB 迷你主机 + 双 OCuLink RX 7900 XT 上的配置配方、双口径基准与魔改日志**

[English](README.md) | [简体中文](README_ZH.md) · [更新日志](CHANGELOG_ZH.md) · [基准明细](docs/BENCHMARKS_ZH.md) · [硬件与 OCuLink 指南](docs/HARDWARE-SETUP_ZH.md) · [适用边界记录](docs/DEAD-ENDS_ZH.md) · [源码分支](https://github.com/zyYuc/project-maya/tree/strix-halo-xt)

![ROCm](https://img.shields.io/badge/ROCm-10.2.0-ED1C24?style=flat-square&logo=amd&logoColor=white)
![Prefill](https://img.shields.io/badge/120K%20Prefill-1%2C724%20tok%2Fs-256D67?style=flat-square)
![Decode](https://img.shields.io/badge/60K%20Decode-107.3%20tok%2Fs-2F5485?style=flat-square)
![Needles](https://img.shields.io/badge/5--Needle%20Recall-50%2F50%20(100%25)-256D67?style=flat-square)
![Context](https://img.shields.io/badge/Context-512K%20EXL3--2.5bpw-645E56?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-B87D2B?style=flat-square)

</div>

本仓库基于 [**Project Maya**](https://github.com/mw00/project-maya)（`ROCm 10.2.0`），记录 **FEVM FAEX1（Ryzen AI Max+ 395 / 128 GB LPDDR5x）+ 2 × RX 7900 XT 20 GB（OCuLink PCIe 4.0 ×4）+ Radeon 8060S（110 GB 辅助池）** 运行 **DeepSeek-V4.1-Flash-1214 EXL3-2.5 bpw** 的可复现配置、双口径基准测试、逐版本变更记录与宿主机策略。

- **标准长文（循环模板，8-gram 唯一度 `0.038–0.179`）**：120K 无损暖态 **`1,724 tok/s`** Prefill / **`104.5 tok/s`** Decode；60K 冷态 Decode **`107.3 tok/s`**
- **高唯一度真实代码库（8-gram 唯一度 `0.940–0.979`）**：120K 单轮搬运 **32,795 个专家（读盘 107–112 GB）**，维持 **`1,504–1,522 tok/s`** Prefill / **`84–86 tok/s`** Decode
- **精度与质量指标**：**50/50 轮**五暗号检索全部命中；**Turbo 2.0 均衡档（`b6_p4`）** 三域加权 **`+12.9%`**，`ΔPPL = +0.030%`、`Mean KL = 0.0040`；**狂飙档（`b3_p2`）** 加权 **`+25.4%`**（`zh_reason` **`+37.8%`**）
- **最新构建（`e2242689`）**：新增纯无损 **`DS4_CHUNK_ALIAS=1`**（每卡省 `632 MiB`、借槽 `17→14`、8K/20K/60K 冷读 `-2.80%` 且 100% 逐词一致）+ 上游 PR `#2414` + 6 项稳定性修复，逐版本更新与实测增速见 [**更新日志（CHANGELOG_ZH.md）**](CHANGELOG_ZH.md)

---

## 1. 标准长文基准（5K–120K）

使用带递增编号的循环工程模板（token 8-gram 唯一度 `0.038–0.179`），强制 `reused=0`，每档在 `5% / 25% / 50% / 75% / 95%` 埋入 5 个随机暗号。测试环境：`maya-ds4 @ 5c7e2934`、ROCm `10.2.0`、`thinking off`、`temperature=0`。原始数据见 [`bench/showcase-20261229.json`](bench/showcase-20261229.json)。

![DeepSeek-V4.1-Flash-1214 标准长文 5K-120K 冷暖测速](docs/benchmark-standard-long.svg)

| 上下文（tokens） | 冷态 Prefill (tok/s) | 暖态 Prefill (tok/s) | 读盘 冷/暖 (GB) | 冷态 Decode (tok/s) | 暖态 Decode (tok/s) | 五暗号命中（冷/暖） |
|---|---:|---:|---:|---:|---:|---:|
| **5K**（5,120） | 579.52 | **690.36** | 26.01 / 18.87 | 68.74 | **95.38** | **5/5** · **5/5** |
| **8K**（8,192） | 888.55 | **950.89** | 21.53 / 18.45 | 96.97 | **105.78** | **5/5** · **5/5** |
| **20K**（20,480） | 1,334.75 | **1,342.60** | 25.12 / 24.65 | **106.71** | 104.21 | **5/5** · **5/5** |
| **60K**（61,440） | 1,711.86 | **1,713.20** | 40.03 / 35.85 | **107.32** | 98.06 | **5/5** · **5/5** |
| **120K**（122,880） | 1,713.26 | **1,723.58** | 33.20 / 34.99 | 103.20 | **104.47** | **5/5** · **5/5** |

> **测试定义**：冷态 = 执行 `drop_caches` 清空页缓存后首次 Prefill；暖态 = 空闲等待 20s（触发 `DS4_SETTLE_POOL` 搬运热点专家）后强制全量重读（`cold=1, reused=0`，无 KV 缓存复用）。

---

## 2. 真实代码库压力测试（高唯一度）

语料取自去重后的源码与技术文档（token 8-gram 唯一度 **`0.940–0.979`**）。120K 单轮需经 PCIe 与 NVMe 搬运 **32,795 个专家（读盘 111.85 GB）**，全程 `reused=0`。

![DeepSeek-V4.1-Flash-1214 真实代码库 5K-120K 极限压测](docs/benchmark-real-code.svg)

| 上下文（tokens） | 8-gram 唯一度 | 冷态 Prefill (tok/s) | 暖态 Prefill (tok/s) | 读盘 冷/暖 (GB) | 搬运专家（冷） | 冷态 Decode (tok/s) | 暖态 Decode (tok/s) | 五暗号命中 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **5K**（5,120） | 0.979 | 556.06 | **651.13** | 27.84 / 20.84 | 3,120 | 60.68 | **88.08** | **5/5** · **5/5** |
| **8K**（8,192） | 0.940 | 788.02 | **867.18** | 26.01 / 23.10 | 3,752 | 78.01 | **87.60** | **5/5** · **5/5** |
| **20K**（20,480） | 0.977 | 1,039.70 | **1,056.09** | 40.19 / 36.15 | 7,363 | 87.43 | **98.87** | **5/5** · **5/5** |
| **60K**（61,440） | 0.972 | **1,488.35** | 1,409.50 | 71.67 / 70.81 | 16,967 | 77.03 | **77.74** | **5/5** · **5/5** |
| **120K**（122,880） | 0.950 | 1,503.70 | **1,522.44** | 111.85 / 107.13 | 32,795 | 84.26 | **85.88** | **5/5** · **5/5** |

---

## 3. Turbo 档位：速度与质量帕累托图

同版本 ROCm `10.2.0` 二进制对比。速度：三域（`all6` / `code_gen` / `zh_reason`）各 512 tokens，`T=0`。质量：4 域混合集 **4,347 tokens（`DS4_PPL_STEP=1`，`--dspark off`）** 对照 `no_turbo` 基准计算。

![Turbo 0/1/2 速度与质量帕累托图](docs/benchmark-turbo-pareto.svg)

| 档位 | 三域加权 | 提速 | ms/round | `all6` | `code_gen` | `zh_reason` | `PPL`（`ΔPPL`） | `Top-1` | `Mean KL` | 说明 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **不开 Turbo** | 59.00 tok/s | 0.0% | 49.03 | 59.44 | 64.67 | 53.86 | 3.2455（`+0.000%`） | **100.00%** | **0.0000** | 无损基准 |
| **Turbo 1.0**（`0.12 / rank≥3`） | 67.91 tok/s | +15.1% | 41.12 | 66.05 | 71.72 | 66.27 | 3.2813（`+1.105%`） | 95.40% | 0.0125 | 权重阈值 |
| **★ Turbo 2.0 `b6_p4`** | **66.63 tok/s** | **+12.9%** | 42.14 | 66.29 | 71.07 | 63.01 | **3.2465（`+0.030%`）** | **97.40%** | **0.0040** | 推荐默认 |
| **Turbo 2.0 `b3_p2`** | **74.00 tok/s** | **+25.4%** | **35.85** | **69.90** | **78.37** | **74.22** | 3.2868（`+1.274%`） | 95.12% | 0.0147 | 极限吞吐 |

完整阶段 B 长文原始数据及复现方法见 [`docs/BENCHMARKS_ZH.md`](docs/BENCHMARKS_ZH.md)。

---

## 4. 演进历程与逐项实测提速（`70725c61 → e2242689`）

![优化演进与逐项实测增速](docs/benchmark-evolution.svg)

每次发版合并了哪些上游 PR、加了什么自研特性、实测快了多少、又止损了哪些方向，全部整理在 [**`CHANGELOG_ZH.md`**](CHANGELOG_ZH.md)。

- **硬件与 OCuLink 指南**：[`docs/HARDWARE-SETUP_ZH.md`](docs/HARDWARE-SETUP_ZH.md)
- **本机无增益方向与适用边界**：[`docs/DEAD-ENDS_ZH.md`](docs/DEAD-ENDS_ZH.md)
- **脱敏配置模板与宿主机脚本**：[`config/server.template.json`](config/server.template.json)、[`host-policy/strix-host-policy.sh`](host-policy/strix-host-policy.sh)、[`host-policy/faex1-oculink-lock.sh`](host-policy/faex1-oculink-lock.sh)

---

## 协议与致谢

- 本仓库配置、脚本、数据、图表与文档采用 **MIT License**。
- 引擎基于 [`mw00/project-maya`](https://github.com/mw00/project-maya)（`src/ds4/` 为 MIT 协议，其余模块见上游条款）。
- 感谢 `mw00/project-maya` 维护者及社区同行（包括 [`pepuscz/strix-halo-llm`](https://github.com/pepuscz/strix-halo-llm)），以及 DeepSeek 与 ROCm 社区。
