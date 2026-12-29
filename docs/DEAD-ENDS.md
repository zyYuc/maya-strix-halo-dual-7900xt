# 已实证无收益 / 已淘汰方向避坑清单

以下方向均在 **FEVM FAEX1（Ryzen AI Max+ 395 / 128 GB LPDDR5x）+ 2 × RX 7900 XT 20 GB（OCuLink PCIe 4.0 ×4）+ Radeon 8060S（110 GB 辅助池）** 运行 `DeepSeek-V4.1-Flash-1214 EXL3-2.5` 上实测验证过。如果你的硬件结构相似，可以直接避开这些坑。

## 一、底层解码、通信与页缓存

| 方向 | 实测结果与淘汰原因 |
|---|---|
| 每轮重选核显池 / 改页缓存保留策略 | 离线模拟：真实对话总读盘仅约 `-6%`，收益远低于重构风险 |
| EXL3 版 `DS4_HELPER_RECENT` | 离线模拟：读盘反而增加 **`+3%` 至 `+78%`** |
| 重写 `exl3.cu` 基础解码反量化核（`Perm=true`/`vgpr=96`/`NT2=1`/`HELPER_PF=2`） | 无稳定净提速 |
| `hipGraph` | 异构 TP2 + 辅助池调度下无收益 |
| `DS4_AR_P2P=1` | 双卡独立 OCuLink 直连主板，无 PCIe Switch 支撑 P2P 优势 |
| 2 层 NVMe 前瞻（`DS4_RA_NEXT`） | 跨层猜测预读命中率不足，实测无收益 |
| `DS4_DRAFT_COST=1` | 无收益 |
| `mw00#1510`（`DS4_SMCOPY_IN`） | RX 7900 XT 具备 8 个异步引擎，未出现大搬运堵队列问题（仅省 `0–25 µs`，小块反慢 `1–3 µs`） |
| `STRATA_SH_STREAM=1` | 不适用于当前架构，无收益 |

## 二、Prefill、搬运与算子微调

| 方向 | 实测结果与淘汰原因 |
|---|---|
| `DS4_READ_TP_SHARE`（双卡锁同步共享冷读） | 锁同步反而拖慢 8K 读题 **`+1.7% ~ +3.1%`**，且易覆写槽位，已移除 |
| `DS4_CPU_LIGHT_ORDER + PREFETCH` | 1v1 逐词一致，但全档位慢 **`+2.0% ~ +3.6%`**，保持默认 `0` |
| `winmma-finfold` / `exl3-warm-after` / `dynamic-route-prior` / `wmma-win-experts (T=16)` | 早期微基准或端到端无收益 |
| Season 4 全部 6 项（`K2=10 mv`、`hc_msn`、`prefill-g2`、`lt-cache`、`recon-lds`、`NT2=0`） | 6/6 性能未赢基线（如 `prefill-g2` `-11.1% ~ -33.8%`，`recon-lds` `-3.5% ~ -15.2%`） |
| Season 6 全部 4 项（`SAMPLER_FAST`、`PAR_HEAD`、`WMMA_COMPACT`、`FUSE_AR_LATE_POST`、`RECON_XOR`） | 端到端 ABBA / 60K 1v1 无显著净收益 |
| `DS4_STAGE_PACK_HALF=1/2` | `=2` 慢近 **2×**，`=1` 慢 **`+9.1%`** |
| `DS4_READERS=16` | 比默认 8 线程慢 **`+10.0%`** |
| `DS4_LIGHT_F16=1`（叠 `cpu4`） | 慢 **`+5.3%`** |
| `DS4_PREFETCH_LAYER=1` | 慢 **`+1.6%`** |
| `exp/helper-cold`（`hc16` / `cpu4_hc16`） | 分别慢 **`+35.4%`** / **`+6.6%`** |
| `DS4_EXL3_GU_X16` / `DS4_EXL3_GU_SPLIT` | 前者寄存器压力反涨；后者破坏贪心一致性（仅 `11–35/128`） |
| `mw00#2180`（思考段带护栏放松投机解码） | 真 `<think>` 1v1 确认触发（`think_wins=95, relaxed=4/254`），但诊断核开销大于收益，3 题加权均速 **`-5.69%`**（`58.48 → 55.15 tok/s`） |
| `17/18/24/33/34` 词元提前分块 | `n=5` 实测 `0/100` 胜率（4K `+63.5%`、32K `+115.5%` 耗时暴涨） |

## 三、参数与质量禁区

| 参数 / 开关 | 实测结果与禁用原因 |
|---|---|
| `--dspark-conf 0.25` / `MAYA_DS4_DSPARK_CUM=0.25` | 贪心测试看着快，但 **`T=1.0` 随机采样下把 `verify_ms/round` 拉长 `+6.54%`**，建议保留 `0.35` |
| `DS4_LANE_SPIN_US=200` | 反而降低整体能效与吞吐，保持 `0` |
| `DS4_DSPARK_CHAIN=1` | 实测倒退 |
| **`DS4_PROMPT_FAST=1` 整包** | **`ΔPPL = +1.766%`, `KL = 0.199185`**，明显损质量！请改用本仓 [`config/server.template.json`](../config/server.template.json) 中的无损快子集 **`FAST7`**（锁关 `DS4_PROMPT_FAST`/`DS4_GATE_GEMM`/`DS4_ATTN_BF16=0`，`KL` 低 **31.7×**） |
| `MAYA_DS4_PROMPT_LIGHT=96/128` | 撞上 LPDDR5x 229 GB/s 共享内存带宽墙，不如 `64` |
| Radeon 8060S `profile_peak` | 暴烧 **`89.4W / 81°C`** 仅换 **`0.7%`** 总收益，保持 `auto` 即可 |
