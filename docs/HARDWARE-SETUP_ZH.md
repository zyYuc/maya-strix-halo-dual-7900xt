# 硬件装机、驱动栈、OCuLink 排障与温控指南

[English](HARDWARE-SETUP.md) | [简体中文](HARDWARE-SETUP_ZH.md) · [返回中文主页](../README_ZH.md) · [更新日志](../CHANGELOG_ZH.md)

本文档记录 **FEVM FAEX1（Ryzen AI Max+ 395 / 128 GB）+ 2 × RX 7900 XT 20 GB（双路 OCuLink）** 的实际硬件型号、连接拓扑、驱动版本、OCuLink 排障根治方案以及功耗/温控/导热换料实测数据。

配套脚本与模板：
- [`host-policy/faex1-oculink-lock.sh`](../host-policy/faex1-oculink-lock.sh)：OCuLink 链路锁定与 ASPM / 声卡休眠修复脚本
- [`host-policy/faex1-oculink-lock.service`](../host-policy/faex1-oculink-lock.service)：开机自启 systemd 单元模板
- [`host-policy/99-strix-halo.grub.example`](../host-policy/99-strix-halo.grub.example)：GRUB 内核参数与 `modprobe` 模板
- [`host-policy/strix-host-policy.sh`](../host-policy/strix-host-policy.sh)：90W/88°C + CPU 锁频 + 双卡降压/静音风扇策略

---

## 1. 精确硬件清单与连接拓扑

| 部件 | 实测型号 / PCI ID | 连接方式与备注 |
|---|---|---|
| **主机 / BIOS** | **FEVM FAEX1** · BIOS `V1.06` | AMD Ryzen AI Max+ 395（16C/32T，Zen 5） |
| **核显辅助池** | Radeon 8060S（`gfx1151`，`1002:1586`，SubID `1f66:0030`） | 内置 `0000:cc:00.0`，`card2`，VBIOS `113-STRXLGEN-001`，分配 110 GB 辅助池 |
| **系统内存** | 128 GB LPDDR5x 统一内存（Linux 可见 `124 GiB`） | 实测带宽 ~229 GB/s，Swap `0B`；关闭 `crashkernel` 多释放 `2.25 GiB` |
| **独显 0（`card0`）** | **瀚铠（Vastarmor）RX 7900 XT 20 GB**<br>`1002:744c` · SubID `1efe:001d` · VBIOS `113-APM6278-001` | 挂在 **`0000:c7:00.0`** ← **机身侧面原生 OCuLink（根端口 `00:02.5`）+ 铭凡 DEG1** 扩展坞（板载 `PI3EQX16612` 线性放大器）；默认功耗墙 `257 W` / 最低 `231 W`，风扇下限 `23%` |
| **独显 1（`card1`）** | **蓝宝石（Sapphire）RX 7900 XT 20 GB**<br>`1002:744c` · SubID `1da2:471e` · VBIOS `113-APM6278-001` | 挂在 **`0000:ca:00.0`** ← **底盖 M.2 转 OCuLink（根端口 `00:03.1`）+ ADT-K43SG** 扩展坞；默认功耗墙 `265 W` / 最低 `238 W`，风扇下限 `15%` |
| **外置供电** | **1200W ATX 电源** | 两张独显各自走独立 8-pin 模组线，**勿共用一分二 8-pin 线** |
| **存储（`00:03.2`）** | **WD / SanDisk PC SN740 1 TB NVMe**（`15b7:5015`） | 底盖直连 M.2 槽（DRAM-less），总可用约 `937 GiB` |

```text
CPU Root Complex (Ryzen AI Max+ 395)
 ├─ 00:02.5 (PCIe 4.0 ×4, 16 GT/s) ─ 侧面原生 OCuLink ─ 铭凡 DEG1 ─ 瀚铠 RX 7900 XT (card0 / c7:00.0)
 ├─ 00:03.1 (PCIe 4.0 ×4, 16 GT/s) ─ 底盖 M.2 转接 ─ ADT-K43SG ─ 蓝宝石 RX 7900 XT (card1 / ca:00.0)
 ├─ 00:03.2 (NVMe)                  ─ 底盖 M.2 槽   ─ PC SN740 1 TB
 └─ cc:00.0 (集成)                  ─ Radeon 8060S (card2, 110 GB 统一内存辅助池)
```

