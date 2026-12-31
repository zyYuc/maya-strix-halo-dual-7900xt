<div align="center">

# Maya Strix Halo + Dual RX 7900 XT

**Configuration recipe & benchmarks for DeepSeek-V4.1-Flash-1214 (512K) on a 128 GB mini-PC + dual OCuLink RX 7900 XT**

[简体中文](README.md) | [English](README_EN.md) · [Full Benchmarks](docs/BENCHMARKS.md) · [Hardware & OCuLink Guide](docs/HARDWARE-SETUP_EN.md) · [Scope & Notes](docs/DEAD-ENDS.md) · [Engine Fork](https://github.com/zyYuc/project-maya/tree/strix-halo-xt)

![ROCm](https://img.shields.io/badge/ROCm-10.2.0-ED1C24?style=flat-square&logo=amd&logoColor=white)
![Prefill](https://img.shields.io/badge/120K%20Prefill-1%2C724%20tok%2Fs-2E6F6B?style=flat-square)
![Decode](https://img.shields.io/badge/60K%20Decode-107.3%20tok%2Fs-3B5B8A?style=flat-square)
![Needles](https://img.shields.io/badge/5--Needle%20Recall-50%2F50%20(100%25)-2E6F6B?style=flat-square)
![Context](https://img.shields.io/badge/Context-512K%20EXL3--2.5bpw-6E685F?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-B87D2B?style=flat-square)

</div>

Reproducible Project Maya (`ROCm 10.2.0`) configuration, dual-corpus benchmarks, and host power policy for **FEVM FAEX1 (Ryzen AI Max+ 395, 128 GB LPDDR5x) + 2× RX 7900 XT 20 GB (OCuLink PCIe 4.0 ×4) + Radeon 8060S (110 GB helper pool)** running **DeepSeek-V4.1-Flash-1214 EXL3-2.5 bpw**.

- **Standard repeating long-context (8-gram uniq `0.038–0.179`)**: **`1,724 tok/s`** prefill / **`104.5 tok/s`** decode at 120K (`no_turbo`, `reused=0`); **`107.3 tok/s`** cold decode at 60K
- **High-uniqueness real codebase (8-gram uniq `0.940–0.979`)**: **`1,504–1,522 tok/s`** prefill / **`84–86 tok/s`** decode at 120K while streaming **32,795 experts (107–112 GB)** from NVMe
- **Recall & quality**: **50/50** multi-needle runs at **5/5**; **Turbo 2.0 `b6_p4`** gains **`+12.9%`** decode (`ΔPPL +0.030%`, `Mean KL 0.0040`); **`b3_p2`** gains **`+25.4%`** (`+37.8%` on `zh_reason`)

---

## 1. Standard Long-Context Benchmark (5K–120K)

Repeating numbered engineering blocks (token 8-gram uniqueness `0.038–0.179`), `reused=0`, 5 random checkpoints at `5% / 25% / 50% / 75% / 95%`. Tested on `maya-ds4 @ 5c7e2934`, ROCm `10.2.0`, `thinking off`, `temperature=0`. Raw data: [`bench/showcase-20261229.json`](bench/showcase-20261229.json).

![DeepSeek-V4.1-Flash-1214 standard long-context benchmark](docs/benchmark-standard-long.svg)

| Context (tokens) | Cold Prefill (tok/s) | Warm Prefill (tok/s) | Disk Read C/W (GB) | Cold Decode (tok/s) | Warm Decode (tok/s) | 5-Needle (C/W) |
|---|---:|---:|---:|---:|---:|---:|
| **5K** (5,120) | 579.52 | **690.36** | 26.01 / 18.87 | 68.74 | **95.38** | **5/5** · **5/5** |
| **8K** (8,192) | 888.55 | **950.89** | 21.53 / 18.45 | 96.97 | **105.78** | **5/5** · **5/5** |
| **20K** (20,480) | 1,334.75 | **1,342.60** | 25.12 / 24.65 | **106.71** | 104.21 | **5/5** · **5/5** |
| **60K** (61,440) | 1,711.86 | **1,713.20** | 40.03 / 35.85 | **107.32** | 98.06 | **5/5** · **5/5** |
| **120K** (122,880) | 1,713.26 | **1,723.58** | 33.20 / 34.99 | 103.20 | **104.47** | **5/5** · **5/5** |

> **Definitions**: Cold = first prefill after `drop_caches`; Warm = full re-read (`cold=1, reused=0`, no KV cache reuse) after a 20s idle settle pass (`DS4_SETTLE_POOL`) promotes hot experts into VRAM and the 8060S pool.

---

## 2. High-Uniqueness Real Codebase Stress Test

Deduplicated source code and docs (`8-gram uniqueness 0.940–0.979`). At 120K, each run streams **32,795 experts (~112 GB from NVMe)** with `reused=0`.

![DeepSeek-V4.1-Flash-1214 real codebase stress test](docs/benchmark-real-code.svg)

| Context (tokens) | 8-gram Uniq | Cold Prefill (tok/s) | Warm Prefill (tok/s) | Disk Read C/W (GB) | Experts (Cold) | Cold Decode (tok/s) | Warm Decode (tok/s) | 5-Needle (C/W) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **5K** (5,120) | 0.979 | 556.06 | **651.13** | 27.84 / 20.84 | 3,120 | 60.68 | **88.08** | **5/5** · **5/5** |
| **8K** (8,192) | 0.940 | 788.02 | **867.18** | 26.01 / 23.10 | 3,752 | 78.01 | **87.60** | **5/5** · **5/5** |
| **20K** (20,480) | 0.977 | 1,039.70 | **1,056.09** | 40.19 / 36.15 | 7,363 | 87.43 | **98.87** | **5/5** · **5/5** |
| **60K** (61,440) | 0.972 | **1,488.35** | 1,409.50 | 71.67 / 70.81 | 16,967 | 77.03 | **77.74** | **5/5** · **5/5** |
| **120K** (122,880) | 0.950 | 1,503.70 | **1,522.44** | 111.85 / 107.13 | 32,795 | 84.26 | **85.88** | **5/5** · **5/5** |

---

## 3. Turbo Modes: Speed vs Quality Metrics

Same `ROCm 10.2.0` binary. Speed: 3 domains × 512 tokens (`T=0`). Quality: 4 domains / **4,347 tokens (`DS4_PPL_STEP=1`, `--dspark off`)** measured against `no_turbo`.

![Turbo speed vs quality Pareto frontier](docs/benchmark-turbo-pareto.svg)

| Mode | Weighted | Gain | ms/round | `all6` | `code_gen` | `zh_reason` | PPL (`ΔPPL`) | Top-1 | Mean KL | Note |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **No Turbo** | 59.00 tok/s | 0.0% | 49.03 | 59.44 | 64.67 | 53.86 | 3.2455 (`+0.000%`) | **100.00%** | **0.0000** | Baseline |
| **Turbo 1.0** (`0.12 / rank≥3`) | 67.91 tok/s | +15.1% | 41.12 | 66.05 | 71.72 | 66.27 | 3.2813 (`+1.105%`) | 95.40% | 0.0125 | Weight threshold |
| **★ Turbo 2.0 `b6_p4`** | **66.63 tok/s** | **+12.9%** | 42.14 | 66.29 | 71.07 | 63.01 | **3.2465 (`+0.030%`)** | **97.40%** | **0.0040** | Default |
| **Turbo 2.0 `b3_p2`** | **74.00 tok/s** | **+25.4%** | **35.85** | **69.90** | **78.37** | **74.22** | 3.2868 (`+1.274%`) | 95.12% | 0.0147 | Max throughput |

- **`Turbo 2.0 b6_p4`**: `Mean KL = 0.0040`, `ΔPPL = +0.030%`, `Top-1 = 97.40%`, `+12.9%` weighted (`b3_p2`: `+25.4%`, `zh_reason` `+37.8%`).
- **Prefill (`FAST7` vs `DS4_PROMPT_FAST=1`)**: `FAST7` measures `Mean KL = 0.0063` (`ΔPPL +0.053%`, `Top-1 96.0%`, 1,024 tok) vs `Mean KL = 0.1992` (`ΔPPL +1.766%`, 5,426 tok) for full `DS4_PROMPT_FAST=1`.

---

## Hardware & Key Components

- **Host & OS**: FEVM FAEX1 (BIOS `V1.06`) · Ryzen AI Max+ 395 (`3.6 GHz + balance_power`, `90W / 88°C`) · 128 GB LPDDR5x (~229 GB/s) · Ubuntu 26.04.1 LTS / Linux **`7.0.0-38-generic`** (in-tree `amdgpu`, `libdrm 2.4.134`, `Mesa 26.2.4`) · **ROCm `10.2.0`** (HIP `7.17` / LLVM `24`)
- **GPUs, Docks & PSU**: `card0` **Vastarmor RX 7900 XT 20 GB** (`1efe:001d`, `257 W`) via side native OCuLink (`00:02.5`) + **Minisforum DEG1**; `card1` **Sapphire RX 7900 XT 20 GB** (`1da2:471e`, `265 W`) via bottom M.2-to-OCuLink (`00:03.1`) + **ADT-K43SG**; **1200W ATX PSU** (separate 8-pin cables); **Radeon 8060S** (110 GB helper pool); **PC SN740 1 TB NVMe** (`00:03.2`)
- **Heterogeneous dispatch & settle**: `DS4_HELPER=2` (110 GB 8060S pool), `DS4_AR2=2`, `DS4_SETTLE_POOL=1`, and DSpark speculative decoding.
- **V2 kernels & batching**: `PREROT_DOWN`, `FUSED_MOE_ACC`, `EXL3_WIN_PREROT`, `LIGHT_BATCH` (60K prefill `-5.94%`, 20K `-4.60%`).
- **Off-pool CPU & sliced IO**: `DS4_PROMPT_CPU_LIGHT=4` (`-23.5%` short follow-ups), `DS4_READ_SLICE=1` (`-10%` 8K reads, `KL=0`), `DS4_CHUNK_ALIAS=1` (`632 MiB/GPU` saved, borrow slots `17→14`, `-2.80%` cold 8K/20K/60K prefill, exact token match) + PR `#2414` single-group TP2 swap pacing fix (`e2242689`).
- **Prefill & decode tuning**: `FAST7` (20K `-4.23%`, `KL 0.0063`), `Turbo 2.0 b6_p4` (`+12.9%` weighted, `ΔPPL +0.030%`), `DS4_SHORT_MARK=1` (`-21.9%` restore, `KL=0`), `DS4_MK_SPLIT_SAMPLE=1`.
- **Files**: [`config/server.template.json`](config/server.template.json) · [`host-policy/strix-host-policy.sh`](host-policy/strix-host-policy.sh) · [`host-policy/faex1-oculink-lock.sh`](host-policy/faex1-oculink-lock.sh) · [`host-policy/99-strix-halo.grub.example`](host-policy/99-strix-halo.grub.example) · [`docs/HARDWARE-SETUP_EN.md`](docs/HARDWARE-SETUP_EN.md) · [`docs/DEAD-ENDS.md`](docs/DEAD-ENDS.md) · [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md)

### Upstream PRs ([`mw00/project-maya`](https://github.com/mw00/project-maya))

- **Merged**: [#2078](https://github.com/mw00/project-maya/pull/2078) (RDNA3 WMMA dense prefill + `K2=6/8`, `v1.2.37`)
- **Open**: [#2364](https://github.com/mw00/project-maya/pull/2364) (`MAYA_DS4_READ_SLICE`) · [#2365](https://github.com/mw00/project-maya/pull/2365) (`MAYA_DS4_SHORT_MARK`) · [#2211](https://github.com/mw00/project-maya/pull/2211) · [#2204](https://github.com/mw00/project-maya/pull/2204) · [#2081](https://github.com/mw00/project-maya/pull/2081)

---

## License & Credits

- Configs, scripts, benchmark data, and docs are released under the **MIT License**.
- Engine fork is based on [`mw00/project-maya`](https://github.com/mw00/project-maya) (root and `src/ds4/` under MIT; see upstream terms for `src/qwen4moe/`).
- Thanks to the `mw00/project-maya` maintainers and community contributors (including [`pepuscz/strix-halo-llm`](https://github.com/pepuscz/strix-halo-llm)), as well as the DeepSeek and ROCm communities.
