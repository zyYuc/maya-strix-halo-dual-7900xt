# Changelog

[English](CHANGELOG.md) | [简体中文](CHANGELOG_ZH.md) · [Back to README](README.md) · [Benchmarks](docs/BENCHMARKS.md) · [Scope & Dead-Ends](docs/DEAD-ENDS.md)

All notable engine updates, configuration changes, merged/ported upstream PRs, and verified benchmark gains for the **FEVM FAEX1 (Ryzen AI Max+ 395 / 128 GB LPDDR5x) + Dual RX 7900 XT 20 GB (OCuLink) + Radeon 8060S (110 GB Helper Pool)** recipe are documented here.

- **Engine fork**: [`zyYuc/project-maya@strix-halo-xt`](https://github.com/zyYuc/project-maya/tree/strix-halo-xt) (branched from upstream [`mw00/project-maya`](https://github.com/mw00/project-maya) `v1.2.21 @ 70725c61`)
- **Methodology**: Every speedup figure below comes from on-device benchmarks with `DeepSeek-V4.1-Flash-1214 EXL3-2.5-derisked` under matched weights, read-only expert profiles, and verified `lt_searched=false` (zero live hipBLASLt search noise). Experiments that failed to beat the baseline or introduced safety/quality regressions are explicitly listed as **Stop-Loss**.

---

## Release Summary (Timeline)

| Date | Build / Tag | ROCm | Key Highlights & Ported Upstream PRs | Verified Speed & Quality Gains |
|---|---|---|---|---|
| **2026-12-31** | [`e2242689`](https://github.com/zyYuc/project-maya/commit/e2242689) | `10.2.0` | **`DS4_CHUNK_ALIAS=1`** + Upstream PR [#2414](https://github.com/mw00/project-maya/pull/2414) + 6 stability ports ([#2150](https://github.com/mw00/project-maya/pull/2150), [#2142](https://github.com/mw00/project-maya/pull/2142), [#2157](https://github.com/mw00/project-maya/pull/2157), [#2344](https://github.com/mw00/project-maya/pull/2344), `stop→cut`, Anthropic tool check) | **`632 MiB/GPU`** VRAM saved (borrow slots `17→14`), 8K/20K/60K cold prefill **`-2.80%`** (`-8.20%` at 8K, `3/3` exact token match); PR `#2414` lossless decode **`+0.62%`**, short prefill **`-5.98%`** |
| **2026-12-29** | [`5c7e2934`](https://github.com/zyYuc/project-maya/commit/5c7e2934) | `10.2.0` | **`DS4_READ_SLICE=1`** + **`FAST7`** + **Turbo 2.0 `b6_p4`** + Upstream [#2062](https://github.com/mw00/project-maya/pull/2062), [#2166](https://github.com/mw00/project-maya/pull/2166), [#2162](https://github.com/mw00/project-maya/pull/2162), [#2298](https://github.com/mw00/project-maya/pull/2298), `5337c79d` | `DS4_READ_SLICE`: 8K prefill **`-10.1% / -10.6%`** (`KL=0`); `FAST7`: 20K **`-4.23%`** (`KL 0.0063`); Turbo 2.0 `b6_p4`: **`+12.9%`** decode (`KL 0.0040`, `ΔPPL +0.030%`); 120K warm **`1,724 / 104.5 tok/s`** |
| **2026-12-27** | [`ca3a7dcd`](https://github.com/zyYuc/project-maya/commit/ca3a7dcd) | `10.2.0` | **`DS4_SHORT_MARK=1`** + **`DS4_MK_SPLIT_SAMPLE=1`** + Unified stock-vs-tuned benchmark | vs stock `70725c61`: `+89` follow-up **`-39.2%`** latency, 20K prefill **`+15.6%`**, 60K prefill **`+11.2%`** (`-12.7 GB` disk), 60K decode **`+35.7% / +36.6%`** |
| **2026-12-26** | [`e8c07e02`](https://github.com/zyYuc/project-maya/commit/e8c07e02) / [`a37e7baf`](https://github.com/zyYuc/project-maya/commit/a37e7baf) | `10.2.0` | **ROCm `7.2.4 → 10.2.0` upgrade** + 10 upstream stability/serve ports ([#2213](https://github.com/mw00/project-maya/pull/2213), [#2200](https://github.com/mw00/project-maya/pull/2200), [#1999](https://github.com/mw00/project-maya/pull/1999), [#2217](https://github.com/mw00/project-maya/pull/2217), [#2098](https://github.com/mw00/project-maya/pull/2098), [#2112](https://github.com/mw00/project-maya/pull/2112), [#2143](https://github.com/mw00/project-maya/pull/2143), [#2148](https://github.com/mw00/project-maya/pull/2148), [#2155](https://github.com/mw00/project-maya/pull/2155), [#2164](https://github.com/mw00/project-maya/pull/2164)) | ROCm 10.2.0: 4-tier prefill **`-1.75%`** (`5/5` pairs), `PPL -0.006%`; `DS4_SHORT_MARK=1`: 2–7 tok restore **`-21.85%`** (`KL=0`) |
| **2026-12-25** | [`1e5bd001`](https://github.com/zyYuc/project-maya/commit/1e5bd001) | `7.2.4` | **V2 RDNA3 EXL3 Kernels** (`PREROT_DOWN` + `FUSED_MOE_ACC` + `WIN_PREROT` + `LIGHT_BATCH`) + Host `CPU 3.6 GHz + balance_power` | ABBA `n=5`: 60K prefill **`-5.94%`** (`p=0.0036`), 20K **`-4.60%`**, 8K **`-2.62%`**, `PPL -0.060%`; host policy saves **`~20 W`**, cools CPU **`-8.1 °C`**, boosts 8060S **`+81 MHz`** |
| **2026-12-24** | [`be4a3d61`](https://github.com/zyYuc/project-maya/commit/be4a3d61) | `7.2.4` | **`DS4_PROMPT_CPU_LIGHT=4`** (off-pool light prompt experts on Zen 5 AVX-512) | ABBA `n=5`: 56–304 tok follow-ups **`-23.47%`** (`88/112` tok **`+51.9%`**), expert transfers **`-55.78%`**, multi-seq `ΔPPL -0.611%` |
| **2026-12-23** | [`8b85e3ee`](https://github.com/zyYuc/project-maya/commit/8b85e3ee) | `7.2.4` | **Stability Train** (11 upstream fixes: [#1743](https://github.com/mw00/project-maya/pull/1743), [#1970](https://github.com/mw00/project-maya/pull/1970), [#2088](https://github.com/mw00/project-maya/pull/2088), [#2092](https://github.com/mw00/project-maya/pull/2092)–[#2095](https://github.com/mw00/project-maya/pull/2095), [#2097](https://github.com/mw00/project-maya/pull/2097), [#2110](https://github.com/mw00/project-maya/pull/2110), [#2114](https://github.com/mw00/project-maya/pull/2114), [#2115](https://github.com/mw00/project-maya/pull/2115)) | Hardened server recovery, PDF/Office bounds, Engram bounds, `KillMode=mixed`; blocked lossy full `DS4_PROMPT_FAST=1` (`KL 0.199`) |
| **2026-12-22** | [`cf073d45`](https://github.com/zyYuc/project-maya/commit/cf073d45) | `7.2.4` | Upstream [#1901](https://github.com/mw00/project-maya/pull/1901) (Zen 5 AVX-512 VBMI2), [#1936](https://github.com/mw00/project-maya/pull/1936) (`DS4_AR2=2` half buffer), **`DS4_SETTLE_POOL=1`** | Zen 5 `K2=5` CPU kernel **`+23.7%–+31.0%`** (92 GB/s); `DS4_AR2=2` saves `315 MB` RAM; `SETTLE_POOL` 2nd-turn prefill **`+25.19%`**, `CPU lane -73%`, decode **`+8.85%`** |
| **2026-12-18** | [`b0818d51`](https://github.com/zyYuc/project-maya/commit/b0818d51) / [`2343d30e`](https://github.com/zyYuc/project-maya/commit/2343d30e) | `7.2.4` | **RDNA3 WMMA `gemm_rows` & `mv`**, `K2=6/8` zero-LDS WMMA, `EXL3_MIX_SPEC=1`, `--ppl-ref`, Turbo 2.0, `ds4_env_guard.hpp` | `gemm_rows` WMMA **`1.57×–2.27×`**, `mv` WMMA **`1.10×–1.59×`**; Turbo 2.0 TP2 symmetry fix lowered `ΔPPL` to **`-0.04%`**; merged upstream in [#2078](https://github.com/mw00/project-maya/pull/2078) (`v1.2.37`) |
| **2026-12-17** | [`70725c61`](https://github.com/zyYuc/project-maya/commit/70725c61) | `7.2.4` | **Baseline anchor (`lab-base-70725c61`)** from `mw00/project-maya v1.2.21` | Reference stock performance: `+89` follow-up `951 ms`, 20K cold `963 tok/s`, 60K cold `1,344 tok/s`, 60K cold decode `62.7 tok/s` |

---

## Detailed Release Notes

### 2026-12-31 · Build `e2242689` (ROCm `10.2.0`) — `DS4_CHUNK_ALIAS=1`, Upstream PR `#2414`, and 6 Stability Ports

**Engine commit**: [`e2242689`](https://github.com/zyYuc/project-maya/commit/e2242689) · **Recipe commit**: [`379df1a`](https://github.com/zyYuc/maya-strix-halo-dual-7900xt/commit/379df1a) · **Raw data**: [`bench/chunk-alias-pr2414-20261231.json`](bench/chunk-alias-pr2414-20261231.json)

#### What Changed (Original Engineering)
- **Added lossless chunk scratch aliasing (`DS4_CHUNK_ALIAS=1`)**: Time-shares non-overlapping per-token temporary buffers across 4 disjoint forward-pass stages (`entry` → `attention` → `shared` → `routed`), while keeping persistent tensors (including Engram lookup buffer `eg_rows` under `DS4_EG_LATE=1`) strictly dedicated.
- Verified with standalone C++20 boundary tests (`ds4_chunk_alias_test`) and full `ds4_env_guard` whitelist validation.

#### Merged / Ported Upstream PRs (`mw00/project-maya`)
- **PR [#2414](https://github.com/mw00/project-maya/pull/2414)** (`39ae62db`): Fixes single-group TP2 background expert swap pacing regression introduced by `#2166` (avoids waiting on `idle_ev` for the next decode round when `groups.size() == 1`).
- **PR [#2150](https://github.com/mw00/project-maya/pull/2150)** (`73b5c3af`): Strict `tensors.txt` parsing and file-index/offset bounds validation (`Pack::read_at` / `Pack::at`).
- **PR [#2142](https://github.com/mw00/project-maya/pull/2142)** (`11ad2e85`): Snapshot slot `.bin`/`.meta` overflow and token-sequence consistency validation (`ds4_slot_check.hpp`).
- **PR [#2157](https://github.com/mw00/project-maya/pull/2157)** (`307dd3ef`): Engram binary header dimension/layer bounds validation (`ds4_engram_check.hpp`).
- **PR [#2344](https://github.com/mw00/project-maya/pull/2344)**: Cross-process `flock` serialization for PCIe lane calibration file writes (`ds4_os.hpp`, verified 64/64 concurrent writes preserved vs 32/64 lost before).
- **Upstream `0a482c85` + `2f651f06`**: Renames hard engine abort from `stop()` to `cut()` in `serve/server.py` to preserve graceful shutdown semantics.
- **Upstream `fbff62e5`**: Validates Anthropic `tools` entries in `serve/frontend.py` and replaces `assert` with `ValueError` in `serve/ds41_encoding.py`.

#### Verified Speed & Quality Gains
- **`DS4_CHUNK_ALIAS=1`** (same-binary 1v1 cold prefill, `--drop-caches`, `lt_searched=false`):
  - **VRAM saved**: **`632.132 MiB / GPU`** at `C=16384`, reducing prompt VRAM borrowing from **`17 → 14` slots/layer** (`+120` resident expert slots kept in VRAM per GPU).
  - **Real codebase cold prefill (3/3 wins)**: 8K **`-8.20%`**, 20K **`-0.58%`**, 60K **`-2.35%`** — total **`-2.80%`** (`-2.09 s`), **`-3.86 GiB`** less NVMe disk reads, and **`184–304 ms`** faster VRAM handback.
  - **Quality**: **`3/3` exact token match (`first_diff = -1`)**.
- **PR `#2414` + 6 stability ports** (`714462af` vs `5c7e2934`, lossless 3-domain × 512 tok `T=0`):
  - Weighted decode **`+0.62%`** (`43.93 → 44.20 tok/s`), short prompt prefill **`-5.98%`** (`4,835.7 → 4,546.7 ms`, 3/3 wins), Linux `serve` tests **`257/257 PASS`**.

#### Tested & Stopped (Not Merged)
- **`DS4_HIT_PIPE` (`archive/hit-pipe-20261231 @ 009fcb11`)**: Hit-driven async expert staging pipeline with early `run_vram` launch. Passed independent code & TSan review and activated cleanly on both 7900 XTs, but same-binary 1v1 measured only `-1.02%` total prefill across 5 lengths (512/1536 follow-ups regressed `+4.70%`; 8K/20K/60K `-1.67%`) and `-4.79%` decode due to FP32 reduction-order divergence. Stopped and archived.
- **`DS4_SLAB_AR2` (`exp/slab-ar2-20261231 @ 2d362866`)**: Static audit proved `ar2_kernel` uses up to 64 spinning blocks with asymmetric stream priorities and independent per-GPU slab widths, creating a real GPU preemption deadlock risk. Stopped before deployment.
- **`DS4_FUSE_AR_POST=1` re-test on ROCm `10.2.0`**: Measured `-0.95%` weighted decode (`44.43 → 44.01 tok/s`) with `DS4_LATE_POST=1`. Kept off by default.

---

### 2026-12-29 · Build `5c7e2934` (ROCm `10.2.0`) — `DS4_READ_SLICE=1`, `FAST7`, Turbo 2.0 `b6_p4`, and 5K–120K Showcase

**Engine commit**: [`5c7e2934`](https://github.com/zyYuc/project-maya/commit/5c7e2934) · **Recipe commit**: [`fa16980`](https://github.com/zyYuc/maya-strix-halo-dual-7900xt/commit/fa16980) · **Raw data**: [`bench/showcase-20261229.json`](bench/showcase-20261229.json), [`bench/read-slice-20261228.json`](bench/read-slice-20261228.json), [`bench/fast7-speed-20261228.json`](bench/fast7-speed-20261228.json), [`bench/turbo2-rocm102-20261228.json`](bench/turbo2-rocm102-20261228.json)

#### What Changed
- **Added `DS4_READ_SLICE=1` (`737e3ca9`)**: Splits large contiguous single-file EXL3 expert reads into 1 MiB parallel NVMe read slices (submitted upstream as [PR #2364](https://github.com/mw00/project-maya/pull/2364)).
- **Curated `FAST7` prefill subset**: Isolated the 7 near-lossless flags (`DS4_VEC4_POST`, `DS4_WOA_CONTIG`, `DS4_HC_MIX_FUSED`, `DS4_O_F16_FUSED`, `DS4_LT_F16`, `DS4_Q_F16`, `DS4_SH_F16`) while keeping `DS4_PROMPT_FAST`, `DS4_GATE_GEMM`, and `DS4_ATTN_BF16` locked at `0`.
- **Enabled Turbo 2.0 Balanced (`b6_p4`)** (`DS4_HELPER_SKIP_MAX_EXPERTS=6, MIN_RANK=2, PROTECT_LAYERS=4,4`) as recommended daily default, plus `thinking_budget=8192`.
- **Removed `DS4_READ_TP_SHARE`**: Cross-GPU read-sharing lock slowed 8K prefill by `+1.7%–+3.1%` and risked slot overwrite.

#### Merged / Ported Upstream PRs (`mw00/project-maya`)
- **PR [#2062](https://github.com/mw00/project-maya/pull/2062)** (`b9ece1dc`): Dynamic LDS sizing for `topk_merge_kernel` on HIP.
- **PR [#2166](https://github.com/mw00/project-maya/pull/2166)** (`4a1df4c6`): Per-device `swap_go` fence for TP2 expert-cache swaps.
- **PR [#2162](https://github.com/mw00/project-maya/pull/2162)** (`3609f295`): Discrete HIP low-reserve cold-start headroom guard (eliminated cold-start self-restart).
- **PR [#2298](https://github.com/mw00/project-maya/pull/2298)** (`a75b5146`): Opt-in `MAYA_DS4_SLOT_PREFAULT=4` for faster large snapshot loading.
- **Upstream `5337c79d`** (`c5bdb955`): Fixes stale live decode metrics on overlapping requests.

#### Verified Speed & Quality Gains
- **`DS4_READ_SLICE=1`** (`ABBAAB`, 2,600-tok multi-seq PPL): 2.5K cold **`-5.13%`**, 8K cold **`-10.12%`**, 8K warm **`-10.58%`** (`Top-1 = 100.00%`, `Mean KL = 0.000000`).
- **`FAST7` subset**: 2.5K cold **`-1.83%`**, 8K cold **`-1.69%`**, 20K cold **`-4.23%`** (`17.97 → 17.21 s`); 1,024-tok **`ΔPPL = +0.053%`, `Mean KL = 0.006284`** (`31.7×` lower shift than full `DS4_PROMPT_FAST=1`).
- **Turbo 2.0 `b6_p4`** (4,347-tok PPL, 3-domain 512-tok decode): **`+12.9%`** weighted decode (`59.00 → 66.63 tok/s`), **`ΔPPL = +0.030%`, `Top-1 = 97.40%`, `Mean KL = 0.0040`** (`b3_p2` reaches **`+25.4%`**, `74.00 tok/s`, `+37.8%` on `zh_reason`).
- **5K–120K Dual-Corpus Showcase**: Standard 120K warm **`1,724 / 104.5 tok/s`**, 60K cold decode **`107.3 tok/s`**; Real Codebase 120K **`1,522 / 85.9 tok/s`** (streaming 32,795 experts / 107–112 GB); **`50/50` (100%)** 5-needle recall.

#### Tested & Stopped
- **Upstream PR [#2180](https://github.com/mw00/project-maya/pull/2180)** (`exp/port-2180-rsd @ 1f2d7246`, relaxed speculative decoding in `<think>`): Confirmed activation (`95` think windows, `4/254` relaxed), but diagnostic kernel overhead caused `-5.69%` weighted decode (`58.48 → 55.15 tok/s`). Stopped.
- **`DS4_CPU_LIGHT_ORDER + PREFETCH`**: Exact token match but `+2.0%–+3.6%` slower across all lengths. Kept off.

---

### 2026-12-27 · Build `ca3a7dcd` (ROCm `10.2.0`) — Short-Follow-up Checkpoints, Split-Sample Drafts & Unified Benchmark

**Engine commit**: [`ca3a7dcd`](https://github.com/zyYuc/project-maya/commit/ca3a7dcd) · **Raw data**: [`bench/unified-compare-20261227.json`](bench/unified-compare-20261227.json), [`bench/p1-short-followup-20261226.json`](bench/p1-short-followup-20261226.json)

#### What Changed
- **Enabled `DS4_SHORT_MARK=1` (`a37e7baf`)**: Single-window pre-last checkpoint for 2–7 token follow-ups (submitted upstream as [PR #2365](https://github.com/mw00/project-maya/pull/2365)).
- **Enabled `DS4_MK_SPLIT_SAMPLE=1` (`ca3a7dcd`)**: Parallelized draft-head sampling across the head TP2 group under stochastic sampling (`T=1.0`).

#### Verified Speed & Quality Gains
- **`DS4_SHORT_MARK=1`** (`n=5`, 560 pairs): 2–7 token follow-ups won `120/120` pairs (**`-21.85%`** at 4K restore, `-14.21 ms` / `-14.98 ms` at 4K/32K, **`KL = 0`**).
- **Head-to-Head Unified Benchmark (`70725c61` ROCm `7.2.4` vs `ca3a7dcd` ROCm `10.2.0`, frozen profile)**:
  - `+89 tok` follow-up latency: **`951.0 → 578.7 ms` (`-39.15%`, `+64.3%` speed)**
  - `4K` cold prefill: **`402.4 → 454.2 tok/s` (`+12.87%`)**
  - `20K` cold / warm prefill: **`+15.62%` / `+10.86%`** (`962.6 → 1,113.0` / `1,017.2 → 1,127.7 tok/s`)
  - `60K` cold / warm prefill: **`+11.20%` / `+9.27%`** (`-12.7 GB` / `-18.8 GB` less NVMe reads)
  - `60K` cold / warm decode: **`+35.74%` / `+36.64%`** (`62.7 → 85.1` / `69.8 → 95.4 tok/s`)

#### Tested & Stopped
- Early chunking at `17/18/24/33/34` tokens (`0/100` wins, `+63.5%–+115.5%` slower), `DS4_RA_NEXT` cross-layer speculative readahead, and `DS4_EXL3_LANE_PF` decode readahead.

---

### 2026-12-26 · Build `e8c07e02` — ROCm `10.2.0` Production Upgrade & Stability Train 2

**Engine commit**: [`e8c07e02`](https://github.com/zyYuc/project-maya/commit/e8c07e02)

#### What Changed
- **Upgraded runtime from ROCm `7.2.4` to ROCm `10.2.0` (HIP `7.17` / LLVM `24`)**: Compiled cleanly with zero source edits, cutting `.hip_fatbin` spilling kernels across both `gfx1100` (`499 → 412`) and `gfx1151` (`486 → 401`).

#### Merged / Ported Upstream PRs (`mw00/project-maya`)
- **PR [#2213](https://github.com/mw00/project-maya/pull/2213)** (`b3006a02`): Constant immediates for `__builtin_amdgcn_s_sleep` in `__nanosleep`.
- **PR [#2200](https://github.com/mw00/project-maya/pull/2200)** + `3ac98ae6`: Smooth affine Dinkelbach `DraftPolicy` convex cost fix and zero-draft cooldown.
- **PR [#1999](https://github.com/mw00/project-maya/pull/1999)** & **PR [#2217](https://github.com/mw00/project-maya/pull/2217)** (`e8c07e02`): TP2 `ring_n` equalization and YOCO split-chunk remote `xfer_put`.
- **6 Server Hardening PRs**: [#2098](https://github.com/mw00/project-maya/pull/2098) (`MAYA_START_TIMEOUT_S`), [#2112](https://github.com/mw00/project-maya/pull/2112) (DeepSeek `content_blocks` loop guard), [#2143](https://github.com/mw00/project-maya/pull/2143) (quoted DSML call preservation), [#2148](https://github.com/mw00/project-maya/pull/2148) / [#2109](https://github.com/mw00/project-maya/pull/2109) (per-request `thinking_budget`), [#2155](https://github.com/mw00/project-maya/pull/2155) (answer-boundary sampling restore), [#2164](https://github.com/mw00/project-maya/pull/2164) (across-turn loop guard fix).

#### Verified Speed & Quality Gains
- **ROCm `10.2.0` vs `7.2.4`** (`ABBAABBAAB`, 10 restarts, `searches=0`): 4-tier prefill **`-1.75%`** (`5/5` pairs won); Radeon 8060S `set-opt` microbench **`+8.0%–+12.0%`** faster; 4,347-tok PPL **`-0.006%`** (`Mean KL = 0.003888`).

---

### 2026-12-25 · Build `1e5bd001` — V2 RDNA3 EXL3 Kernels & Host Power/Thermal Policy

**Engine commit**: [`1e5bd001`](https://github.com/zyYuc/project-maya/commit/1e5bd001) · **Raw data**: [`bench/cpu-gpu-power-split-20261225.json`](bench/cpu-gpu-power-split-20261225.json)

#### What Changed
- **V2 RDNA3 EXL3 Kernel Quartet** (submitted upstream as [PR #2211](https://github.com/mw00/project-maya/pull/2211)):
  - `DS4_PREROT_DOWN=1`: Pre-rotates down-projection activations (cuts `gfx1100` `NR=64` VGPR `162 → 128`, `NR=32` `192/7 spill → 174/0 spill`).
  - `DS4_FUSED_MOE_ACC=1`: Fused scatter-accumulate directly inside `set_down`.
  - `DS4_EXL3_WIN_PREROT=1`: Pre-rotated decode window activations (`K2=4/5/6/8`, 100% bit-exact).
  - `DS4_LIGHT_BATCH=1` + `SetArgs::eptr`: Batches non-contiguous off-VRAM light expert launches into 6 buckets on Radeon 8060S.
- **Host Power Policy (`host-policy/strix-host-policy.sh`)**: Locked CPU ceiling to `3.6 GHz + balance_power`, `8060S auto`, APU `90 W / 88 °C`, dual 7900 XT `-60 mV`.

#### Verified Speed & Quality Gains
- **V2 Quartet (`ABBA n=5`)**: 60K prefill **`-5.94%`** (`-2.63 s`, `exact_p = 0.0036`, crossing `1,500 tok/s`), 20K **`-4.60%`**, 8K **`-2.62%`**, 60K decode **`-14.19%`** time; 4-domain PPL **`-0.060%`** (`KL = 0.004437`), 8K needle `64/64` match.
- **Host Power Policy**: Cuts **`~20 W`** during 32K prefill (`56 W → 36 W`), lowers active CPU temperature by **`8.1 °C`** (`83.9 → 75.8 °C`), and raises 8060S average clock by **`+81 MHz`** (`2,433 → 2,514 MHz`).

#### Tested & Stopped
- `DS4_EXL3_GU_X16` (higher VGPR pressure), `DS4_EXL3_GU_SPLIT` (broke greedy parity `11–35/128`), `MAYA_DS4_PROMPT_LIGHT=96/128` (hit 229 GB/s LPDDR5x ceiling), and 8060S `profile_peak` (`89.4 W / 81 °C` for only `0.7%` gain).

---

### 2026-12-24 · Build `be4a3d61` — Off-Pool Light Expert CPU Offload (`DS4_PROMPT_CPU_LIGHT=4`)

**Engine commit**: [`be4a3d61`](https://github.com/zyYuc/project-maya/commit/be4a3d61)

#### What Changed
- **Added `DS4_PROMPT_CPU_LIGHT=4`** (submitted upstream as [PR #2204](https://github.com/mw00/project-maya/pull/2204)): Routes small off-pool cold experts (≤4 tokens) to Zen 5 AVX-512 VBMI2 threads in parallel with GPU/iGPU work instead of streaming them over OCuLink PCIe 4.0 ×4.

#### Verified Speed & Quality Gains
- **Short Incremental Prefill (`ABBA n=5`, 10 lengths)**:
  - `56–304 tok` short follow-ups: **`-23.47%`** latency (`88/112 tok` **`+51.9% / +51.5%`** throughput)
  - Medium follow-ups: **`-16.33%`**; Long prompts: **`-2.00%`**; Overall 10-length total: **`-11.19%`** (`t = -30.40`)
  - Expert transfers reduced by **`-55.78%`**, zero decode regression (`115.1 → 114.5 tok/s`), 15-sequence multi-seq PPL **`ΔPPL = -0.611%`**.

#### Tested & Stopped
- `DS4_STAGE_PACK_HALF=1/2` (`+9.1%` / `~2×` slower), `DS4_READERS=16` (`+10.0%` slower), `DS4_LIGHT_F16=1` (`+5.3%` slower), `DS4_PREFETCH_LAYER=1` (`+1.6%` slower), `exp/helper-cold` (`+6.6%–+35.4%` slower).

---

### 2026-12-23 · Build `8b85e3ee` — Upstream Stability Train 1 (11 Ports)

**Engine commit**: [`8b85e3ee`](https://github.com/zyYuc/project-maya/commit/8b85e3ee)

#### Merged / Ported Upstream PRs (`mw00/project-maya`)
- Ported **11 upstream fixes**: [#1743](https://github.com/mw00/project-maya/pull/1743) (`--repeatable` & `MAYA_DS4_LAST_WINDOW`), [#1970](https://github.com/mw00/project-maya/pull/1970) (per-GPU indexer scratch sizing), [#2088](https://github.com/mw00/project-maya/pull/2088) (over-context refusal before state mutation), [#2092](https://github.com/mw00/project-maya/pull/2092) (`http.client` MCP faults), [#2093](https://github.com/mw00/project-maya/pull/2093) (`503` on restart fail, fixed `BrokenPipeError` guard), [#2094](https://github.com/mw00/project-maya/pull/2094) (`_sliced` restart via `ensure_engine`), [#2095](https://github.com/mw00/project-maya/pull/2095) (`engine_last0` FIFO snapshot), [#2097](https://github.com/mw00/project-maya/pull/2097) (stop-string prefix release), [#2110](https://github.com/mw00/project-maya/pull/2110) (hostile PDF/Office/RTF parser bounds), [#2114](https://github.com/mw00/project-maya/pull/2114) (`token-savings.json` sanitizer), [#2115](https://github.com/mw00/project-maya/pull/2115) (Engram bounds & `head_dim` checks).
- Configured `KillMode=mixed` in systemd service unit for clean shutdown.

#### Tested & Stopped
- **Upstream PR [#1510](https://github.com/mw00/project-maya/pull/1510)** (`DS4_SMCOPY_IN`): RX 7900 XT has 8 async copy engines and showed no copy-queue stall (`0–25 µs` delta).
- **Full `DS4_PROMPT_FAST=1` bundle**: Auto-blocked by quality gate (`ΔPPL = +1.766%`, `Mean KL = 0.199185`); later replaced by `FAST7` on 2026-12-28.

---

### 2026-12-22 · Build `cf073d45` — Zen 5 VBMI2, Half-Buffer AR2 & Idle Expert Settle

**Engine commit**: [`cf073d45`](https://github.com/zyYuc/project-maya/commit/cf073d45)

#### Merged / Ported Upstream PRs (`mw00/project-maya`)
- **PR [#1901](https://github.com/mw00/project-maya/pull/1901)** (`4f994a57`): Zen 5 AVX-512 `VBMI2` `K2=4/5/6/8` CPU EXL3 kernels.
- **PR [#1936](https://github.com/mw00/project-maya/pull/1936)** (`cf073d45`): Halves `DS4_AR2=2` FP16 communication buffer and adds `DS4_AR2_SPLIT`.
- **Enabled `DS4_SETTLE_POOL=1` + `DS4_SETTLE_POOL_PROMPT=1024`**: Promotes hot experts into the 110 GB 8060S pool during idle windows.

#### Verified Speed & Quality Gains
- **Zen 5 `VBMI2` (`#1901`)**: `K2=5` CPU kernel **`+23.7%–+31.0%`** (peak **`92.01 GB/s`**), `K2=6` **`+7.8%–+27.2%`**, 0-bit diff over 221,184 outputs.
- **`DS4_AR2=2` (`#1936`)**: Saves `~315 MB` host memory with zero latency loss.
- **`DS4_SETTLE_POOL=1`**: In 48-request multi-topic serving, boosted 2nd-turn prefill by **`+25.19%`**, cut `CPU lane` fallback by **`-73%`**, and improved overall decode by **`+8.85%`**.

#### Tested & Stopped
- Season 4 (6/6 kernel micro-experiments: `K2=10 mv`, `hc_msn`, `prefill-g2`, `lt-cache`, `recon-lds`, `NT2=0`), Season 6 (4/4 PR speed experiments), `DS4_LANE_SPIN_US=200`, `DS4_DSPARK_CHAIN=1`, and CPU-splitting 8060S decode work (`-26%` to `-76%` due to shared 229 GB/s LPDDR5x bus).

---

### 2026-12-18 · Build `b0818d51` / `2343d30e` — RDNA3 WMMA Foundation, Turbo 2.0 & Safety Guard

**Engine commits**: [`2343d30e`](https://github.com/zyYuc/project-maya/commit/2343d30e) → [`b0818d51`](https://github.com/zyYuc/project-maya/commit/b0818d51)

#### What Changed
- **RDNA3 WMMA Dense Prefill & MV Kernels**: Added Wave32 WMMA paths for HIP `gemm_rows` (`1.57×–2.27×`), `x3::mv` with RDNA3 WGP occupancy threshold (`48/32`, `1.10×–1.59×`), and `K2=6/8` zero-LDS WMMA. **Merged upstream in [PR #2078](https://github.com/mw00/project-maya/pull/2078) (`v1.2.37`).**
- **Turbo 2.0 & `--ppl-dump`/`--ppl-ref` Evaluator**: Added adaptive overload tail-pruning (`DS4_HELPER_SKIP_MAX_EXPERTS`, `PROTECT_LAYERS`) and fixed TP2 non-lead rank weight renormalization (`23363ac3`), cutting `b6_p4` `ΔPPL` from `+0.366%` down to **`-0.04%`**.
- **Mixed-Layer Specialization (`EXL3_MIX_SPEC=1`)**: Added 80 compile-time 2-class kernels ready for future mixed-bpw EXL3 packs (`+6.8%–+14.8%` on mixed layers).
- **Startup Guard (`ds4_env_guard.hpp`)**: Rejects unknown `DS4_*` env vars at startup to prevent silent typos.

#### Tested & Stopped
- `--dspark-conf 0.25` (slower `+6.54%` `verify_ms/round` under `T=1.0` stochastic sampling; kept `0.35`), `winmma-finfold`, `wmma-win-experts (T=16)`, `hipGraph`, `DS4_AR_P2P=1`.

---

### 2026-12-17 · Baseline `70725c61` (`v1.2.21`)

- Initial fork anchor (`lab-base-70725c61`) from [`mw00/project-maya`](https://github.com/mw00/project-maya) `v1.2.21` running on ROCm `7.2.4` with custom `#4781` rocBLAS.

---

## Upstream Contributions Summary ([`mw00/project-maya`](https://github.com/mw00/project-maya))

| PR | Feature | Target Gain (On-Device) | Status |
|---|---|---|---|
| [#2078](https://github.com/mw00/project-maya/pull/2078) | RDNA3 WMMA dense prefill (`gemm_rows`) + `K2=6/8` zero-LDS | `1.57×–2.27×` kernel speedup | **Merged (`v1.2.37`)** |
| [#2364](https://github.com/mw00/project-maya/pull/2364) | `MAYA_DS4_READ_SLICE` (1 MiB parallel NVMe read slicing) | 8K prefill `-10.1% / -10.6%` (`KL=0`) | `OPEN / MERGEABLE` |
| [#2365](https://github.com/mw00/project-maya/pull/2365) | `MAYA_DS4_SHORT_MARK` (2–7 tok single-window checkpoint) | 4K restore `-21.85%` (`KL=0`) | `OPEN / MERGEABLE` |
| [#2211](https://github.com/mw00/project-maya/pull/2211) | HIP RDNA3 `PREROT_DOWN` / `FUSED_MOE_ACC` / `WIN_PREROT` / `SetArgs::eptr` | 60K prefill `-5.94%`, 20K `-4.60%` | `OPEN / CONFLICTING` |
| [#2204](https://github.com/mw00/project-maya/pull/2204) | `MAYA_DS4_PROMPT_CPU_LIGHT` (off-pool light experts on CPU) | Short follow-up `-23.47%` | `OPEN / CONFLICTING` |
| [#2081](https://github.com/mw00/project-maya/pull/2081) | `DS4_ATTN_WIN_MMA` (HIP split-K decode window attention) | Long-context attention acceleration | `OPEN / CONFLICTING` |
