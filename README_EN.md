<div align="center">

# Maya Strix Halo + Dual RX 7900 XT Tuning Recipe

**Running DeepSeek-V4.1-Flash-1214 (512K context) at `1,724 tok/s` prefill & `107 tok/s` decode on a 128 GB mini-PC + dual OCuLink RX 7900 XT**

[简体中文](README.md) | [English](README_EN.md) · [Full Benchmarks](docs/BENCHMARKS.md) · [Tested Notes & Scope](docs/DEAD-ENDS.md) · [Engine Fork](https://github.com/zyYuc/project-maya/tree/strix-halo-xt)

![ROCm](https://img.shields.io/badge/ROCm-10.2.0-ED1C24?style=flat-square&logo=amd&logoColor=white)
![Prefill](https://img.shields.io/badge/120K%20Prefill-1%2C724%20tok%2Fs-2E6F6B?style=flat-square)
![Decode](https://img.shields.io/badge/60K%20Decode-107.3%20tok%2Fs-3B5B8A?style=flat-square)
![Needles](https://img.shields.io/badge/5--Needle%20Recall-50%2F50%20(100%25)-2E6F6B?style=flat-square)
![Context](https://img.shields.io/badge/Context-512K%20EXL3--2.5bpw-6E685F?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-B87D2B?style=flat-square)

</div>

> **Huge thanks first**: This repository stands on the shoulders of the [`mw00/project-maya`](https://github.com/mw00/project-maya) maintainer and community pioneers like [`pepuscz`](https://github.com/pepuscz/strix-halo-llm). Core building blocks—the 8060S helper pool, DSpark speculative decoding, `DS4_SETTLE_POOL`, `DS4_AR2`, and Turbo controls—all come from upstream and the community. Here we share our reproducible tuning recipe, dual-corpus measurements, and hardware-specific notes for **FEVM FAEX1 (Ryzen AI Max+ 395, 128 GB LPDDR5x) + 2× RX 7900 XT 20 GB over PCIe 4.0 x4 OCuLink**.
>
> - **Standard repeating long-context (`five-phrase` style)**: **`1,724 tok/s`** prefill / **`104.5 tok/s`** decode at 120K (`no_turbo`, `reused=0`), peaking at **`107.3 tok/s`** decode at 60K
> - **High-uniqueness real codebase stress test (`0.940–0.979` 8-gram uniq)**: **`1,504–1,522 tok/s`** prefill / **`84–86 tok/s`** decode at 120K while streaming **32,795 experts (107–112 GB)** from NVMe
> - **Transparent speed vs quality notes**: **50/50** multi-needle runs hit **5/5**; **Turbo 2.0 Balanced (`b6_p4`)** delivers **`+12.9%`** decode speedup with only **`ΔPPL +0.030%` / `KL 0.0040`**; **Turbo 2.0 Fast (`b3_p2`)** reaches **`+25.4%`** overall (`+37.8%` on Chinese reasoning, `74.0 tok/s` weighted)

---

## 1. Standard Repeating Long-Context (5-Phrase Style)

Measured with a standardized repeating engineering template (`[STANDARD BLOCK 001]...`, token 8-gram uniqueness `0.038–0.179`, modeled after community `five-phrase` benchmarks), **zero KV reuse (`reused=0`)**, and 5 random verification codes placed at `5% / 25% / 50% / 75% / 95%`. Raw JSON: [`bench/showcase-20261229.json`](bench/showcase-20261229.json).

![DeepSeek-V4.1-Flash-1214 standard five-phrase benchmark](docs/benchmark-standard-5phrase.svg)

| Context (tokens) | Cold Prefill (tok/s) | Warm Prefill (tok/s) | Disk Read C/W (GB) | Cold Decode (tok/s) | Warm Decode (tok/s) | 5-Needle (C/W) |
|---|---:|---:|---:|---:|---:|---:|
| **5K** (5,120) | 579.52 | **690.36** | 26.01 / 18.87 | 68.74 | **95.38** | **5/5** · **5/5** |
| **8K** (8,192) | 888.55 | **950.89** | 21.53 / 18.45 | 96.97 | **105.78** | **5/5** · **5/5** |
| **20K** (20,480) | 1,334.75 | **1,342.60** | 25.12 / 24.65 | **106.71** | 104.21 | **5/5** · **5/5** |
| **60K** (61,440) | 1,711.86 | **1,713.20** | 40.03 / 35.85 | **107.32** | 98.06 | **5/5** · **5/5** |
| **120K** (122,880) | 1,713.26 | **1,723.58** | 33.20 / 34.99 | 103.20 | **104.47** | **5/5** · **5/5** |

> **Methodology credit**: Separating repeating template tests from high-uniqueness real code tests was directly inspired by [`pepuscz/strix-halo-llm`](https://github.com/pepuscz/strix-halo-llm) — thank you for sharing such thoughtful benchmarking practices with the community! Different GPUs, memory topologies, and quantizations (e.g., 2.5 vs 2.9 bpw) involve different quality/speed tradeoffs, so this table simply documents our local EXL3-2.5 bpw setup. "Cold" = after `drop_caches`; "Warm" = after a 20s idle settle pass that promotes hot experts into VRAM and the 8060S pool, then re-read with `cold=1` (`reused=0`, no KV reuse).

---

## 2. High-Uniqueness Real Codebase Stress Test

Deduplicated source code + docs (`8-gram uniqueness 0.940–0.979`). At 120K, the engine streams **32,795 experts (~112 GB from NVMe)** in a single pass with **zero KV reuse** and still hits **5/5 needles** on every single tier.

![DeepSeek-V4.1-Flash-1214 real codebase stress test](docs/benchmark-real-code.svg)

| Context (tokens) | 8-gram Uniq | Cold Prefill (tok/s) | Warm Prefill (tok/s) | Disk Read C/W (GB) | Experts Copied (Cold) | Cold Decode (tok/s) | Warm Decode (tok/s) | 5-Needle (C/W) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **5K** (5,120) | 0.979 | 556.06 | **651.13** | 27.84 / 20.84 | 3,120 | 60.68 | **88.08** | **5/5** · **5/5** |
| **8K** (8,192) | 0.940 | 788.02 | **867.18** | 26.01 / 23.10 | 3,752 | 78.01 | **87.60** | **5/5** · **5/5** |
| **20K** (20,480) | 0.977 | 1,039.70 | **1,056.09** | 40.19 / 36.15 | 7,363 | 87.43 | **98.87** | **5/5** · **5/5** |
| **60K** (61,440) | 0.972 | **1,488.35** | 1,409.50 | 71.67 / 70.81 | 16,967 | 77.03 | **77.74** | **5/5** · **5/5** |
| **120K** (122,880) | 0.950 | 1,503.70 | **1,522.44** | 111.85 / 107.13 | 32,795 | 84.26 | **85.88** | **5/5** · **5/5** |

---

## 3. Turbo 0 / 1 / 2 Speed vs Quality Tradeoffs

Thanks to upstream's flexible Turbo controls, users can dial in their own speed-vs-fidelity balance. Same `ROCm 10.2.0` binary, 3 domains × 512 tokens (`T=0`) for speed, and 4 domains / **4,347 tokens (`DS4_PPL_STEP=1`)** for `ΔPPL`, `Top-1`, and `Mean KL` against the lossless baseline.

![Turbo speed vs quality Pareto frontier](docs/benchmark-turbo-pareto.svg)

| Mode | Weighted TPS | Gain | ms/round | `all6` | `code_gen` | `zh_reason` | PPL (`ΔPPL`) | Top-1 | Mean KL | Best for |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **No Turbo** (lossless) | 59.00 | 0.0% | 49.03 | 59.44 | 64.67 | 53.86 | 3.2455 (`+0.000%`) | **100.00%** | **0.0000** | Reference |
| **Turbo 1.0** (`0.12 / rank≥3`) | 67.91 | +15.1% | 41.12 | 66.05 | 71.72 | 66.27 | 3.2813 (`+1.105%`) | 95.40% | 0.0125 | Classic threshold |
| **★ Turbo 2.0 `b6_p4`** | **66.63** | **+12.9%** | 42.14 | 66.29 | 71.07 | 63.01 | **3.2465 (`+0.030%`)** | **97.40%** | **0.0040** | **Daily default** |
| **Turbo 2.0 `b3_p2`** | **74.00** | **+25.4%** | **35.85** | **69.90** | **78.37** | **74.22** | 3.2868 (`+1.274%`) | 95.12% | 0.0147 | Max speed |

- On our test corpus, **`Turbo 2.0 b6_p4`** offers a great sweet spot (`Mean KL = 0.0040`, `ΔPPL = +0.030%`, `Top-1 = 97.40%`); **Turbo 1.0** remains a clean classic threshold option, and **`Turbo 2.0 b3_p2`** gives maximum throughput (`+25.4%` weighted, `+37.8%` on `zh_reason`).
- For prefill, **`FAST7`** stays very close to baseline (`Mean KL = 0.0063`, `ΔPPL +0.053%`, `Top-1 96.0%`), while upstream also provides the full `DS4_PROMPT_FAST=1` preset (`KL = 0.1992`, `ΔPPL +1.766%` on our corpus) for speed-first use cases.

---

## Hardware & Key Recipe Pieces

- **Host**: FEVM FAEX1 · Ryzen AI Max+ 395 (16C/32T, `3.6 GHz + balance_power`, `90W / 88°C` cap → `-8.1°C` CPU, `+81 MHz` 8060S, `-20W` power) · 128 GB LPDDR5x (~229 GB/s)
- **GPUs**: 2× RX 7900 XT 20 GB (`gfx1100`, independent OCuLink PCIe 4.0 ×4, `-60 mV` undervolt) + Radeon 8060S (`gfx1151`, 110 GB helper pool)
- **Core upstream/community foundations**: `DS4_HELPER=2`, `DS4_AR2=2`, `DS4_SETTLE_POOL=1`, DSpark, and Turbo 1.0 / 2.0 controls.
- **Additional local tuning & patches**: V2 quad (`PREROT_DOWN` + `FUSED_MOE_ACC` + `EXL3_WIN_PREROT` + `LIGHT_BATCH`) · `DS4_PROMPT_CPU_LIGHT=4` (`-23.5%` short follow-ups) · `DS4_READ_SLICE=1` (`-10%` 8K reads, `KL=0`) · `FAST7` · `DS4_SHORT_MARK=1` (`-21.9%` restore, `KL=0`).
- **Config & notes**: [`config/server.template.json`](config/server.template.json) · [`host-policy/strix-host-policy.sh`](host-policy/strix-host-policy.sh) · [`docs/DEAD-ENDS.md`](docs/DEAD-ENDS.md) (hardware-specific findings) · [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md)

### Upstream PRs to [`mw00/project-maya`](https://github.com/mw00/project-maya)

Grateful to the maintainer for reviewing and integrating community contributions:

- **Merged**: [#2078](https://github.com/mw00/project-maya/pull/2078) (RDNA3 WMMA dense prefill + `K2=6/8`, merged in `v1.2.37`)
- **Open**: [#2364](https://github.com/mw00/project-maya/pull/2364) (`MAYA_DS4_READ_SLICE`) · [#2365](https://github.com/mw00/project-maya/pull/2365) (`MAYA_DS4_SHORT_MARK`) · [#2211](https://github.com/mw00/project-maya/pull/2211) · [#2204](https://github.com/mw00/project-maya/pull/2204) · [#2081](https://github.com/mw00/project-maya/pull/2081)

---

## License & Credits

Heartfelt thanks to everyone pushing local LLM inference forward:

- **[`mw00/project-maya`](https://github.com/mw00/project-maya)**: Thank you to the maintainer and contributors for building such an extraordinary heterogeneous MoE engine (root and `src/ds4/` under MIT; `src/qwen4moe/` under its own upstream license terms).
- **[`pepuscz/strix-halo-llm`](https://github.com/pepuscz/strix-halo-llm)**: Special thanks to `pepuscz` for generously sharing Strix Halo / dual-RDNA3 tuning experience, benchmarking methodology, and numerous upstream PRs (`DS4_HELPER`, `DS4_AR2`, `DS4_SETTLE_POOL`, sliced cold-read ideas, and more).
- **DeepSeek team, EXL3 quant authors, and the ROCm / TheRock community**: Thank you for open-weight models, high-quality quantization, and continuously improving AMD tooling.
- All configs, scripts, benchmark JSONs, and docs in this repository are released under the **MIT License**.
