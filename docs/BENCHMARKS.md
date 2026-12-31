# Full Benchmark Methodology & Raw Data (`showcase-20261229`)

[English](BENCHMARKS.md) | [简体中文](BENCHMARKS_ZH.md) · [Back to README](../README.md) · [Changelog](../CHANGELOG.md)

> Raw JSON data: [`bench/showcase-20261229.json`](../bench/showcase-20261229.json)  
> Re-render all charts: `python3 scripts/render_charts.py`

---

## 1. Test Environment & Unified Parameters

- **Hardware**: FEVM FAEX1 (AMD Ryzen AI Max+ 395 · 128 GB LPDDR5x unified memory · zero Swap/zram) + 2× RX 7900 XT 20 GB (independent OCuLink PCIe 4.0 ×4) + Radeon 8060S (110 GB helper pool) + 1 TB NVMe.
- **Engine / Runtime**: `maya-ds4 @ 5c7e2934` (`ROCm 10.2.0`, with `FAST7`, `DS4_READ_SLICE=1`, `DS4_SHORT_MARK=1`, `DS4_MK_SPLIT_SAMPLE=1`, `MAYA_DS4_SLOT_PREFAULT=4`, `DS4_SETTLE_POOL=1` enabled).
- **Model & Sampling**: `DeepSeek-V4.1-Flash-1214 EXL3-2.5-derisked`, `--max-context 524288`, `--prefill-chunk 16384`, `--dspark on --dspark-conf 0.35`, `thinking off`, `temperature=0 top_p=1 seed=42`. Every long-context pass enforces `cold=1` (**`reused_tokens = 0`**, zero KV cache reuse).
- **Cold vs Warm Definitions**:
  - **Cold**: `sync && echo 3 > /proc/sys/vm/drop_caches` before each length; if live `hipBLASLt` search occurs, cache is cleared and the run is repeated.
  - **Warm**: After the cold pass finishes, wait idle (`20s` standard / `25s` real codebase) so `DS4_SETTLE_IDLE_MS` + `DS4_SETTLE_POOL` promote hot experts into dual 7900 XT VRAM and the 8060S pool, then run a full `cold=1, reused=0` re-read.
- **Profile Protection**: Uses `--profile-readonly` and isolated `lt-picks` copies so production profiles are untouched.
- **Verification**: All **50 long-context runs** achieved **`50/50` (100%)** 5-needle recall with **`reused_nonzero = 0`**.

---

## 2. Dual-Corpus Token Uniqueness

| Length | Target Tokens | Actual Tokens | Standard Corpus `uniq` / `8-gram` | Real Codebase `uniq` / `8-gram` |
|---|---:|---:|---:|---:|
| **5K** | 5,120 | 5,120 | 470 / **0.179** | 1,488 / **0.979** |
| **8K** | 8,192 | 8,192 | 475 / **0.123** | 1,850 / **0.940** |
| **20K** | 20,480 | 20,480 | 501 / **0.068** | 3,517 / **0.977** |
| **60K** | 61,440 | 61,440 | 582 / **0.044** | 5,972 / **0.972** |
| **120K** | 122,880 | 122,880 | 696 / **0.038** | 7,711 / **0.950** |

> `8-gram uniqueness` near `1.0` means highly non-repetitive text that stresses NVMe/PCIe expert streaming; near `0.0` means structured repeating blocks with high expert working-set locality.

---

## 3. Idle `settle` Expert Promotion (`no_turbo` Baseline)

| Corpus | Length | Promoted to VRAM | Promoted to 8060S Pool | Cold → Warm Prefill | Cold → Warm Decode |
|---|---|---:|---:|---:|---:|
| Standard | 5K | +752 | +576 | +19.1% (`580→690`) | +38.8% (`68.7→95.4`) |
| Standard | 8K | +110 | +235 | +7.0% (`889→951`) | +9.1% (`97.0→105.8`) |
| Standard | 20K | +27 | +107 | +0.6% (`1335→1343`) | -2.3% (`106.7→104.2`) |
| Standard | 60K | +25 | +89 | +0.1% (`1712→1713`) | -8.6% (`107.3→98.1`) |
| Standard | 120K | +6 | +72 | +0.6% (`1713→1724`) | +1.2% (`103.2→104.5`) |
| Real Code | 5K | +731 | +370 | +17.1% (`556→651`) | +45.2% (`60.7→88.1`) |
| Real Code | 8K | +94 | +206 | +10.0% (`788→867`) | +12.3% (`78.0→87.6`) |
| Real Code | 20K | +46 | +126 | +1.6% (`1040→1056`) | +13.1% (`87.4→98.9`) |
| Real Code | 60K | +24 | +95 | -5.3% (`1488→1410`) | +0.9% (`77.0→77.7`) |
| Real Code | 120K | +40 | +90 | +1.2% (`1504→1522`) | +1.9% (`84.3→85.9`) |

