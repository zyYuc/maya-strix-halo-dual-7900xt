#!/usr/bin/env bash
# FEVM FAEX1 (Ryzen AI Max+ 395 / Strix Halo) + 2x RX 7900 XT host power/thermal policy.
# Strategy:
#   - RyzenAdj 90W / 88C + CPU cap 3.6 GHz (powersave + balance_power)
#   - Integrated Radeon 8060S left on DPM auto (avoids wasting power/heat)
#   - Dual RX 7900 XT (PCI ID 0x744c): undervolt -60 mV, MCLK 1350 MHz, compute profile 5, quiet fan curves
#
# IMPORTANT: Fan curves below match specific subsystem IDs (0x1efe:0x001d = Vastarmor RX 7900 XT,
# else = Sapphire RX 7900 XT). Check your own cards with:
#   cat /sys/class/drm/card*/device/{device,subsystem_vendor,subsystem_device}
# before running `apply`.

set -euo pipefail
readonly RYZENADJ="/opt/strix-halo/bin/ryzenadj-5775fc3"
readonly FEVM_CTL="/usr/local/bin/fevm-ctl"
readonly STAPM=90000
readonly FAST=90000
readonly SLOW=90000
readonly APU_SLOW=90000
readonly TCTL_TEMP=88
readonly CPU_MAX_KHZ=3600000
readonly CPU_EPP="balance_power"

set_dgpu_caps() {
    local mode="${1:-min}"
    for c in /sys/class/drm/card*; do
        [ -e "$c/device/device" ] || continue
        local did
        did=$(cat "$c/device/device" 2>/dev/null || true)
        [ "$did" = "0x744c" ] || continue
        for hw in "$c"/device/hwmon/hwmon*; do
            [ -w "$hw/power1_cap" ] || continue
            local target=""
            if [ "$mode" = "min" ] && [ -r "$hw/power1_cap_min" ]; then
                target=$(cat "$hw/power1_cap_min" 2>/dev/null || true)
            elif [ "$mode" = "default" ] && [ -r "$hw/power1_cap_default" ]; then
                target=$(cat "$hw/power1_cap_default" 2>/dev/null || true)
            elif [ "$mode" = "policy" ]; then
                local sub
                sub="$(cat "$c/device/subsystem_vendor" 2>/dev/null || true):$(cat "$c/device/subsystem_device" 2>/dev/null || true)"
                if [ "$sub" = "0x1efe:0x001d" ] && [ -r "$hw/power1_cap_min" ]; then
                    target=$(cat "$hw/power1_cap_min" 2>/dev/null || true)
                elif [ -r "$hw/power1_cap_default" ]; then
                    target=$(cat "$hw/power1_cap_default" 2>/dev/null || true)
                fi
            fi
            [ -n "$target" ] && printf "%s\n" "$target" > "$hw/power1_cap" || true
        done
    done
}

set_dgpu_fans() {
    local mode="${1:-quiet}"
    for c in /sys/class/drm/card*; do
        [ -e "$c/device/device" ] || continue
        local did fc sub
        did=$(cat "$c/device/device" 2>/dev/null || true)
        [ "$did" = "0x744c" ] || continue
        fc="$c/device/gpu_od/fan_ctrl"
        [ -d "$fc" ] || continue
        if [ "$mode" = "reset" ]; then
            for f in acoustic_target_rpm_threshold acoustic_limit_rpm_threshold fan_target_temperature fan_zero_rpm_enable fan_zero_rpm_stop_temperature fan_curve; do
                [ -w "$fc/$f" ] && printf "r\n" > "$fc/$f" 2>/dev/null || true
            done
            continue
        fi
        sub="$(cat "$c/device/subsystem_vendor" 2>/dev/null || true):$(cat "$c/device/subsystem_device" 2>/dev/null || true)"
        if [ "$sub" = "0x1efe:0x001d" ]; then
            # Vastarmor RX 7900 XT (23%..100%): quiet ~1350 target / 1450 limit, 85C target
            printf "1350\n" > "$fc/acoustic_target_rpm_threshold" && printf "c\n" > "$fc/acoustic_target_rpm_threshold" || true
            printf "1450\n" > "$fc/acoustic_limit_rpm_threshold"  && printf "c\n" > "$fc/acoustic_limit_rpm_threshold" || true
            printf "85\n"   > "$fc/fan_target_temperature"        && printf "c\n" > "$fc/fan_target_temperature" || true
            printf "1\n"    > "$fc/fan_zero_rpm_enable"           && printf "c\n" > "$fc/fan_zero_rpm_enable" || true
            printf "58\n"   > "$fc/fan_zero_rpm_stop_temperature" && printf "c\n" > "$fc/fan_zero_rpm_stop_temperature" || true
            for pt in "0 58 23" "1 76 25" "2 88 32" "3 93 42" "4 98 65"; do
                printf "%s\n" "$pt" > "$fc/fan_curve" || true
            done
            printf "c\n" > "$fc/fan_curve" || true
        else
            # Sapphire RX 7900 XT (15%..100%): 80C target / 1650 target / 1780 limit
            printf "1650\n" > "$fc/acoustic_target_rpm_threshold" && printf "c\n" > "$fc/acoustic_target_rpm_threshold" || true
            printf "1780\n" > "$fc/acoustic_limit_rpm_threshold"  && printf "c\n" > "$fc/acoustic_limit_rpm_threshold" || true
            printf "80\n"   > "$fc/fan_target_temperature"        && printf "c\n" > "$fc/fan_target_temperature" || true
            printf "1\n"    > "$fc/fan_zero_rpm_enable"           && printf "c\n" > "$fc/fan_zero_rpm_enable" || true
            printf "58\n"   > "$fc/fan_zero_rpm_stop_temperature" && printf "c\n" > "$fc/fan_zero_rpm_stop_temperature" || true
            for pt in "0 58 22" "1 72 34" "2 80 42" "3 88 48" "4 95 55"; do
                printf "%s\n" "$pt" > "$fc/fan_curve" || true
            done
            printf "c\n" > "$fc/fan_curve" || true
        fi
    done
}