> **链路检查要点**：两条独显链路均为 **PCIe 4.0 ×4**（无 PCIe Switch），双向实测 **`H2D = 7.11 GB/s` / `D2H = 7.15 GB/s`**，`AER = 0`。排查真实速率时必须查看**根端口**（`lspci -vv -s 00:02.5` 与 `00:03.1` 的 `LnkSta:`），不要只读显卡端 `/sys/class/drm/card*/device/current_link_width`（后者读到的是 Navi 31 芯片内部桥的 `16`）。由于两张卡直连各自根端口且无 PCIe Switch，`DS4_AR_P2P=1` 在此拓扑下无提速收益。

---

## 2. 系统、内核与驱动栈

| 层级 | 当前实测版本 / 说明 |
|---|---|
| **操作系统** | Ubuntu 26.04.1 LTS（Server，无人值守安装，Swap `0B`） |
| **Linux 内核** | `7.0.0-38-generic`（已 `apt-mark hold` 锁定并固定 `GRUB_DEFAULT`） |
| **内核驱动** | 主线自带 `amdgpu`（未安装额外 DKMS 包） |
| **用户态图形栈** | `libdrm-amdgpu1 2.4.134` · `Mesa 26.2.4` |
| **ROCm 运行库** | **ROCm `10.2.0`**（TheRock `gfx110X` + `gfx1151` 合并包，HIP `7.17.26434` / LLVM `24`）；原生支持 `gfx1100;gfx1151` 混跑，**不再需要**旧版 ROCm `7.2.4` 所需的 `#4781` 手工补丁版 `rocBLAS` |

关键部署细节：
1. **GRUB 大页与链路参数**：完整模板见 [`host-policy/99-strix-halo.grub.example`](../host-policy/99-strix-halo.grub.example)。核心是 `amdgpu.gttsize=126976`、`ttm.pages_limit=32505856`、`ttm.page_pool_size=32505856`（放出 `124 GiB` GTT 池）、`amd_iommu=off` 以及 `amdgpu.ppfeaturemask=0xfff7ffff`（解锁降压/超显存与自定义风扇曲线）。
2. **无头用户权限**：运行推理服务的用户须加入 `render`、`video` 组，否则重启后 `/dev/kfd` 无访问权限。
3. **重启前排空 TTM 页池**：Strix Halo 上连续启停大显存进程时，内核 TTM 页池不会立即归还，二次启动可能因可用内存不足报 OOM。建议在 `ExecStartPre` 或基准脚本前排空 TTM 页池并确认 `ttm_left=0`。

---

## 3. OCuLink 五大踩坑与根治方案

以下 5 个问题均在本机排查中定位到寄存器或内核日志级根因：

### 坑 1：`pcie_aspm=off` 反而保留了 BIOS 默认的 `ASPM L1` 休眠
- **现象与证据**：内核启动参数虽写了 `pcie_aspm=off`，但 `lspci -vv -s 00:02.5` 仍显示 **`ASPM L1 Enabled`**。在 Linux 中 `pcie_aspm=off` 含义是“内核放弃接管 ASPM，沿用 BIOS 默认配置”。
- **根治**：GRUB 改用 **`pcie_aspm.policy=performance`** 主动接管并禁用 ASPM，配合 `faex1-oculink-lock.sh` 通过 `setpci` 清除 `CAP_EXP+0x10` 低 2 位（`ASPM Disabled`）。禁用后整机待机功耗实测仍仅 **`9.0 W`**。

### 坑 2：显卡 HDMI 声卡 `D3hot` 休眠唤醒拉崩边缘链路
- **现象与证据**：FAEX1 侧面原生 OCuLink（`00:02.5`）在主板上多经过一级 M.2/OCuLink 互斥切换电路，且发射预设寄存器 `0x430` 被硬件只读锁死为 `P4`（零补偿），物理信号处于 PCIe 4.0 边缘。待机静置几十秒至两分钟后，显卡附带的 HDMI 声卡（`0000:c7:00.1` / `ca:00.1`）自动进入 `D3hot`，唤醒时触发 `snd_hda_intel: Unable to change power state from D3hot to D0`，紧接着链路从 `Width x4` 断成 `Width x1` 并报 `device lost from bus!`。
- **根治**：
  1. GRUB 参数与 `/etc/modprobe.d/99-amdgpu-hda-nosleep.conf` 双处写入 `snd_hda_intel.power_save=0 snd_hda_intel.power_save_controller=N`；
  2. `faex1-oculink-lock.sh` 使用 **`readlink -f`** 穿透 `/sys/bus/pci/devices/*` 软链接，自下而上将根端口与全部子设备的 `power/control` 设为 `on`（不加 `readlink -f` 时 `find` 会跳过软链接导致设置静默失效）。

