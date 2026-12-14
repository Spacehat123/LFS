# Linux-7.1.8 Kernel Configuration Notes (LFS 13.1-systemd — Section 10.3)

- **Target Hardware / VM:**
- **Boot Firmware:** BIOS / UEFI
- **Root Storage Driver:** SATA/AHCI (`/dev/sd*`) / NVMe (`/dev/nvme*`) / VirtIO
- **Base Config Command:** `make mrproper && make defconfig`
- **Saved Config Path:** `/boot/config-7.1.8`
- **Diff Snapshot Command:** `./scripts/diffconfig .config.defconfig .config`

## Mandatory LFS 13.1-systemd Checklist (Verify before `make`)

- [ ] `CONFIG_WERROR=n` (General setup -> Compile the kernel with warnings as errors)
- [ ] `CONFIG_PSI=y`, `CONFIG_PSI_DEFAULT_DISABLED=n`
- [ ] `CONFIG_IKHEADERS=n` (no `cpio` in base LFS)
- [ ] `CONFIG_CGROUPS=y`, `CONFIG_MEMCG=y`, `CONFIG_CGROUP_SCHED=y/m`, `CONFIG_RT_GROUP_SCHED=n`
- [ ] `CONFIG_EXPERT=n`
- [ ] `CONFIG_RELOCATABLE=y`, `CONFIG_RANDOMIZE_BASE=y`
- [ ] `CONFIG_STACKPROTECTOR=y`, `CONFIG_STACKPROTECTOR_STRONG=y`
- [ ] `CONFIG_NET=y`, `CONFIG_INET=y`, `CONFIG_IPV6=y`
- [ ] `CONFIG_UEVENT_HELPER=n`, `CONFIG_DEVTMPFS=y`, `CONFIG_DEVTMPFS_MOUNT=y`, `CONFIG_FW_LOADER_USER_HELPER=n`
- [ ] `CONFIG_DMIID=y`, `CONFIG_SYSFB_SIMPLEFB=y`, `CONFIG_TTY=y`, `CONFIG_LEGACY_TIOCSTI=n`
- [ ] `CONFIG_DRM=y`, `CONFIG_DRM_PANIC=y`, `CONFIG_DRM_PANIC_SCREEN="kmsg"` (not `qr_code`)
- [ ] `CONFIG_DRM_FBDEV_EMULATION=y`, `CONFIG_DRM_SIMPLEDRM=y`, `CONFIG_FRAMEBUFFER_CONSOLE=y`
- [ ] `CONFIG_INOTIFY_USER=y`, `CONFIG_TMPFS=y`, `CONFIG_TMPFS_POSIX_ACL=y`
- [ ] 64-bit x86 order: `PCI` + `PCI_MSI` -> `IOMMU_SUPPORT` + `IRQ_REMAP` -> `X86_X2APIC`
- [ ] NVMe (if `/dev/nvme*`): `CONFIG_BLK_DEV_NVME=y`
- [ ] UEFI (if UEFI boot): `EFI`, `EFI_STUB`, `EFI_PARTITION` (without `PARTITION_ADVANCED`), `VFAT_FS`, `EFIVAR_FS`, `NLS_CODEPAGE_437`, `NLS_ISO8859_1`

## Changed Kernel Options Log

| Symbol (`CONFIG_*`) | Menu Path | Default | Set To | Reason (Systemd / Hardware / BLFS) | Boot Verified? |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |
