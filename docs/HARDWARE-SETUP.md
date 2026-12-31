# Hardware, Drivers, OCuLink & Thermal Tuning Guide

[English](HARDWARE-SETUP.md) | [简体中文](HARDWARE-SETUP_ZH.md) · [Back to README](../README.md) · [Changelog](../CHANGELOG.md)

Exact hardware models, PCIe topology, driver stack, OCuLink troubleshooting fixes, and thermal/fan/TIM measurements for **FEVM FAEX1 (Ryzen AI Max+ 395 / 128 GB) + 2× RX 7900 XT 20 GB**.

Companion templates:
- [`host-policy/faex1-oculink-lock.sh`](../host-policy/faex1-oculink-lock.sh) — PCIe 4.0 priority / 3.0 fallback lock, ASPM clear, HDA sleep disable
- [`host-policy/faex1-oculink-lock.service`](../host-policy/faex1-oculink-lock.service) — systemd unit template
- [`host-policy/99-strix-halo.grub.example`](../host-policy/99-strix-halo.grub.example) — sanitized GRUB kernel command line & `modprobe` example
- [`host-policy/strix-host-policy.sh`](../host-policy/strix-host-policy.sh) — 90W/88°C + CPU cap + dual RX 7900 XT undervolt/fan curves

---

## 1. Hardware & Topology

| Component | Model / PCI ID | Link & Notes |
|---|---|---|
| **Host / BIOS** | **FEVM FAEX1** · BIOS `V1.06` | AMD Ryzen AI Max+ 395 (16C/32T, Zen 5) |
| **iGPU helper** | Radeon 8060S (`gfx1151`, `1002:1586`, SubID `1f66:0030`) | `0000:cc:00.0`, `card2`, VBIOS `113-STRXLGEN-001`, 110 GB helper pool |
| **Unified RAM** | 128 GB LPDDR5x (`124 GiB` visible to Linux) | ~229 GB/s measured, Swap `0B`; `crashkernel` removed (`+2.25 GiB`) |
| **dGPU 0 (`card0`)** | **Vastarmor RX 7900 XT 20 GB** (`1002:744c`, SubID `1efe:001d`) | `0000:c7:00.0` ← **Side native OCuLink (root port `00:02.5`) + Minisforum DEG1** (`PI3EQX16612` linear redriver); default `257 W` / min `231 W`, fan floor `23%` |
| **dGPU 1 (`card1`)** | **Sapphire RX 7900 XT 20 GB** (`1002:744c`, SubID `1da2:471e`) | `0000:ca:00.0` ← **Bottom M.2-to-OCuLink (root port `00:03.1`) + ADT-K43SG**; default `265 W` / min `238 W`, fan floor `15%` |
| **External PSU** | **1200W ATX PSU** | Separate 8-pin modular cables per GPU (avoid daisy-chained splitters) |
| **NVMe (`00:03.2`)** | **WD / SanDisk PC SN740 1 TB** (`15b7:5015`) | Bottom M.2 slot (DRAM-less) |