set_dgpu_od() {
    local mode="${1:-apply}"
    for c in /sys/class/drm/card*; do
        [ -e "$c/device/device" ] || continue
        local did
        did=$(cat "$c/device/device" 2>/dev/null || true)
        [ "$did" = "0x744c" ] || continue
        if [ "$mode" = "reset" ]; then
            [ -w "$c/device/pp_od_clk_voltage" ] && { printf "r\n" > "$c/device/pp_od_clk_voltage" && printf "c\n" > "$c/device/pp_od_clk_voltage"; } || true
            [ -w "$c/device/power_dpm_force_performance_level" ] && printf "auto\n" > "$c/device/power_dpm_force_performance_level" || true
        else
            if [ -w "$c/device/pp_od_clk_voltage" ]; then
                printf "vo -60\n" > "$c/device/pp_od_clk_voltage" || true
                printf "m 1 1350\n" > "$c/device/pp_od_clk_voltage" || true
                printf "c\n" > "$c/device/pp_od_clk_voltage" || true
            fi
            if [ -w "$c/device/power_dpm_force_performance_level" ] && [ -w "$c/device/pp_power_profile_mode" ]; then
                printf "manual\n" > "$c/device/power_dpm_force_performance_level" || true
                printf "5\n" > "$c/device/pp_power_profile_mode" || true
            fi
        fi
    done
}

apply() {
    for pol in /sys/devices/system/cpu/cpufreq/policy*; do
        [ -w "$pol/scaling_governor" ] && printf "powersave\n" > "$pol/scaling_governor" || true
        if [ -r "$pol/cpuinfo_min_freq" ] && [ -w "$pol/scaling_min_freq" ]; then
            cat "$pol/cpuinfo_min_freq" > "$pol/scaling_min_freq" || true
        fi
        if [ -r "$pol/cpuinfo_min_freq" ] && [ -r "$pol/cpuinfo_max_freq" ] && [ -w "$pol/scaling_max_freq" ]; then
            local cmin cmax ctarget
            cmin=$(cat "$pol/cpuinfo_min_freq")
            cmax=$(cat "$pol/cpuinfo_max_freq")
            ctarget=$CPU_MAX_KHZ
            [ "$ctarget" -gt "$cmax" ] && ctarget=$cmax
            [ "$ctarget" -lt "$cmin" ] && ctarget=$cmin
            printf "%s\n" "$ctarget" > "$pol/scaling_max_freq" || true
        fi
        [ -w "$pol/energy_performance_preference" ] && printf "%s\n" "$CPU_EPP" > "$pol/energy_performance_preference" || true
    done
    for path in /sys/class/drm/card*/device/power_dpm_force_performance_level; do
        [ -w "$path" ] && printf "auto\n" > "$path" || true
    done
    set_dgpu_caps default
    set_dgpu_od apply
    set_dgpu_fans quiet
    printf "0\n" > /proc/sys/vm/compaction_proactiveness || true
    printf "0\n" > /proc/sys/vm/watermark_boost_factor || true
    printf "1000\n" > /proc/sys/vm/extfrag_threshold || true
    if [ -x "$FEVM_CTL" ]; then
        "$FEVM_CTL" fan curve 20 38 55 || true
        "$FEVM_CTL" tdp 90 || true
    fi
    "$RYZENADJ" --stapm-limit="$STAPM" --fast-limit="$FAST" --slow-limit="$SLOW" --apu-slow-limit="$APU_SLOW" --tctl-temp="$TCTL_TEMP"
}

restore() {
    for pol in /sys/devices/system/cpu/cpufreq/policy*; do
        [ -w "$pol/scaling_governor" ] && printf "powersave\n" > "$pol/scaling_governor" || true
        if [ -r "$pol/cpuinfo_min_freq" ] && [ -w "$pol/scaling_min_freq" ]; then
            cat "$pol/cpuinfo_min_freq" > "$pol/scaling_min_freq" || true
        fi
        if [ -r "$pol/cpuinfo_max_freq" ] && [ -w "$pol/scaling_max_freq" ]; then
            cat "$pol/cpuinfo_max_freq" > "$pol/scaling_max_freq" || true
        fi
        [ -w "$pol/energy_performance_preference" ] && printf "balance_performance\n" > "$pol/energy_performance_preference" || true
    done
    for path in /sys/class/drm/card*/device/power_dpm_force_performance_level; do
        [ -w "$path" ] && printf "auto\n" > "$path" || true
    done
    set_dgpu_caps default
    set_dgpu_fans reset
    set_dgpu_od reset
    "$RYZENADJ" --stapm-limit=90000 --fast-limit=90000 --slow-limit=90000 || true
    if [ -x "$FEVM_CTL" ]; then
        "$FEVM_CTL" fan auto || true
        "$FEVM_CTL" tdp 90 || true
    fi
}

case "${1:-status}" in
    apply) apply ;;
    restore) restore ;;
    status) "$RYZENADJ" --info | head -n 16; [ -x "$FEVM_CTL" ] && "$FEVM_CTL" status || true ;;
    *) echo "Usage: $0 {apply|restore|status}" >&2; exit 1 ;;
esac
