# Tested Directions with No Net Gain (Scope & Hardware Boundaries)

[English](DEAD-ENDS.md) | [简体中文](DEAD-ENDS_ZH.md) · [Back to README](../README.md) · [Changelog](../CHANGELOG.md)

> **Scope**: Every entry below reflects measurements on this exact rig (**FEVM FAEX1 · Ryzen AI Max+ 395 / 128 GB LPDDR5x + 2× RX 7900 XT 20 GB via OCuLink PCIe 4.0 ×4 + Radeon 8060S 110 GB helper pool**, running `DeepSeek-V4.1-Flash-1214 EXL3-2.5`). It does **not** mean upstream PRs (such as `#1510` or `#2180`) or official knobs lack value on different GPUs, PCIe switches, or quantizations.

## 1. Decode Kernels, Communication & Page Cache

| Direction | Observed Result & Boundary on This Rig |
|---|---|
| Per-turn iGPU pool re-selection / page-cache retention tweaks | Offline replay showed only `~-6%` total disk reads — below engineering complexity threshold |
| EXL3 `DS4_HELPER_RECENT` | Offline simulation increased NVMe disk reads by **`+3%` to `+78%`** |
| Rewriting base `exl3.cu` decode dequant (`Perm=true` / `vgpr=96` / `NT2=1` / `HELPER_PF=2`) | No stable net speedup on RDNA3 `gfx1100` |
| `hipGraph` | Negative net gain (`50.25 vs 53.54 tok/s`) under dynamic TP2 + helper dispatch |
| `DS4_AR_P2P=1` | Both 7900 XTs attach via separate OCuLink PCIe 4.0 ×4 root ports (no PCIe switch); flat (`41.73 vs 41.69 ms/step`) |
| 2-layer NVMe speculative readahead (`DS4_RA_NEXT`) | Insufficient hit rate; archived without gain |
| `DS4_DRAFT_COST=1` | No measurable gain on this offload HIP setup |
| Upstream `mw00#1510` (`DS4_SMCOPY_IN`) | RX 7900 XT has 8 async engines and showed no copy-queue stall (`0–25 µs` delta) |
| CPU-splitting 8060S decode work (`archive/s2-cpu-split`) | Shared 229 GB/s LPDDR5x bus + APU power cap caused **`-26%` to `-76%`** slowdown |

## 2. Prefill, Expert Staging & Kernel Micro-Experiments

| Direction | Observed Result & Boundary on This Rig |
|---|---|
| **`DS4_HIT_PIPE`** (`archive/hit-pipe-20261231 @ 009fcb11`) | Hit-driven async expert staging with early `run_vram` launch. Activated cleanly on both GPUs (`lt_searched=false`), but 5-length prefill gained only **`-1.02%`** (`512/1536` follow-ups regressed **`+4.70%`**, `8K/20K/60K` `-1.67%`) and 3-domain decode regressed **`-4.79%`** due to FP32 reduction-order divergence |
| **`DS4_SLAB_AR2`** (`exp/slab-ar2-20261231 @ 2d362866`) | Static audit confirmed `ar2_kernel` uses up to 64 spinning blocks with asymmetric stream priorities and independent per-GPU slab widths, risking GPU preemption deadlock |
| **`DS4_FUSE_AR_POST=1`** (re-tested on ROCm `10.2.0`) | Measured **`-0.95%`** weighted decode (`44.43 → 44.01 tok/s`) alongside `DS4_LATE_POST=1`; kept off |
| `DS4_READ_TP_SHARE` (cross-GPU locked cold read sharing) | Slowed 8K prefill by **`+1.7%` to `+3.1%`** and risked slot overwrite; removed |
| `DS4_CPU_LIGHT_ORDER + PREFETCH` | Exact token match, but **`+2.0%` to `+3.6%`** slower across all lengths |
| Season 4 (6/6: `K2=10 mv`, `hc_msn`, `prefill-g2`, `lt-cache`, `recon-lds`, `NT2=0`) | 6/6 failed to beat baseline (`prefill-g2` `-11.1%` to `-33.8%`, `recon-lds` `-3.5%` to `-15.2%`) |
| Season 6 (4/4: `SAMPLER_FAST`, `PAR_HEAD`, `WMMA_COMPACT`, `FUSE_AR_LATE_POST`, `RECON_XOR`) | No significant net gain in end-to-end ABBA / 60K 1v1 |
| `DS4_STAGE_PACK_HALF=1/2` / `DS4_READERS=16` / `DS4_LIGHT_F16=1` / `DS4_PREFETCH_LAYER=1` / `exp/helper-cold` | All slower (`+1.6%` up to `~2×`) on this 1 TB NVMe + UMA setup |
| `DS4_EXL3_GU_X16` / `DS4_EXL3_GU_SPLIT` | Higher VGPR pressure / broke greedy parity (`11–35/128`) |
| Upstream `mw00#2180` (relaxed speculative decoding in `<think>`) | Activated (`95` think windows, `4/254` relaxed), but diagnostic kernel overhead caused **`-5.69%`** weighted decode (`58.48 → 55.15 tok/s`) |
| Early chunking at `17/18/24/33/34` tokens | `0/100` wins (`+63.5%` at 4K, `+115.5%` at 32K) |

## 3. Parameters & Quality Guardrails

| Parameter / Knob | Observed Result & Boundary on This Rig |
|---|---|
| `--dspark-conf 0.25` / `MAYA_DS4_DSPARK_CUM=0.25` | Faster in greedy tests, but under `T=1.0` stochastic sampling increased `verify_ms/round` by **`+6.54%`**; kept `0.35` |
| `DS4_LANE_SPIN_US=200` / `DS4_DSPARK_CHAIN=1` | Worse efficiency and throughput; kept `0` |
| **Full `DS4_PROMPT_FAST=1` bundle** | Measured **`ΔPPL = +1.766%`, `Mean KL = 0.199185`**; use the curated **`FAST7`** subset in [`config/server.template.json`](../config/server.template.json) instead (`ΔPPL = +0.053%`, `KL = 0.006284`) |
| `MAYA_DS4_PROMPT_LIGHT=96/128` | Saturated the 229 GB/s LPDDR5x bus; `64` is optimal |
| Radeon 8060S `profile_peak` | Spiked power/thermals to **`89.4 W / 81 °C`** for only **`0.7%`** gain; `auto` is quieter and cleaner |