---

## 4. Quality Evaluation Methodology (`DS4_PPL_STEP=1`)

- **Corpus**: 4-domain mixed validation set (**4,347 tokens**, `--dspark off`, `DS4_DSPARK_SAMPLE=0`).
- **Baseline**: `no_turbo` exports full-vocab log-probs via `--ppl-dump`; the other 3 modes evaluate `ΔPPL%`, `Top-1` agreement, and `Mean KL` via `--ppl-ref` on the same ROCm `10.2.0` binary.
- **Mode Flags**:
  - `no_turbo`: all `DS4_HELPER_SKIP_* = 0`
  - `turbo1_fast`: `DS4_HELPER_SKIP_W=0.12`, `MIN_RANK=3`, `MAX_EXPERTS=0`, `PROTECT_LAYERS=0`
  - `turbo2_b6_p4`: `W=0`, `MAX_EXPERTS=6`, `MIN_RANK=2`, `PROTECT_LAYERS=4,4`
  - `turbo2_b3_p2`: `W=0`, `MAX_EXPERTS=3`, `MIN_RANK=2`, `PROTECT_LAYERS=2,2`

---

## 5. Phase B: Full Raw Long-Context Numbers Across All 4 Turbo Modes

Format: `Prefill tok/s / Decode tok/s (NVMe Read GB)` — all runs scored **5/5** needles.

| Mode | Corpus | 5K | 8K | 20K | 60K | 120K |
|---|---|---:|---:|---:|---:|---:|
| `no_turbo` (w/ settle) | Standard | 690 / 95.4 (18.9G) | 951 / 105.8 (18.5G) | 1,343 / 104.2 (24.7G) | 1,713 / 98.1 (35.9G) | **1,724 / 104.5 (35.0G)** |
| `turbo1_fast` (back-to-back) | Standard | 670 / 91.5 (20.0G) | 872 / 102.4 (21.9G) | 1,271 / 96.0 (29.2G) | 1,671 / 100.8 (47.0G) | 1,698 / 103.2 (61.3G) |
| `turbo2_b6_p4` (back-to-back) | Standard | 605 / 87.3 (21.0G) | 844 / 92.1 (23.7G) | 1,260 / 95.2 (28.2G) | 1,667 / 94.8 (43.1G) | 1,691 / 94.3 (59.7G) |
| `turbo2_b3_p2` (back-to-back) | Standard | 662 / 97.2 (19.6G) | 891 / 99.1 (21.5G) | 1,277 / 103.6 (28.7G) | 1,675 / 104.9 (44.4G) | 1,703 / 103.9 (50.1G) |
| `no_turbo` (w/ settle) | Real Code | 651 / 88.1 (20.8G) | 867 / 87.6 (23.1G) | 1,056 / 98.9 (36.2G) | 1,410 / 77.7 (70.8G) | **1,522 / 85.9 (107.1G)** |
| `turbo1_fast` (back-to-back) | Real Code | 556 / 60.5 (29.0G) | 753 / 70.4 (29.4G) | 1,004 / 87.1 (43.0G) | 1,465 / 70.8 (74.8G) | 1,499 / 79.7 (116.2G) |
| `turbo2_b6_p4` (back-to-back) | Real Code | 549 / 63.2 (29.5G) | 739 / 67.6 (30.7G) | 991 / 79.7 (44.5G) | 1,460 / 68.4 (74.2G) | 1,491 / 79.6 (116.5G) |
| `turbo2_b3_p2` (back-to-back) | Real Code | 565 / 67.5 (27.2G) | 754 / 75.9 (29.1G) | 987 / 82.7 (42.8G) | 1,479 / 81.3 (72.2G) | 1,497 / 86.5 (116.7G) |

**Why did `turbo2_b6_p4` read slightly slower than `no_turbo` at 120K in Phase B?**
Two measured physical reasons: (1) `no_turbo` waited 20–25s between runs for idle `settle` to pre-fill VRAM with the active corpus's hot experts (`35.0 GB` disk read), whereas Phase B switched immediately from Real Code 120K into Standard 120K (`50–61 GB` disk read); (2) immediately after a huge prefill, VRAM already holds the active hot set (`CPU lane = 0.0%`), so Turbo shines most on daily chat, coding, and topic-switching workloads (`+12.9%` for `b6_p4`, `+25.4%` for `b3_p2`, up to **`+37.8%`** on `zh_reason`).