### 坑 3：RX 7900 XT `pp_dpm_pcie` 缺 `8.0 GT/s` 档位，退速后死锁 `0.90 GB/s`
- **现象与证据**：`pp_dpm_pcie` 只有 `2.5 GT/s x1`、`5.0 GT/s x4`、`16.0 GT/s x4` 三档，**缺少 `8.0 GT/s`（PCIe 3.0）档位**。一旦开机 4.0 校准超时退回 `8.0 GT/s`，空闲降速到 `2.5 GT/s` 后再次尝试升 `16.0 GT/s` 会重复失败，死锁在 `2.5 GT/s x4`（实测 `0.90 GB/s`）。
- **根治**：启用 [`faex1-oculink-lock.sh`](../host-policy/faex1-oculink-lock.sh) + [`faex1-oculink-lock.service`](../host-policy/faex1-oculink-lock.service)，在服务启动前检测 `00:02.5` 是否处于 `Speed 16GT/s`、`Width x4` 且 `EquPhase3+`：未达标先尝试重训，仍未达标在冷启 300 秒内最多自动热重启 1 次（标记文件防死循环，可 `touch /etc/faex1-oculink-lock.noreboot` 禁用），最终兜底硬锁 `8.0 GT/s x4`（`3.57 GB/s`）。

### 坑 4：冷断电丢双卡、DEG1 启停反相与热插拔禁区
- **断 1200W 总开关后首次开机丢双卡**：外置 ATX 电源唤醒慢于主机 BIOS 自检约 1 秒。无需反复断电，直接热重启（`sudo reboot`）即可正常识别双卡。
- **铭凡 DEG1 信号反相**：DEG1 联动开关按铭凡主机设计（底板下藏有 `FOLLOW START` / `TGX` / `DEBUG` 微动开关），直接配 FAEX1 时先手动按亮底座、再按主机开机键反而会切灭底座电源。
- **上下电与插拔顺序**：**严禁带电热插拔 OCuLink**。
  - 断电/改线：`sudo poweroff` → 关 1200W 总开关等 15 秒 → 插拔；
  - 上电：先开 1200W 外置电源 → 再开主机。

### 坑 5：`vo -120 mV` 激进降压导致重载 Prefill 双卡掉总线
- **现象与证据**：在 EXL3-2.5 重载 10.6K Chunk Prefill 时，原 `vo -120 mV` 在 60 ms 内触发双卡先后报 `SMU: bus error for message: TransferTableSmu2Dram` 与 `device lost from bus!`（掉卡前 `AER` 为 0，排除纯物理错包）。
- **根治**：将全局核心降压从 `vo -120 mV` 放宽至 **`vo -60 mV`**，保持 `MCLK 1350 MHz` 与 `pp_power_profile_mode=5`（`COMPUTE`），长短文重载稳定运行。

---

## 4. 功耗、温控、静音与导热换料实测

完整策略脚本见 [`host-policy/strix-host-policy.sh`](../host-policy/strix-host-policy.sh)。

### 4.1 主机与 APU（Ryzen AI Max+ 395 / Radeon 8060S）

| 项目 | 现役设定 | 实测效果 / 踩坑说明 |
|---|---|---|
| APU 功耗与温度墙 | `STAPM / Fast / Slow / APU_Slow = 90 W`，`Tctl ≤ 88°C` | 避免长期满载高转噪音，同时保留足够热余量 |
| CPU 锁频与调度 | `powersave` + 上限 **`3.6 GHz`** + `EPP = balance_power` | 相比不限频/高 EPP，32.7K Prefill 省 **~20 W**（`56 W → 36 W`），活跃推理 CPU 降温 **`8.1°C`**（`83.9 → 75.8°C`），同封装 8060S 主频反升 **`+81 MHz`**（`2433 → 2514 MHz`）。`EPP=performance` 会令 CPU 飙至 `84–87°C` 并拉高机箱风扇至 `1,950+ RPM` |
| Radeon 8060S 档位 | DPM **`auto`** | `profile_peak` 实测功耗/温度升至 `89.4 W / 81°C` 而总收益仅 `+0.7%`，不划算 |
| FAEX1 机箱双风扇 | `50°C→20% / 75°C→38% / 100°C→55%`（停止服务还原出厂 `20/40/41%`） | 主板不兼容 `ec-su_axb35`，需经 ACPI EC（端口 `0x62/0x66`，写白名单 `0x23–0x25`、`0x29–0x2B`）加 `flock` 互斥锁并写后回读 |
| **执行顺序坑** | `ryzenadj --tctl-temp=88` **必须放在 `fevm-ctl tdp 90` 之后** | `fevm-ctl tdp` 内部会把 `Tctl` 重写回 `95°C`，放错顺序会导致自定义温度墙被静默覆盖 |

