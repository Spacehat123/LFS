# Systemd Configuration, Kernel 7.1.8 & GRUB Boot Reference (Chapters 9–11)

Source: LFS 13.1-systemd (`LFS-SYSD-BOOK-13.1.pdf`, Book pp. 252–286 / PDF pp. 271–305).
For full section text, run `python3 scripts/lfs_book.py --section <X.Y>`.

## Contents
- [Chapter 9: Network, Hostname, Clock, Console & Locale](#chapter-9-network-hostname-clock-console--locale)
- [Section 9.10: Systemd Usage & Overrides](#section-910-systemd-usage--overrides)
- [Section 10.2: /etc/fstab (Systemd Rules)](#section-102-etcfstab-systemd-rules)
- [Section 10.3: Linux-7.1.8 Kernel Configuration](#section-103-linux-718-kernel-configuration)
- [Section 10.4 & Chapter 11: GRUB-2.14 & Pre-Reboot](#section-104--chapter-11-grub-214--pre-reboot)

## Chapter 9: Network, Hostname, Clock, Console & Locale

- **9.2 Networking (`systemd-networkd` + `systemd-resolved` enabled by default):**
  - Not using `systemd-networkd`? Run `systemctl disable systemd-networkd-wait-online` to avoid boot timeout errors.
  - **Interface naming (9.2.1.1):** `systemd-udevd` does not run in chroot; check real names via `ip link` after boot, or override via `ln -s /dev/null /etc/systemd/network/99-default.link`, custom `.link` (`MACAddress=` + `Name=`), or kernel param `net.ifnames=0`.
  - **Static IP:** `/etc/systemd/network/10-eth-static.network` (`[Match] Name=...`, `[Network] Address=.../24`, `Gateway=...`, `DNS=...`, `Domains=...`).
  - **DHCP:** `/etc/systemd/network/10-eth-dhcp.network` (`[Match] Name=...`, `[Network] DHCP=ipv4`, `[DHCPv4] UseDomains=true`).
  - **`systemd-resolved` (9.2.2):** Remove/do not leave a static `/etc/resolv.conf` if using `systemd-resolved` (it auto-symlinks `/etc/resolv.conf -> /run/systemd/resolve/stub-resolv.conf` on boot when missing). If using a static `/etc/resolv.conf`, run `systemctl disable systemd-resolved`.
  - **`/etc/hostname` (9.2.3):** Short hostname only (not FQDN).
  - **`/etc/hosts` (9.2.4):** Include static `<IP> <FQDN> [aliases]` (omit for DHCP) plus IPv6 `::1 ip6-localhost ip6-loopback`, `ff02::1 ip6-allnodes`, `ff02::2 ip6-allrouters`. Do **not** add `127.0.0.1 localhost` (`nss-myhostname` provides it).
- **9.5 System Clock:** `systemd-timedated` assumes RTC is UTC unless `/etc/adjtime` has `LOCAL` on line 3. `timedatectl` does not work in chroot.
- **9.6 Linux Console:** `/etc/vconsole.conf` (e.g., `FONT=Lat2-Terminus16`, optional `KEYMAP=`). `localectl` does not work in chroot.
- **9.7 System Locale:** `/etc/locale.conf` (`LANG=<ll>_<CC>.<charmap>`), plus `/etc/profile` setting `LANG=C.UTF-8` when `$TERM = linux` and sourcing `/etc/locale.conf` otherwise.
- **9.8–9.9:** Create `/etc/inputrc` and `/etc/shells`.

## Section 9.10: Systemd Usage & Overrides

- **9.10.2–9.10.3 `/tmp` on `tmpfs`:** Enabled by default (`tmp.mount`). Disable via `systemctl mask tmp.mount` or override with a `/tmp` entry in `/etc/fstab`.
- **9.10.8 Coredumps:** Cap disk usage in `/etc/systemd/coredump.conf.d/maxuse.conf` (`[Coredump]\nMaxUse=5G`).
- **9.10.9 Long-running processes:** systemd kills user processes on logout (`KillUserProcesses=yes`). Keep background `tmux`/`screen` alive via `loginctl enable-linger <user>` or `KillUserProcesses=no` in `/etc/systemd/logind.conf`.

## Section 10.2: /etc/fstab (Systemd Rules)

- **Do NOT add `proc`, `sysfs`, `devtmpfs`, `devpts`, or `/run` to `/etc/fstab`** (systemd mounts them automatically).
- Base template is in `assets/fstab.template`:
  - Root: `/dev/<xxx> / <fff> defaults 1 1`
  - Swap: `/dev/<yyy> swap swap pri=1 0 0`
  - UEFI ESP (must be FAT, never exFAT): `/dev/<zzz> /boot/efi vfat rw,relatime,codepage=437,iocharset=iso8859-1 0 2` (or mount manually only for `grub-install`).
  - For Windows/DOS FS (`vfat`, `ntfs`, `cifs`, `iso9660`, `udf`) on UTF-8 locales, use `utf8` (not `iocharset=utf8`, which breaks case-insensitivity).
  - Multi-disk/NVMe safety (10.4.5): Prefer `PARTUUID=<partuuid>` (`lsblk -o UUID,PARTUUID,PATH,MOUNTPOINT`) over `/dev/sdX`; never use `root=UUID=` without an initramfs.

## Section 10.3: Linux-7.1.8 Kernel Configuration

Start with `make mrproper`, then `make defconfig` (base), then `make menuconfig` (optionally `LANG=<host_LANG> LC_ALL= make menuconfig`). Record edits in `assets/kernel-notes.md`.

- **Core & Systemd Mandatory Symbols:**
  - `CONFIG_WERROR=n`, `CONFIG_EXPERT=n`, `CONFIG_IKHEADERS=n` (no `cpio` in LFS)
  - `CONFIG_PSI=y`, `CONFIG_PSI_DEFAULT_DISABLED=n`
  - `CONFIG_CGROUPS=y`, `CONFIG_MEMCG=y`, `CONFIG_CGROUP_SCHED=y/m`, `CONFIG_RT_GROUP_SCHED=n` (enabled breaks systemd)
  - `CONFIG_RELOCATABLE=y`, `CONFIG_RANDOMIZE_BASE=y`, `CONFIG_STACKPROTECTOR=y`, `CONFIG_STACKPROTECTOR_STRONG=y`
  - `CONFIG_NET=y`, `CONFIG_INET=y`, `CONFIG_IPV6=y`
  - `CONFIG_UEVENT_HELPER=n`, `CONFIG_DEVTMPFS=y`, `CONFIG_DEVTMPFS_MOUNT=y`, `CONFIG_FW_LOADER_USER_HELPER=n`
  - `CONFIG_DMIID=y`, `CONFIG_SYSFB_SIMPLEFB=y`, `CONFIG_TTY=y`, `CONFIG_LEGACY_TIOCSTI=n`
  - `CONFIG_DRM=y`, `CONFIG_DRM_PANIC=y`, `CONFIG_DRM_PANIC_SCREEN="kmsg"` (`qr_code` requires Rust), `CONFIG_DRM_FBDEV_EMULATION=y`, `CONFIG_DRM_SIMPLEDRM=y`, `CONFIG_FRAMEBUFFER_CONSOLE=y`
  - `CONFIG_INOTIFY_USER=y`, `CONFIG_TMPFS=y`, `CONFIG_TMPFS_POSIX_ACL=y`
- **64-bit x86 (select in exact order):** `PCI` + `PCI_MSI` -> `IOMMU_SUPPORT` + `IRQ_REMAP` -> `X86_X2APIC`.
- **32-bit x86:** `CONFIG_HIGHMEM4G=y`.
- **NVMe root:** `CONFIG_BLK_DEV_NVME=y`.
- **UEFI boot:** `EFI`, `EFI_STUB`, `EFI_PARTITION` (do **not** toggle `PARTITION_ADVANCED`), `VFAT_FS`, `EFIVAR_FS`, `NLS_CODEPAGE_437`, `NLS_ISO8859_1`.
- **Install:** `make && make modules_install`, copy `bzImage` -> `/boot/vmlinuz-7.1.8-lfs-13.1-systemd`, `System.map` -> `/boot/System.map-7.1.8`, `.config` -> `/boot/config-7.1.8`, `Documentation` -> `/usr/share/doc/linux-7.1.8`. Run `chown -R 0:0` if keeping kernel source tree. **Never** create `/usr/src/linux` symlink. On later BLFS kernel rebuilds, do not run `make mrproper`.

## Section 10.4 & Chapter 11: GRUB-2.14 & Pre-Reboot

- **BIOS:** `grub-install /dev/sda --target=i386-pc` (requires unformatted BIOS Boot Partition on GPT).
- **UEFI (64-bit):** Mount ESP at `/boot/efi`, run `grub-install --target=x86_64-efi --removable` (writes `EFI/BOOT/BOOTX64.EFI`, avoiding `efibootmgr` dependency; turn off Secure Boot).
- **`/boot/grub/grub.cfg`:** Set `insmod part_gpt`, `insmod ext2`, `set root=(hd0,2)` (or `search --set=root --fs-uuid <fs-uuid>`), `set gfxpayload=1024x768x32`, `linux /boot/vmlinuz-7.1.8-lfs-13.1-systemd root=/dev/sda2 ro` (or `root=PARTUUID=<partuuid> ro`; omit `/boot` prefix if `/boot` is a separate partition). Do not run `grub-mkconfig`.
- **Chapter 11 Pre-Reboot:** Create `/etc/lfs-release`, `/etc/lsb-release`, `/etc/os-release` (Section 11.1), exit chroot, unmount virtual FS (`umount -v $LFS/dev/pts && mountpoint -q $LFS/dev/shm && umount -v $LFS/dev/shm; umount -v $LFS/{dev,run,proc,sys}`), then unmount `$LFS` and reboot.
