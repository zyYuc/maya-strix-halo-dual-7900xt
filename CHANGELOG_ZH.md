# 更新日志（Changelog）

[English](CHANGELOG.md) | [简体中文](CHANGELOG_ZH.md) · [返回中文主页](README_ZH.md) · [基准明细](docs/BENCHMARKS_ZH.md) · [适用边界记录](docs/DEAD-ENDS_ZH.md)

本文件按时间倒序记录 **FEVM FAEX1（Ryzen AI Max+ 395 / 128 GB LPDDR5x）+ 双 RX 7900 XT 20 GB（OCuLink）+ Radeon 8060S（110 GB 辅助池）** 专机配方的每一次更新内容、合并或移植的上游 PR、本机实测提速与质量指标，以及实测无收益而止损的方向。

- **魔改源码分支**：[`zyYuc/project-maya@strix-halo-xt`](https://github.com/zyYuc/project-maya/tree/strix-halo-xt)（分叉自上游 [`mw00/project-maya`](https://github.com/mw00/project-maya) `v1.2.21 @ 70725c61`）
- **测速口径**：所有增速数据均来自 `DeepSeek-V4.1-Flash-1214 EXL3-2.5-derisked` 真机对照实测（同权重、只读热度表、确认无现场 `hipBLASLt` 搜索干扰 `lt_searched=false`）。未赢过基线或存在安全/质量风险的方向均如实标注为**实测止损**。

---

## 版本演进速查表

| 日期 | 构建版本 | ROCm | 核心改动与移植上游 PR | 实测速度与质量变化 |
|---|---|---|---|---|
| **2026-12-31** | [`e2242689`](https://github.com/zyYuc/project-maya/commit/e2242689) | `10.2.0` | **自研 `DS4_CHUNK_ALIAS=1`** + 上游 PR [#2414](https://github.com/mw00/project-maya/pull/2414) + 6 项稳定性移植（[#2150](https://github.com/mw00/project-maya/pull/2150)、[#2142](https://github.com/mw00/project-maya/pull/2142)、[#2157](https://github.com/mw00/project-maya/pull/2157)、[#2344](https://github.com/mw00/project-maya/pull/2344)、`stop→cut`、Anthropic 工具校验） | 每卡省显存 **`632 MiB`**（借槽 `17→14`），8K/20K/60K 冷读 **`-2.80%`**（8K `-8.20%`，`3/3` 逐词一致）；PR `#2414` 无损吐字 **`+0.62%`**、短读题 **`-5.98%`** |
| **2026-12-29** | [`5c7e2934`](https://github.com/zyYuc/project-maya/commit/5c7e2934) | `10.2.0` | **`DS4_READ_SLICE=1`** + **`FAST7`** + **Turbo 2.0 `b6_p4`** + 上游 [#2062](https://github.com/mw00/project-maya/pull/2062)、[#2166](https://github.com/mw00/project-maya/pull/2166)、[#2162](https://github.com/mw00/project-maya/pull/2162)、[#2298](https://github.com/mw00/project-maya/pull/2298)、`5337c79d` | `DS4_READ_SLICE` 8K 读题 **`-10.1% / -10.6%`**（`KL=0`）；`FAST7` 20K **`-4.23%`**（`KL 0.0063`）；Turbo 2.0 `b6_p4` **`+12.9%`**（`KL 0.0040`, `ΔPPL +0.030%`）；120K 暖态 **`1,724 / 104.5 tok/s`** |
| **2026-12-27** | [`ca3a7dcd`](https://github.com/zyYuc/project-maya/commit/ca3a7dcd) | `10.2.0` | **`DS4_SHORT_MARK=1`** + **`DS4_MK_SPLIT_SAMPLE=1`** + 原版 vs 魔改版统一基准对比 | 相对原版 `70725c61`：`+89` 追问耗时 **`-39.2%`**，20K 读题 **`+15.6%`**，60K 读题 **`+11.2%`**（少读盘 `12.7 GB`），60K 吐字 **`+35.7% / +36.6%`** |
| **2026-12-26** | [`e8c07e02`](https://github.com/zyYuc/project-maya/commit/e8c07e02) / [`a37e7baf`](https://github.com/zyYuc/project-maya/commit/a37e7baf) | `10.2.0` | **ROCm `7.2.4 → 10.2.0` 正式升级** + 10 项上游稳定性与服务端移植（[#2213](https://github.com/mw00/project-maya/pull/2213)、[#2200](https://github.com/mw00/project-maya/pull/2200)、[#1999](https://github.com/mw00/project-maya/pull/1999)、[#2217](https://github.com/mw00/project-maya/pull/2217)、[#2098](https://github.com/mw00/project-maya/pull/2098)、[#2112](https://github.com/mw00/project-maya/pull/2112)、[#2143](https://github.com/mw00/project-maya/pull/2143)、[#2148](https://github.com/mw00/project-maya/pull/2148)、[#2155](https://github.com/mw00/project-maya/pull/2155)、[#2164](https://github.com/mw00/project-maya/pull/2164)） | ROCm 10.2.0 四档读题 **`-1.75%`**（`5/5` 对全胜），`PPL -0.006%`；`DS4_SHORT_MARK=1` 2–7 词元回填 **`-21.85%`**（`KL=0`） |
| **2026-12-25** | [`1e5bd001`](https://github.com/zyYuc/project-maya/commit/1e5bd001) | `7.2.4` | **V2 RDNA3 四件套算子**（`PREROT_DOWN` + `FUSED_MOE_ACC` + `WIN_PREROT` + `LIGHT_BATCH`）+ 宿主机 `CPU 3.6 GHz + balance_power` | ABBA `n=5`：60K 读题 **`-5.94%`**（`p=0.0036`）、20K **`-4.60%`**、8K **`-2.62%`**、`PPL -0.060%`；宿主机策略省 **`~20 W`**、CPU 降温 **`8.1 °C`**、8060S 主频 **`+81 MHz`** |
| **2026-12-24** | [`be4a3d61`](https://github.com/zyYuc/project-maya/commit/be4a3d61) | `7.2.4` | **`DS4_PROMPT_CPU_LIGHT=4`**（离池冷轻专家交 Zen 5 AVX-512 并行计算） | ABBA `n=5`：56–304 词元短追问 **`-23.47%`**（`88/112` 词元 **`+51.9%`**），专家搬运 **`-55.78%`**，多序列 `ΔPPL -0.611%` |
| **2026-12-23** | [`8b85e3ee`](https://github.com/zyYuc/project-maya/commit/8b85e3ee) | `7.2.4` | **稳定性车 1**（移植 11 项上游修复：[#1743](https://github.com/mw00/project-maya/pull/1743)、[#1970](https://github.com/mw00/project-maya/pull/1970)、[#2088](https://github.com/mw00/project-maya/pull/2088)、[#2092](https://github.com/mw00/project-maya/pull/2092)–[#2095](https://github.com/mw00/project-maya/pull/2095)、[#2097](https://github.com/mw00/project-maya/pull/2097)、[#2110](https://github.com/mw00/project-maya/pull/2110)、[#2114](https://github.com/mw00/project-maya/pull/2114)、[#2115](https://github.com/mw00/project-maya/pull/2115)） | 加固服务重启恢复、恶意 PDF/Office 解析上限、Engram 边界、`KillMode=mixed`；质量门禁拦截有损整包 `DS4_PROMPT_FAST=1`（`KL 0.199`） |
| **2026-12-22** | [`cf073d45`](https://github.com/zyYuc/project-maya/commit/cf073d45) | `7.2.4` | 移植上游 [#1901](https://github.com/mw00/project-maya/pull/1901)（Zen 5 AVX-512 VBMI2）、[#1936](https://github.com/mw00/project-maya/pull/1936)（`DS4_AR2=2` 缓冲减半）、启用 **`DS4_SETTLE_POOL=1`** | Zen 5 `K2=5` CPU 核 **`+23.7%–+31.0%`**（92 GB/s）；`DS4_AR2=2` 省 `315 MB` 内存；`SETTLE_POOL` 二轮追问读题 **`+25.19%`**、`CPU lane -73%`、吐字 **`+8.85%`** |
| **2026-12-18** | [`b0818d51`](https://github.com/zyYuc/project-maya/commit/b0818d51) / [`2343d30e`](https://github.com/zyYuc/project-maya/commit/2343d30e) | `7.2.4` | **RDNA3 WMMA `gemm_rows` & `mv`**、`K2=6/8` 零 LDS WMMA、`EXL3_MIX_SPEC=1`、`--ppl-ref`、Turbo 2.0、`ds4_env_guard.hpp` | `gemm_rows` WMMA **`1.57×–2.27×`**、`mv` WMMA **`1.10×–1.59×`**；修复 Turbo 2.0 双卡对称性后 `ΔPPL` 降至 **`-0.04%`**；核心 WMMA 已被上游 [#2078](https://github.com/mw00/project-maya/pull/2078) 合入 `v1.2.37` |
| **2026-12-17** | [`70725c61`](https://github.com/zyYuc/project-maya/commit/70725c61) | `7.2.4` | **初始基线锚点（`lab-base-70725c61`）**，源自上游 `mw00/project-maya v1.2.21` | 初始基准：`+89` 追问 `951 ms`、20K 冷读 `963 tok/s`、60K 冷读 `1,344 tok/s`、60K 冷态吐字 `62.7 tok/s` |

---

## 逐版本变更详情

### 2026-12-31 · 版本 `e2242689`（ROCm `10.2.0`）— 纯无损 `DS4_CHUNK_ALIAS=1`、上游 PR `#2414` 与 6 项稳定性修复

**源码提交**：[`e2242689`](https://github.com/zyYuc/project-maya/commit/e2242689) · **配方提交**：[`379df1a`](https://github.com/zyYuc/maya-strix-halo-dual-7900xt/commit/379df1a) · **原始数据**：[`bench/chunk-alias-pr2414-20261231.json`](bench/chunk-alias-pr2414-20261231.json)

#### 自研改动
- **新增纯无损分块临时显存复用（`DS4_CHUNK_ALIAS=1`）**：把一次前向计算中先后运行、互不重叠的 4 个阶段临时缓冲（`entry` → `attention` → `shared` → `routed`）安全叠放复用，同时严格保持 Engram 查表缓冲 `eg_rows`（含 `DS4_EG_LATE=1`）与其他持久缓冲独占。
- 配套补齐独立 C++20 布局边界单测（`ds4_chunk_alias_test`）与 `ds4_env_guard` 白名单登记。

#### 合并 / 移植的上游 PR（`mw00/project-maya`）
- **PR [#2414](https://github.com/mw00/project-maya/pull/2414)**（`39ae62db`）：修复 `#2166` 引入的单组 TP2 后台专家热换入卡顿回归（单组模式下不再无谓等待下一轮 `idle_ev`）。
- **PR [#2150](https://github.com/mw00/project-maya/pull/2150)**（`73b5c3af`）：`tensors.txt` 严格解析与文件下标/偏移越界校验。
- **PR [#2142](https://github.com/mw00/project-maya/pull/2142)**（`11ad2e85`）：会话槽位 `.bin`/`.meta` 溢出与词元序列一致性校验（`ds4_slot_check.hpp`）。
- **PR [#2157](https://github.com/mw00/project-maya/pull/2157)**（`307dd3ef`）：Engram 文件头维度与层数上限校验（`ds4_engram_check.hpp`）。
- **PR [#2344](https://github.com/mw00/project-maya/pull/2344)**：跨进程 `flock` 文件锁保护 PCIe 校准文件并发写入（实测修复前 64 次并发丢 32 条，修复后保留 64/64 条）。
- **上游 `0a482c85` + `2f651f06`**：将服务端强制切断方法由 `stop()` 重命名为 `cut()`，保留优雅停机语义。
- **上游 `fbff62e5`**：补齐 `serve/frontend.py` 的 Anthropic `tools` 条目校验，并将 `serve/ds41_encoding.py` 的 `assert` 改为 `ValueError`。

#### 实测速度与质量收益
- **`DS4_CHUNK_ALIAS=1`**（同二进制 1v1 冷读，`--drop-caches`，`lt_searched=false`）：
  - **显存节省**：16K 分块每卡真省 **`632.132 MiB`**，读题借槽从 **`17 → 14` 槽/层**（每卡多留 **120 个**常驻专家槽位）。
  - **真实代码库冷读（3/3 全胜）**：8K **`-8.20%`**、20K **`-0.58%`**、60K **`-2.35%`**，合计 **`-2.80%`**（省 `2.09 s`）、少读盘 **`3.86 GiB`**、归还显存省 **`184–304 ms`**。
  - **质量**：**`3/3` 100% 逐词一致（`first_diff = -1`）**。
- **PR `#2414` + 6 项稳定性**（`714462af` vs `5c7e2934`，纯无损 3 域 × 512 词元 `T=0`）：
  - 加权吐字 **`+0.62%`**（`43.93 → 44.20 tok/s`），短读题 **`-5.98%`**（`4,835.7 → 4,546.7 ms`，3/3 全胜），Linux 服务端单测 **`257/257` 全绿**。

#### 实测止损（未合入主线）
- **`DS4_HIT_PIPE`（`archive/hit-pipe-20261231 @ 009fcb11`）**：命中驱动异步专家暂存流水线（独立盲审与 TSan 全过，两卡实证激活），但同二进制 1v1 测速 5 档读题总计仅 `-1.02%`（512/1536 短追问反慢 `+4.70%`，8K/20K/60K 仅 `-1.67%`）、3 域吐字倒退 `-4.79%`，未达显著提速门槛直接归档止损。
- **`DS4_SLAB_AR2`（`exp/slab-ar2-20261231 @ 2d362866`）**：源码核实 `ar2_kernel` 存在 64 块无限自旋等待且两卡片宽可能不等，存在真实 GPU 抢占死锁风险，未接入。
- **`DS4_FUSE_AR_POST=1`（ROCm `10.2.0` 复测）**：叠加 `DS4_LATE_POST=1` 下加权吐字 `-0.95%`（`44.43 → 44.01 tok/s`），维持默认关闭。

---

### 2026-12-29 · 版本 `5c7e2934`（ROCm `10.2.0`）— `DS4_READ_SLICE=1`、`FAST7`、Turbo 2.0 `b6_p4` 与 5K–120K 全量基准

**源码提交**：[`5c7e2934`](https://github.com/zyYuc/project-maya/commit/5c7e2934) · **配方提交**：[`fa16980`](https://github.com/zyYuc/maya-strix-halo-dual-7900xt/commit/fa16980) · **原始数据**：[`bench/showcase-20261229.json`](bench/showcase-20261229.json)、[`bench/read-slice-20261228.json`](bench/read-slice-20261228.json)、[`bench/fast7-speed-20261228.json`](bench/fast7-speed-20261228.json)、[`bench/turbo2-rocm102-20261228.json`](bench/turbo2-rocm102-20261228.json)

#### 自研改动与配置升级
- **上线 `DS4_READ_SLICE=1`（`737e3ca9`）**：单文件连续 EXL3 专家按 1 MiB 切片并发读盘（已向上游提交 [PR #2364](https://github.com/mw00/project-maya/pull/2364)）。
- **上线 `FAST7` 近无损读题子集**：仅保留 7 个安全快开关（`DS4_VEC4_POST`、`DS4_WOA_CONTIG`、`DS4_HC_MIX_FUSED`、`DS4_O_F16_FUSED`、`DS4_LT_F16`、`DS4_Q_F16`、`DS4_SH_F16`），锁关 `DS4_PROMPT_FAST` / `DS4_GATE_GEMM` / `DS4_ATTN_BF16`。
- **上线 Turbo 2.0 均衡档 `b6_p4`**（`MAX_EXPERTS=6, MIN_RANK=2, PROTECT_LAYERS=4,4`）与 `thinking_budget=8192`。
- **移除 `DS4_READ_TP_SHARE`**：双卡锁同步共享冷读反而让 8K 慢 `+1.7%–+3.1%` 且存在覆写隐患。

#### 合并 / 移植的上游 PR（`mw00/project-maya`）
- **PR [#2062](https://github.com/mw00/project-maya/pull/2062)**（`b9ece1dc`）：HIP `topk_merge_kernel` 动态 LDS 大小修复。
- **PR [#2166](https://github.com/mw00/project-maya/pull/2166)**（`4a1df4c6`）：TP2 专家换入每卡 `swap_go` 同步围栏。
- **PR [#2162](https://github.com/mw00/project-maya/pull/2162)**（`3609f295`）：离散 HIP 低 `--reserve-mib` 冷启余量保护（消除冷启自重启）。
- **PR [#2298](https://github.com/mw00/project-maya/pull/2298)**（`a75b5146`）：大槽位预热 `MAYA_DS4_SLOT_PREFAULT=4`。
- **上游 `5337c79d`**（`c5bdb955`）：修复并发请求下实时解码指标串台。

#### 实测速度与质量收益
- **`DS4_READ_SLICE=1`**：2.5K 冷读 **`-5.13%`**、8K 冷读 **`-10.12%`**、8K 暖读 **`-10.58%`**（2,600 词元多序列 `Top-1 = 100.00%`, `Mean KL = 0.000000`）。
- **`FAST7`**：2.5K **`-1.83%`**、8K **`-1.69%`**、20K **`-4.23%`**（`17.97 → 17.21 s`），1,024 词元 **`ΔPPL = +0.053%`, `Mean KL = 0.006284`**（比整包低 `31.7×`）。
- **Turbo 2.0 `b6_p4`**：三域 512 词元加权吐字 **`+12.9%`**（`59.00 → 66.63 tok/s`），4,347 词元 **`ΔPPL = +0.030%`, `Top-1 = 97.40%`, `Mean KL = 0.0040`**（狂飙档 `b3_p2` 达 **`+25.4%`**, `74.00 tok/s`, 中文推理 `+37.8%`）。
- **5K–120K 双口径全量基准**：标准长文 120K 暖态 **`1,724 / 104.5 tok/s`**、60K 冷态吐字 **`107.3 tok/s`**；真实代码库 120K **`1,522 / 85.9 tok/s`**（单轮搬运 32,795 专家 / 107–112 GB）；**50/50（100%）** 五暗号全中。

#### 实测止损
- **上游 PR [#2180](https://github.com/mw00/project-maya/pull/2180)**（思考段放松投机解码，`1f2d7246`）：真 `<think>` 1v1 确认触发（95 窗口、4/254 放宽），但诊断核开销大于放宽收益，三题加权 `-5.69%`（`58.48 → 55.15 tok/s`），未合入。
- **`DS4_CPU_LIGHT_ORDER + PREFETCH`**：逐词一致但全档慢 `+2.0%–+3.6%`，维持关闭。

---

### 2026-12-27 · 版本 `ca3a7dcd`（ROCm `10.2.0`）— 极短追问检查点、双卡并行采样与统一基准对比

**源码提交**：[`ca3a7dcd`](https://github.com/zyYuc/project-maya/commit/ca3a7dcd) · **原始数据**：[`bench/unified-compare-20261227.json`](bench/unified-compare-20261227.json)、[`bench/p1-short-followup-20261226.json`](bench/p1-short-followup-20261226.json)

#### 自研改动
- **上线 `DS4_SHORT_MARK=1`（`a37e7baf`）**：针对 2–7 词元极短追问启用单窗口末词前检查点（已向上游提交 [PR #2365](https://github.com/mw00/project-maya/pull/2365)）。
- **上线 `DS4_MK_SPLIT_SAMPLE=1`（`ca3a7dcd`）**：双卡随机采样（`T=1.0`）下草稿头并行采样。

#### 实测速度与质量收益
- **`DS4_SHORT_MARK=1`**（`n=5` 共 560 对）：2–7 词元追问 `120/120` 全胜（4K 回填 **`-21.85%`**，`KL = 0`）。
- **原版 `70725c61`（ROCm `7.2.4`）vs `ca3a7dcd`（ROCm `10.2.0`）同权重统一基准对比**：
  - `+89` 词元追问耗时：**`951.0 → 578.7 ms`（`-39.15%`，提速 `+64.3%`）**
  - `4K` 冷读：**`402.4 → 454.2 tok/s`（`+12.87%`）**
  - `20K` 冷 / 暖读：**`+15.62%` / `+10.86%`**
  - `60K` 冷 / 暖读：**`+11.20%` / `+9.27%`**（读盘少 `12.7 / 18.8 GB`）
  - `60K` 冷 / 暖吐字：**`+35.74%` / `+36.64%`**（`62.7 → 85.1` / `69.8 → 95.4 tok/s`）

---

### 2026-12-26 · 版本 `e8c07e02` — ROCm `10.2.0` 正式升级与稳定性车 2

**源码提交**：[`e8c07e02`](https://github.com/zyYuc/project-maya/commit/e8c07e02)

#### 核心升级与移植上游 PR
- **运行库由 ROCm `7.2.4` 升至 ROCm `10.2.0`（HIP `7.17` / LLVM `24`）**：零改源码编过，双架构溢出核显著下降（`gfx1100 499→412`、`gfx1151 486→401`）；10 轮 `ABBA` 四档读题 **`-1.75%`**（`5/5` 全胜）、8060S `set-opt` 快 **`+8.0%–+12.0%`**、4,347 词元 PPL **`-0.006%`**。
- **移植 10 项上游稳定性与服务端 PR**：[#2213](https://github.com/mw00/project-maya/pull/2213)（`s_sleep` 常量立即数）、[#2200](https://github.com/mw00/project-maya/pull/2200)（`DraftPolicy` 凸成本与零草稿冷却）、[#1999](https://github.com/mw00/project-maya/pull/1999)（TP2 `ring_n` 对齐）、[#2217](https://github.com/mw00/project-maya/pull/2217)（YOCO 分段 `xfer_put`），以及服务层 [#2098](https://github.com/mw00/project-maya/pull/2098)、[#2112](https://github.com/mw00/project-maya/pull/2112)、[#2143](https://github.com/mw00/project-maya/pull/2143)、[#2148](https://github.com/mw00/project-maya/pull/2148)/[#2109](https://github.com/mw00/project-maya/pull/2109)、[#2155](https://github.com/mw00/project-maya/pull/2155)、[#2164](https://github.com/mw00/project-maya/pull/2164)。

---

### 2026-12-25 · 版本 `1e5bd001` — V2 RDNA3 四件套算子与宿主机功耗定型

**源码提交**：[`1e5bd001`](https://github.com/zyYuc/project-maya/commit/1e5bd001) · **原始数据**：[`bench/cpu-gpu-power-split-20261225.json`](bench/cpu-gpu-power-split-20261225.json)

- **V2 RDNA3 算子四件套**（已向上游提交 [PR #2211](https://github.com/mw00/project-maya/pull/2211)）：`DS4_PREROT_DOWN=1`、`DS4_FUSED_MOE_ACC=1`、`DS4_EXL3_WIN_PREROT=1`、`DS4_LIGHT_BATCH=1` + `SetArgs::eptr`。`ABBA n=5` 实测 60K 读题 **`-5.94%`**（`-2.63 s`, `p=0.0036`）、20K **`-4.60%`**、8K **`-2.62%`**、60K 吐字 **`-14.19%`** 耗时、`PPL -0.060%`。
- **宿主机功耗策略**：`CPU 3.6 GHz + balance_power` + `8060S auto` + `90 W / 88 °C` + 双卡 `-60 mV`，32K 读题白省 **`~20 W`**、活跃推理 CPU 降温 **`8.1 °C`**（`83.9 → 75.8 °C`）、8060S 主频反升 **`+81 MHz`**。

---

### 2026-12-24 · 版本 `be4a3d61` — 离池冷轻专家 CPU 并行分流

**源码提交**：[`be4a3d61`](https://github.com/zyYuc/project-maya/commit/be4a3d61)

- **上线 `DS4_PROMPT_CPU_LIGHT=4`**（已向上游提交 [PR #2204](https://github.com/mw00/project-maya/pull/2204)）：短追问（`56–304` 词元）耗时 **`-23.47%`**（`88/112` 词元提速 **`+51.9%`**）、专家搬运减少 **`-55.78%`**、15 序列多集 `ΔPPL = -0.611%`。

---

### 2026-12-22 – 2026-12-23 · 版本 `cf073d45` → `8b85e3ee` — Zen 5 VBMI2、`SETTLE_POOL` 与稳定性车 1

- **移植上游性能 PR**：[#1901](https://github.com/mw00/project-maya/pull/1901)（Zen 5 `VBMI2`，`K2=5` CPU 核提速 **`+23.7%–+31.0%`**，峰值 `92.01 GB/s`）、[#1936](https://github.com/mw00/project-maya/pull/1936)（`DS4_AR2=2` 省 `315 MB` 内存）；开启 `DS4_SETTLE_POOL=1` 使多话题二轮追问读题 **`+25.19%`**、`CPU lane -73%`、吐字 **`+8.85%`**。
- **移植 11 项上游稳定性修复**：[#1743](https://github.com/mw00/project-maya/pull/1743)、[#1970](https://github.com/mw00/project-maya/pull/1970)、[#2088](https://github.com/mw00/project-maya/pull/2088)、[#2092](https://github.com/mw00/project-maya/pull/2092)–[#2095](https://github.com/mw00/project-maya/pull/2095)、[#2097](https://github.com/mw00/project-maya/pull/2097)、[#2110](https://github.com/mw00/project-maya/pull/2110)、[#2114](https://github.com/mw00/project-maya/pull/2114)、[#2115](https://github.com/mw00/project-maya/pull/2115)。

---

### 2026-12-17 – 2026-12-18 · 基线 `70725c61` → `b0818d51` — RDNA3 WMMA 奠基、Turbo 2.0 与白名单护栏

- 完成 RDNA3 WMMA `gemm_rows`（`1.57×–2.27×`）与 `mv`（`1.10×–1.59×`，适配 RDNA3 WGP 门限 `48/32`）、`K2=6/8` 零 LDS WMMA（核心实现已被上游 [PR #2078](https://github.com/mw00/project-maya/pull/2078) 合入 `v1.2.37`）。
- 完成 Turbo 2.0 与 `--ppl-dump/--ppl-ref` 质量评测仪、修复 TP2 副卡重归一化对称性（`ΔPPL` 降至 `-0.04%`），并新增 `ds4_env_guard.hpp` 防呆白名单。

---

## 向上游提交的 PR 总览（[`mw00/project-maya`](https://github.com/mw00/project-maya)）

| PR | 内容 | 本机实测效果 | 状态 |
|---|---|---|---|
| [#2078](https://github.com/mw00/project-maya/pull/2078) | RDNA3 WMMA 稠密读题核 + `K2=6/8` 零 LDS 路径 | 算子 `1.57×–2.27×` | **已合入 `v1.2.37`** |
| [#2364](https://github.com/mw00/project-maya/pull/2364) | `MAYA_DS4_READ_SLICE`（1 MiB 切片并行读盘） | 8K 读题 `-10.1% / -10.6%`（`KL=0`） | `OPEN / MERGEABLE` |
| [#2365](https://github.com/mw00/project-maya/pull/2365) | `MAYA_DS4_SHORT_MARK`（2–7 词元单窗口检查点） | 4K 回填 `-21.85%`（`KL=0`） | `OPEN / MERGEABLE` |
| [#2211](https://github.com/mw00/project-maya/pull/2211) | HIP RDNA3 `PREROT_DOWN` / `FUSED_MOE_ACC` / `WIN_PREROT` / `SetArgs::eptr` | 60K 读题 `-5.94%`、20K `-4.60%` | `OPEN / CONFLICTING` |
| [#2204](https://github.com/mw00/project-maya/pull/2204) | `MAYA_DS4_PROMPT_CPU_LIGHT`（离池冷轻专家 CPU 分流） | 短追问 `-23.47%` | `OPEN / CONFLICTING` |
| [#2081](https://github.com/mw00/project-maya/pull/2081) | `DS4_ATTN_WIN_MMA`（HIP 解码窗口注意力拆分矩阵核） | 长文解码注意力加速 | `OPEN / CONFLICTING` |