### 4.2 双 RX 7900 XT 静音风扇与降压曲线

| 显卡 | 功耗上限 | 核心 / 显存 / 模式 | 零转与风扇曲线（`fan_curve` 点：`温度 PWM%`） | 待机快照（实测） |
|---|---|---|---|---|
| **瀚铠 `card0`**（下限 `23%`） | 默认 `257 W` | `vo -60 mV` · `MCLK 1350 MHz` · `COMPUTE (5)` | `58°C` 零转；目标 `1350` / 上限 `1450 RPM`；`target 85°C`；`58→23, 76→25, 88→32, 93→42, 98→65` | 边缘 `33°C` / 热点 `39°C` / 显存 `44°C` / `11 W` |
| **蓝宝石 `card1`**（下限 `15%`） | 默认 `265 W` | `vo -60 mV` · `MCLK 1350 MHz` · `COMPUTE (5)` | `58°C` 零转；目标 `1650` / 上限 `1780 RPM`；`target 80°C`；`58→22, 72→34, 80→42, 88→48, 95→55` | 边缘 `32°C` / 热点 `37°C` / 显存 `54°C` / `6 W` |

> 不同品牌 7900 XT 的 SubID 与最低风扇占比不同，复用 `strix-host-policy.sh` 前请先用 `cat /sys/class/drm/card*/device/{device,subsystem_vendor,subsystem_device}` 核对自己的卡号。

### 4.3 导热材料换料复比实测（锁定 `≥250 W` 默认功耗墙）

蓝宝石 `card1` 更换 **PTM7950（相变片）+ Upsiren UTP-8（导热泥）** 前后，在相同默认功耗墙（`257 W / 265 W`）+ `vo -60 mV`、`card1` 实际功耗 `≥250 W` 样本下复比：

| 指标 | 换料前 | 换料后 | 变化 |
|---|---:|---:|---:|
| 蓝宝石核心 / 热点 / 显存（中位） | `67 / 88 / 88°C` | `67 / 81 / 82°C` | 热点 **`-7°C`**，显存 **`-6°C`** |
| 蓝宝石热点 / 显存（峰值） | `95 / 92°C` | `84 / 84°C` | 热点 **`-11°C`**，显存 **`-8°C`** |
| 蓝宝石风扇 / 功耗（中位） | `1618 RPM / 256 W` | `1652 RPM / 257 W` | 转速基本持平 |
| 蓝宝石边缘–热点温差 | `21°C` | **`11–14°C`** | 显著收敛 |
| 瀚铠对照卡（未换料，中位） | `热点 90 / 显存 68°C` | `热点 85 / 显存 71°C` | 无恶化；但边缘–热点温差仍达 **`27–28°C`**（`57–58°C` vs `84–86°C`） |

**诊断结论**：瀚铠显存（`70–72°C`）散热正常，边缘–热点温差偏大（`27–28°C`）属核心硅脂泵出特征；后续择机仅单换核心 PTM7950 并检查扣具压力即可，显存导热泥可不动。

---

## 5. 常用链路与温度巡检命令

```bash
# 查看双独显真实 PCIe 根端口速率、ASPM 状态与 4.0 校准阶段
for p in 00:02.5 00:03.1; do
    echo "=== $p ==="
    sudo lspci -vv -s "$p" | grep -E "LnkCap:|LnkCtl:|LnkSta:|Phy16Sta:"
done

# 查看显卡端 PCIe 错题计数（AER 全 0 为正常）
for d in 0000:00:02.5 0000:00:03.1 0000:c7:00.0 0000:ca:00.0; do
    echo "=== $d ==="
    grep -v '^$' /sys/bus/pci/devices/"$d"/aer_dev_* 2>/dev/null || true
done

# 查看本机所有显卡 SubID（修改风扇曲线前核对）
for c in /sys/class/drm/card*; do
    [ -e "$c/device/device" ] && echo "$c: $(cat "$c/device/vendor"):$(cat "$c/device/device") sub=$(cat "$c/device/subsystem_vendor"):$(cat "$c/device/subsystem_device")"
done

# 查看功耗墙与实时温度/风扇转速
sudo /usr/local/sbin/strix-host-policy status
```