Both dGPUs connect to independent CPU root ports (no PCIe Switch) at **PCIe 4.0 ×4** (`16.0 GT/s ×4`, `EquPhase3+`, measured **`H2D = 7.11 GB/s`, `D2H = 7.15 GB/s`**, `AER = 0`). Always inspect root-port link width via `lspci -vv -s 00:02.5 / 00:03.1` rather than `card*/device/current_link_width` (which reports Navi 31's internal `x16` bridge). Because there is no PCIe Switch, `DS4_AR_P2P=1` provides no speedup here.

---

## 2. OS, Kernel & Driver Stack

| Layer | Version / Notes |
|---|---|
| **OS** | Ubuntu 26.04.1 LTS (Server, Swap `0B`) |
| **Kernel** | `7.0.0-38-generic` (pinned via `apt-mark hold` and `GRUB_DEFAULT`) |
| **Kernel driver** | In-tree `amdgpu` (no DKMS) |
| **Userspace graphics** | `libdrm-amdgpu1 2.4.134` · `Mesa 26.2.4` |
| **ROCm** | **ROCm `10.2.0`** (TheRock `gfx110X` + `gfx1151` merged build, HIP `7.17.26434` / LLVM `24`); supports mixed `gfx1100;gfx1151` out of the box without the old ROCm `7.2.4` `#4781` `rocBLAS` patch |

Additional notes: add the headless service user to `render,video` groups for `/dev/kfd` access, and drain the TTM page pool between large-context restarts (`ttm_left=0`). Full GRUB template: [`host-policy/99-strix-halo.grub.example`](../host-policy/99-strix-halo.grub.example).

---

## 3. Five OCuLink Pitfalls & Fixes

1. **`pcie_aspm=off` leaves BIOS `ASPM L1` enabled**: Linux treats `pcie_aspm=off` as hands-off. Use **`pcie_aspm.policy=performance`** plus `setpci` clearing `CAP_EXP+0x10 & 0x3` (`ASPM Disabled`). Whole-host idle stayed at **`9.0 W`**.
2. **HDMI audio `D3hot -> D0` wakes crash marginal links**: The FAEX1 side OCuLink port routes through an internal M.2/OCuLink mux with read-only Tx preset `0x430 = P4` (0 dB). Idle HDMI audio suspend on `c7:00.1` / `ca:00.1` triggered `device lost from bus!` on wake. Fix: set `snd_hda_intel.power_save=0 snd_hda_intel.power_save_controller=N` in both GRUB and `/etc/modprobe.d/`, and pin `power/control=on` bottom-up using **`readlink -f`** (without `readlink -f`, `find` skips `/sys/bus/pci/devices/*` symlinks).
3. **RX 7900 XT `pp_dpm_pcie` lacks `8.0 GT/s`**: Only `2.5 / 5.0 / 16.0 GT/s` exist. Falling back from Gen4 locks down to `2.5 GT/s` (`0.90 GB/s`) after idle. Fix: [`faex1-oculink-lock.sh`](../host-policy/faex1-oculink-lock.sh) checks `16GT/s x4 (EquPhase3+)`, retrains once, optionally performs at most one warm reboot during cold boot, and hard-locks `8.0 GT/s x4` (`3.57 GB/s`) as fallback.
4. **Cold power-cycle drop, DEG1 inversion, and hot-plug hazard**: Switching off the 1200W PSU sometimes lets BIOS finish POST before the dock finishes waking (~1 s); a single warm `sudo reboot` brings both GPUs up. Minisforum DEG1 power-sync polarity is inverted on non-Minisforum hosts (see the `FOLLOW START / TGX` switches under the baseplate). Never hot-plug OCuLink: power down with `poweroff` → switch off 1200W PSU for 15 s → cable; power up PSU first, host second.
5. **`vo -120 mV` caused dual-GPU bus loss under heavy prefill**: Heavy 10.6K EXL3-2.5 chunk prefill tripped `SMU: bus error` / `device lost from bus!` within 60 ms across both GPUs at `-120 mV` (`AER = 0`). Relaxing to **`vo -60 mV`** (with `MCLK 1350 MHz` and `COMPUTE` profile `5`) resolved it.

---

## 4. Power, Thermals, Fans & TIM Measurements

- **APU (`Ryzen AI Max+ 395 / 8060S`)**: `90 W STAPM/Fast/Slow/APU_Slow`, `Tctl ≤ 88°C`, CPU capped at **`3.6 GHz`** (`powersave` + `balance_power`), 8060S left on **`auto`** (saves ~20 W on 32.7K prefill, `-8.1°C` active CPU, `+81 MHz` 8060S clock; `profile_peak` burned `89.4 W / 81°C` for only `+0.7%`).
- **FAEX1 chassis fans**: Not compatible with `ec-su_axb35`; driven via locked ACPI EC writes (`0x62/0x66`, curve `50°C→20% / 75°C→38% / 100°C→55%`). **Ordering trap**: run `ryzenadj --tctl-temp=88` **after** `fevm-ctl tdp 90`, since `fevm-ctl tdp` resets `Tctl` to `95°C`.
- **Dual RX 7900 XT quiet curves**: `vo -60 mV`, `MCLK 1350 MHz`, `COMPUTE (5)`, `58°C` Zero RPM (`card0` idle `33°C / 11 W`, `card1` idle `32°C / 6 W`). Adjust SubIDs in [`host-policy/strix-host-policy.sh`](../host-policy/strix-host-policy.sh) for your own cards.
- **Sapphire `card1` TIM swap (PTM7950 + Upsiren UTP-8, matched `≥250 W` default-cap runs)**: median core/hotspot/VRAM moved from `67 / 88 / 88°C` → **`67 / 81 / 82°C`** (hotspot **`-7°C`**, VRAM **`-6°C`**; peak hotspot `95 → 84°C`, VRAM `92 → 84°C`), edge-to-hotspot delta dropped to `11–14°C`. Vastarmor `card0` VRAM sits at `70–72°C`, while edge-to-hotspot delta is `27–28°C` (indicative of core paste pump-out; only core PTM7950 replacement is warranted later).
