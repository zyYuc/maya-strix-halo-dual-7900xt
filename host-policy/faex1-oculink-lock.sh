#!/usr/bin/env bash
# FEVM FAEX1 OCuLink (00:02.5) PCIe 4.0 priority / 3.0 fallback lock and ASPM / HDA sleep fix.
#
# Check your own PCIe root port BDFs before installing:
#   lspci -tv | grep -E "744c|1478"
# Disable the single automatic warm-reboot retry with:
#   sudo touch /etc/faex1-oculink-lock.noreboot

set -euo pipefail

MARK="/var/lib/faex1-oculink-lock/warm-retry"
ROOT_PORTS=("0000:00:02.5" "0000:00:03.1")
SIDE_RP="0000:00:02.5"
SIDE_UPSTREAM="0000:c5:00.0"

# Wait up to 15 s for all RX 7900 XT (1002:744c) GPUs to finish amdgpu binding.
mapfile -t DGPUS < <(lspci -Dn | awk '/1002:744c/ {print $1}')
for bdf in "${DGPUS[@]}"; do
    for _ in $(seq 1 30); do
        if [ -r "/sys/bus/pci/devices/$bdf/pp_dpm_pcie" ]; then
            break
        fi
        sleep 0.5
    done
done

# Disable snd_hda_intel runtime power saving (prevents HDMI audio D3hot -> D0 wake from resetting marginal OCuLink links).
[ -w /sys/module/snd_hda_intel/parameters/power_save ] && echo 0 > /sys/module/snd_hda_intel/parameters/power_save || true
[ -w /sys/module/snd_hda_intel/parameters/power_save_controller ] && echo N > /sys/module/snd_hda_intel/parameters/power_save_controller || true

# Walk real sysfs paths (readlink -f resolves device symlinks) bottom-up: pin runtime PM = on and clear ASPM bits (CAP_EXP+0x10 & 0x3).
for rp in "${ROOT_PORTS[@]}"; do
    if [ -e "/sys/bus/pci/devices/$rp" ]; then
        rp_real=$(readlink -f "/sys/bus/pci/devices/$rp")
        mapfile -t CHAIN < <(find "$rp_real" -maxdepth 5 -name "power" -printf "%d %h\n" | sort -rn | awk '{print $2}')
        for devpath in "${CHAIN[@]}"; do
            bdf=$(basename "$devpath")
            [ -w "$devpath/power/control" ] && echo on > "$devpath/power/control" || true
            if setpci -s "$bdf" CAP_EXP+0x10.w >/dev/null 2>&1; then
                setpci -s "$bdf" CAP_EXP+0x10.w=0x0000:0x0003 || true
            fi
        done
    fi
done

# Prefer PCIe 4.0 x4 (16GT/s, EquPhase3+) on the side native OCuLink port when an AMD Navi bridge (1002:1478) is attached.
if lspci -n -s "$SIDE_UPSTREAM" 2>/dev/null | grep -q "1002:1478"; then
    lnk_now=$(lspci -vv -s "$SIDE_RP" | grep "LnkSta:" | head -n 1)
    phy_now=$(lspci -vv -s "$SIDE_RP" | grep "Phy16Sta:" | head -n 1)
    if echo "$lnk_now" | grep -q "Speed 16GT/s" && echo "$lnk_now" | grep -q "Width x4" && echo "$phy_now" | grep -q "EquPhase3+"; then
        echo "[faex1-oculink-lock] $SIDE_RP already at 16GT/s x4 (EquPhase3+), keeping PCIe 4.0."
        rm -f "$MARK"
    else
        setpci -s "$SIDE_RP" 0x278.l=0xffffffff || true
        setpci -s "$SIDE_UPSTREAM" 0x278.l=0xffffffff || true
        setpci -s "$SIDE_RP" CAP_EXP+0x30.w=0x0004:0x000f
        setpci -s "$SIDE_UPSTREAM" CAP_EXP+0x30.w=0x0004:0x000f
        setpci -s "$SIDE_RP" 0x274.l=0x00000001:0x00000001
        setpci -s "$SIDE_RP" CAP_EXP+0x10.w=0x0020:0x0020
        sleep 0.6
        lnk_try=$(lspci -vv -s "$SIDE_RP" | grep "LnkSta:" | head -n 1)
        phy_try=$(lspci -vv -s "$SIDE_RP" | grep "Phy16Sta:" | head -n 1)
        if echo "$lnk_try" | grep -q "Speed 16GT/s" && echo "$lnk_try" | grep -q "Width x4" && echo "$phy_try" | grep -q "EquPhase3+"; then
            echo "[faex1-oculink-lock] $SIDE_RP retrained to 16GT/s x4 (EquPhase3+)."
            rm -f "$MARK"
        else
            up=$(cut -d. -f1 /proc/uptime)
            if [ ! -e "$MARK" ] && [ ! -e /etc/faex1-oculink-lock.noreboot ] && [ "$up" -lt 300 ]; then
                mkdir -p "$(dirname "$MARK")"
                date '+%F %T' > "$MARK"
                sync
                echo "[faex1-oculink-lock] $SIDE_RP not at 16GT/s x4 after retrain (uptime ${up}s): warm reboot once to retry PCIe 4.0."
                systemctl --no-block reboot
                exit 0
            fi
            rm -f "$MARK"
            setpci -s "$SIDE_RP" CAP_EXP+0x30.w=0x0003:0x000f
            setpci -s "$SIDE_RP" CAP_EXP+0x10.w=0x0020:0x0020
            sleep 0.5
            echo "[faex1-oculink-lock] $SIDE_RP fallback locked to 8GT/s x4 (PCIe 3.0)."
        fi
    fi
    lspci -vv -s "$SIDE_RP" | grep -E "LnkCtl:|LnkSta:|LnkCtl2:|Phy16Sta:"
fi

for bdf in 0000:c7:00.1 0000:ca:00.1; do
    if [ -d "/sys/bus/pci/devices/$bdf" ]; then
        echo "[faex1-oculink-lock] $bdf state=$(cat "/sys/bus/pci/devices/$bdf/power_state") ctrl=$(cat "/sys/bus/pci/devices/$bdf/power/control") runtime=$(cat "/sys/bus/pci/devices/$bdf/power/runtime_status")"
    fi
done
