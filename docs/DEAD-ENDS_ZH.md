# 本机实测无增益方向记录（适用边界说明）

[English](DEAD-ENDS.md) | [简体中文](DEAD-ENDS_ZH.md) · [返回中文主页](../README_ZH.md) · [更新日志](../CHANGELOG_ZH.md)

> **适用范围**：以下记录仅反映本机硬件与权重组合（FEVM FAEX1 · Ryzen AI Max+ 395 / 128 GB LPDDR5x + 2 × RX 7900 XT 20 GB OCuLink PCIe 4.0 ×4 + Radeon 8060S 110 GB 辅助池，`DeepSeek-V4.1-Flash-1214 EXL3-2.5`）下的实测结果，不代表上游 PR（如 `#1510`、`#2180` 等）或官方开关在其他显卡、PCIe 拓扑、量化精度或模型下无效。硬件结构相近的部署可据此减少重复测试。

## 一、底层解码、通信与页缓存

| 方向 | 本机实测表现与适用边界 |
|---|---|
| 每轮重选核显池 / 改页缓存保留策略 | 离线模拟：真实对话总读盘约 `-6%`，本机收益低于改动复杂度 |
| EXL3 版 `DS4_HELPER_RECENT` | 离线模拟：本机读盘反而增加 **`+3%` 至 `+78%`** |
| 重写 `exl3.cu` 基础解码反量化核（`Perm=true`/`vgpr=96`/`NT2=1`/`HELPER_PF=2`） | 本机未观察到稳定净提速 |
| `hipGraph` | 本机异构 TP2 + 辅助池调度下无明显收益 |
| `DS4_AR_P2P=1` | 双卡经独立 OCuLink 直连主板、无 PCIe Switch，未能发挥 P2P 优势 |
| 2 层 NVMe 前瞻（`DS4_RA_NEXT`） | 跨层猜测预读在本机工作负载下命中率不足，无净收益 |
| `DS4_DRAFT_COST=1` | 本机未见收益 |
| `mw00#1510`（`DS4_SMCOPY_IN`） | 本机 RX 7900 XT 具备 8 个异步引擎，未出现大搬运堵队列现象（仅省 `0–25 µs`，小块慢 `1–3 µs`）；在其他异步队列较少的显卡上可能仍有价值 |
| `STRATA_SH_STREAM=1` | 不适用于当前运行架构 |

## 二、Prefill、搬运与算子微调

| 方向 | 本机实测表现与适用边界 |
|---|---|
| `DS4_READ_TP_SHARE`（双卡锁同步共享冷读） | 本机锁同步使 8K 读题增加 **`+1.7% ~ +3.1%`** 且易覆写槽位，已在实验仓移除 |
| `DS4_CPU_LIGHT_ORDER + PREFETCH` | 1v1 逐词一致，但全档位慢 **`+2.0% ~ +3.6%`**，保持默认 `0` |
| `winmma-finfold` / `exl3-warm-after` / `dynamic-route-prior` / `wmma-win-experts (T=16)` | 早期微基准或端到端未见净增益 |
| Season 4 全部 6 项（`K2=10 mv`、`hc_msn`、`prefill-g2`、`lt-cache`、`recon-lds`、`NT2=0`） | 本机 6/6 未超基线（如 `prefill-g2` `-11.1% ~ -33.8%`，`recon-lds` `-3.5% ~ -15.2%`） |
| Season 6 全部 4 项（`SAMPLER_FAST`、`PAR_HEAD`、`WMMA_COMPACT`、`FUSE_AR_LATE_POST`、`RECON_XOR`） | 本机端到端 ABBA / 60K 1v1 无显著净收益 |
| `DS4_STAGE_PACK_HALF=1/2` | `=2` 慢近 **2×**，`=1` 慢 **`+9.1%`** |
| `DS4_READERS=16` | 在本机 1 TB NVMe 上比默认 8 线程慢 **`+10.0%`** |
| `DS4_LIGHT_F16=1`（叠 `cpu4`） | 本机慢 **`+5.3%`** |
| `DS4_PREFETCH_LAYER=1` | 本机慢 **`+1.6%`** |
| `exp/helper-cold`（`hc16` / `cpu4_hc16`） | 本机分别慢 **`+35.4%`** / **`+6.6%`** |
| `DS4_EXL3_GU_X16` / `DS4_EXL3_GU_SPLIT` | 前者寄存器压力上升；后者在本机测试中贪心一致性仅 `11–35/128` |
| `mw00#2180`（思考段带护栏放松投机解码） | 本机真 `<think>` 1v1 确认触发（`think_wins=95, relaxed=4/254`），当前模型与采样下诊断核开销略大于放宽收益（3 题加权 **`-5.69%`**，`58.48 → 55.15 tok/s`），暂未启用 |
| `17/18/24/33/34` 词元提前分块 | `n=5` 实测 `0/100` 胜率（4K `+63.5%`、32K `+115.5%` 耗时增加） |
| `DS4_HIT_PIPE`（`archive/hit-pipe-20261231 @ 009fcb11`，Prefill 命中驱动异步专家暂存流水线） | 双卡实证激活且无搜索干扰，但同二进制 1v1 实测 5 档读题总计仅 `-1.02%`（512/1536 短追问反慢 **`+4.70%`**，8K/20K/60K 仅 `-1.67%`），3 域吐字因浮点累加序变化导致分叉倒退 **`-4.79%`**，已止损归档 |
| `DS4_SLAB_AR2`（TP2 副流注意力分片求和重叠） | 源码核查证实 `ar2_kernel` 存在 64 块自旋等待，且两卡按各自剩余显存独立选片宽，直接放宽 `nm > 2` 存在 GPU 抢占死锁风险，未合入 |
| `DS4_FUSE_AR_POST=1`（ROCm 10.2.0 复测） | 现役 ROCm 10.2.0 叠加 `DS4_LATE_POST=1` 下 1v1 加权 Decode `-0.95%`，保持默认关闭 |

## 三、参数与精度边界参考

| 参数 / 开关 | 本机实测表现与适用边界 |
|---|---|
| `--dspark-conf 0.25` / `MAYA_DS4_DSPARK_CUM=0.25` | 贪心测试更快，但 **`T=1.0` 随机采样下 `verify_ms/round` 增加 `+6.54%`**，本机选用 `0.35` |
| `DS4_LANE_SPIN_US=200` | 本机能效与吞吐均下降，保持 `0` |
| `DS4_DSPARK_CHAIN=1` | 本机实测未见增益 |
| **`DS4_PROMPT_FAST=1` 整包** | 本机实测 **`ΔPPL = +1.766%`, `KL = 0.199185`**（分布偏移偏大）；希望兼顾读题速度与高保真时，建议改用 [`config/server.template.json`](../config/server.template.json) 中的 **`FAST7`** 子集（`ΔPPL = +0.053%`, `KL = 0.006284`） |
| `MAYA_DS4_PROMPT_LIGHT=96/128` | 在本机 LPDDR5x 229 GB/s 共享内存带宽下，不如 `64` 均衡 |
| Radeon 8060S `profile_peak` | 本机功耗与温度升至 **`89.4W / 81°C`** 而总收益仅增 **`0.7%`**，保持 `auto` 更安静省电 |
