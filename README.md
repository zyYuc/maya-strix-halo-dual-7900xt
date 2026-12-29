# Maya Strix Halo + 双 RX 7900 XT 调优配方与实测

> 基于 **FEVM FAEX1（Ryzen AI Max+ 395 / 128 GB）+ 2 × RX 7900 XT 20 GB（OCuLink PCIe 4.0 ×4）+ Radeon 8060S（110 GB 辅助池）**，运行 **DeepSeek-V4.1-Flash-1214 EXL3-2.5 bpw**（512K 上下文 + DSpark 投机解码）。
>
> 魔改引擎分支：[`zyYuc/project-maya@strix-halo-xt`](https://github.com/zyYuc/project-maya/tree/strix-halo-xt)（ROCm `10.2.0`）· 所有性能数字均为本机实测，原始 JSON 均在 [`bench/`](bench/) 目录。

---

## 硬件与软件底座

| 部件 | 实测规格 |
|---|---|
| 主机 / CPU | FEVM FAEX1 · AMD Ryzen AI Max+ 395（16C/32T，日常策略锁 `3.6 GHz + balance_power`） |
| 统一内存 | 128 GB LPDDR5x（实测带宽 ~229 GB/s，零 Swap / zram） |
| 双独显（TP2） | 2 × RX 7900 XT 20 GB（`gfx1100`，独立 OCuLink PCIe 4.0 ×4，~7.2 GB/s，无 Switch），常驻 ~2,480 个热专家 |
| 核显辅助池 | Radeon 8060S（`gfx1151`，DPM `auto`），常驻 110 GB 辅助池 |
| 存储 / 权重 | 1 TB NVMe · `DeepSeek-V4.1-Flash-1214 EXL3-2.5-derisked`（`--mmap-experts on`） |
| 系统 / 编译 | Ubuntu 26.04.1 LTS（内核 `7.0.0`）· ROCm `10.2.0` |

---

## 核心实测成绩

### 1. 端到端统一冷热基准（同权重 / 冻结只读热度表）

对比 **12-17 初始原版**（`70725c61` + ROCm `7.2.4`）与 **12-27 阶段版**（`ca3a7dcd` + ROCm `10.2.0`），原始数据见 [`bench/unified-compare-20261227.json`](bench/unified-compare-20261227.json)：

| 场景 | 原版 `70725c61` | 阶段版 `ca3a7dcd` | 变化 |
|---|---:|---:|---:|
| 短追问 `+88` 词元（4K 热态原地续写） | 951.0 ms | **578.7 ms** | **耗时 -39.2%** |
| 极短追问 `+4` 词元（4K 热态原地续写） | 104.2 ms | **95.9 ms** | **耗时 -8.0%** |
| 4K 读题（偏冷 / 偏热） | 402.4 / 480.8 tok/s | **454.2 / 487.1 tok/s** | **+12.9% / +1.3%** |
| 20K 读题（偏冷 / 偏热） | 962.6 / 1017.1 tok/s | **1113.0 / 1127.7 tok/s** | **+15.6% / +10.9%** |
| 60K 读题（偏冷 / 偏热） | 1343.7 / 1372.7 tok/s | **1494.2 / 1500.0 tok/s** | **+11.2% / +9.3%**（读盘少 12.8–18.8 GB） |
| 60K 后吐字 Decode（偏冷 / 偏热） | 62.7 / 69.8 tok/s | **85.1 / 95.3 tok/s** | **+35.7% / +36.6%** |

### 2. 12-28 叠加的现役满血项（单独对照数据）

| 优化项 | 核心实测表现 | 质量 / 一致性 | 原始数据 |
|---|---|---|---|
| **`DS4_READ_SLICE=1`**（1 MiB 切片并行读盘） | `2500_cold` **-5.13%**、`8192_cold` **-10.12%**、`8192_warm` **-10.58%**（均 3/3 全胜） | 4 序列 2,600 tok PPL `15.2384 → 15.2384`（`top1=100.00%, KL=0.000000`） | [`read-slice-20261228.json`](bench/read-slice-20261228.json) |
| **`FAST7`**（从 `DS4_PROMPT_FAST` 拆出的 7 个快子开关） | `2500_cold` **-1.83%**、`8192_cold` **-1.69%**、`20480_cold` **-4.23%**（`17.97 → 17.21 s`，`1190.35 tok/s`） | 1,024 tok `ΔPPL=+0.053%`, `top1=96.0%`, `KL=0.006284`（比整包 `0.199` 低 **31.7×**） | [`fast7-speed-20261228.json`](bench/fast7-speed-20261228.json) · [`fast7-ppl-20261228.json`](bench/fast7-ppl-20261228.json) |
| **Turbo 2.0 `b6_p4`**（轻尾专家跳过 `MAX=6, MIN_RANK=2, PROTECT=4,4`） | 三域各 512 tok（`T=0`）加权均速 `61.80 →` **`69.17 tok/s`（+11.93%）**，`ms/round` `44.94 → 42.95`（`-4.43%`）；其中代码生成 `+22.08%`、中文推理 `+10.46%` | `KL=0.00478, ΔPPL=-0.04%` | [`turbo2-rocm102-20261228.json`](bench/turbo2-rocm102-20261228.json) |
| **`DS4_SHORT_MARK=1`**（2–7 词元单窗口保存末词前检查点） | `n=5` 独立重启：4K `restore` **-14.21 ms / -21.85%**（`60/60`），32K `state+750ms` **-14.98 ms / -20.09%**（纯读入 `60/60`） | 两组全词表打分 **`KL=0.00000`**（`96/96` 完全一致） | [`p1-short-followup-20261226.json`](bench/p1-short-followup-20261226.json) |

---

## 为什么快（按贡献排序）

1. **V2 四件套**（`DS4_PREROT_DOWN=1` + `DS4_FUSED_MOE_ACC=1` + `DS4_EXL3_WIN_PREROT=1` + `DS4_LIGHT_BATCH=1`，保留 `MAYA_DS4_PROMPT_LIGHT=64`）：60K 读题 `-5.94%`（破 `1,500 tok/s`）、20K `-4.60%`、8K `-2.62%`。
2. **`DS4_PROMPT_CPU_LIGHT=4` + `DS4_PROMPT_LIGHT_SMALL=64`**：核显池放不下的冷轻专家交 CPU 并行算；`ABBA n=5` 短追问 `56..304` **`-23.47%`**、全 10 档 `-11.19%`、搬运专家减少 **`-55.78%`**。
3. **`DS4_READ_SLICE=1`**：单文件连续 EXL3 专家按 1 MiB 切片多线程并发读盘，8K 冷/热再快 `10%+`（纯无损）。
4. **Turbo 2.0 `b6_p4`**：三域吐字 `+11.9%`（代码 `+22.1%`），`ΔPPL=-0.04%`。
5. **`FAST7` 替代 `DS4_PROMPT_FAST=1`**：锁关有损的 `DS4_PROMPT_FAST` / `DS4_GATE_GEMM` / `DS4_ATTN_BF16=0`，保留 7 个近无损快开关（20K `-4.23%`）。
6. **`DS4_SETTLE_POOL=1` + `DS4_SETTLE_POOL_PROMPT=1024`**：请求空闲时提前把冷专家搬进 8060S 池（源自社区 `pepuscz` 配方），二轮追问读题 `+25.19%`。
7. **`DS4_SHORT_MARK=1` & `DS4_MK_SPLIT_SAMPLE=1`**：极短追问省 14–15 ms（`KL=0`）+ 双卡随机采样并行草稿头。
8. **宿主机功耗/散热策略**：`ryzenadj 90W / 88°C` + `CPU 3.6 GHz + balance_power` + `8060S auto` + 双 RX 7900 XT `-60 mV` 静音曲线（见 [`bench/cpu-gpu-power-split-20261225.json`](bench/cpu-gpu-power-split-20261225.json)），白省 ~20W、活跃推理 CPU 降温 **`8.1°C`**（`83.9 → 75.8°C`），8060S 主频反升 **`+81 MHz`**（`2433 → 2514 MHz`）。

---

## 仓库内容与使用方法

```text
config/server.template.json        # 现役满血启动参数与全量 env 脱敏模板
host-policy/strix-host-policy.sh   # FEVM FAEX1 + 双 RX 7900 XT 功耗/风扇策略脚本
scripts/push-maya-fork.sh          # 推送本地魔改代码到 fork 分支前的自动脱敏与推送脚本
bench/                             # 7 份核心实测原始 JSON 数据
docs/DEAD-ENDS.md                  # 20+ 条已实证无效 / 负收益 / 质量禁区避坑清单
```

### 一键同步自己的魔改代码到 GitHub Fork

```bash
./scripts/push-maya-fork.sh
```

脚本会在推送前自动扫描 `lab-base-70725c61..main` 的代码差异与提交信息，命中私网 IP / 本机路径 / 密钥前缀会直接拦截；通过后推送到 `zyYuc/project-maya:strix-halo-xt`（同时保持 `main` 干净同步官方上游）。

### 已向官方 `mw00/project-maya` 提交的 PR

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

- 本仓库配方、脚本与文档采用 **MIT License**。
- 引擎源码基于 [mw00/project-maya](https://github.com/mw00/project-maya)（根目录与 `src/ds4/` 为 MIT 协议，仅 `src/qwen4moe/` 遵循上游专属贡献条款）。
- 感谢 [`mw00/project-maya`](https://github.com/mw00/project-maya) 作者与社区贡献者（特别是同为 Ryzen AI Max+ 395 玩家的 [`pepuscz`](https://github.com/pepuscz/strix-halo-llm)）。
