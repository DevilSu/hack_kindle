# <span style="color: #88C0D0;">**Stage 1 Summary: Kindle PW3 Jailbreak, OTA Lock & USB RNDIS Toolchain**</span>

### <span style="color: #81A1C1;">**Filename:** `summary.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Subproject**</span> | `jailbreak_and_toolchain` (`Stage 1`) |
| <span style="color: #EBCB8B;">**Completed**</span> | `2026-11-29 19:24:09 PST` |
| <span style="color: #EBCB8B;">**Parent Plan / Phase**</span> | [overall.md](../overall.md) / [phase_1.md](phase_1.md) |
| <span style="color: #EBCB8B;">**Evidence Archive**</span> | [backup_evidences.md](backup_evidences.md) |
| <span style="color: #EBCB8B;">**Status**</span> | <span style="color: #A3BE8C;">**Completed & Verified (`4/4` Steps PASSED)**</span> |

---

## <span style="color: #88C0D0;">**1. Verified Hardware & Network Reference**</span>

| Parameter | Verified Value (`2026-11-29`) | Notes / Source |
| :--- | :--- | :--- |
| **Device & Codename** | `PaperWhite 3` (`deviceId=513`, `Muscat` on `Wario`) | `fbink -e` + `0G1` serial prefix |
| **Kernel & Firmware** | `Linux kindle 3.0.35-lab126 armv7l` / `Kindle 5.13.7 (~~otaVersion~~)` | Locked (`otaupd.bck`, `otav3.bck`) |
| **Jailbreak Stack** | `WinterBreak v2.1.0` (`jb.sh` / `KMC v2.6.0`), `PEKI v1.0`, `MRPI`, `USBNetwork 0.22.N` | `JAILBROKEN.txt` present; `0` `.bin` left in `mrpackages/` |
| **Memory & Battery** | `502 MB` RAM (`27 MB` free / `148 MB` cached), `98%` (`4.20 V`, `25` cycles, `1408 mAh`) | `max77696-battery` (`voltage_now` reports mV) |
| **Framebuffer (`mxc_epdc_fb`)** | `1072 x 1448` (`lineLength=1088`, `8 BPP`, `300 DPI`, `canHWInvert=1`) | `/mnt/us/usbnet/bin/fbink` (`v1.25.0-179-gacf31a3`) |
| **Wired USB RNDIS (`g_ether`)** | Host `192.168.15.201/24` (`Kindle-Direct`) <-> Kindle `192.168.15.244` | `0.272–0.434 ms` avg ICMP RTT; `BatchMode=yes` Ed25519 SSH |

---

## <span style="color: #88C0D0;">**2. Mandatory Operational SOPs for Stage 2+**</span>

1. **Exiting USB Mass Storage Mode on Linux:** `umount` alone leaves `volumd` showing USB Drive Mode; always run `sync && sudo umount /media/$USER/Kindle && sudo eject /dev/sda` before unplugging.
2. **Toggling `USBNetwork` vs. USB Mass Storage:** Always unplug the Micro-USB cable before toggling `* Toggle USBNetwork *` in `KUAL` (or running `;un`), then reconnect once switched.
3. **OpenSSH Inside Namespace Sandboxes:** Always pass `-F /dev/null` when running automated host `ssh` commands inside user-namespace sandboxes so `/etc/ssh/ssh_config.d/*` ownership checks never reject valid connections.
4. **Factory Reset / Firmware Safety:** Never run a factory reset or manual `.bin` update before running `Restore` inside `KUAL` -> `renameotabin`.
