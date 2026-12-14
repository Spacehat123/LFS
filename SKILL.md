---
name: lfs
description: Use when building, configuring, or troubleshooting a Linux From Scratch (LFS 13.1-systemd) system, including host version-check.sh verification, cross-toolchain passes, chroot entry, virtual kernel filesystems, Glibc-2.44, GCC-16.2.0, Systemd-261.2, Linux-7.1.8 kernel configuration, /etc/fstab, GRUB-2.14, or resuming after a host reboot.
---

# Linux From Scratch 13.1-systemd Expert

## Overview

**Core principle:** Verify every package version, patch, configure flag, and systemd configuration against the bundled LFS 13.1-systemd book (`assets/LFS-SYSD-BOOK-13.1.pdf`) via `python3 scripts/lfs_book.py` or the references below. Do not guess from memory, do not mix SysVinit LFS conventions into systemd LFS, and do not run plain `pdftotext` without `-layout` (it strips trailing `-` in commands like `g++ -x c++ -`).

This skill applies exclusively to **LFS 13.1-systemd**; if the user is building SysVinit LFS or a different LFS version, flag the mismatch immediately instead of silently applying 13.1-systemd commands.

## Routing & Resources

Resolve `scripts/` and `assets/` paths relative to this skill's directory (even when working in `$LFS/sources`). Run `lfs_book.py`, `version-check.sh`, and `check-chroot-env.sh` from the **host**, not inside `chroot` (where the skill directory is unmounted). The full book PDF is bundled at `assets/LFS-SYSD-BOOK-13.1.pdf` and auto-detected by `scripts/lfs_book.py`; only fall back to `--pdf` / `LFS_BOOK_PDF` or the bundled `references/` files if `pdftotext` is unavailable or the PDF is missing.

| Need | Read / Run |
|---|---|
| Host prep & Ch 5–6 cross-toolchain | [workflows/01-host-prep-and-toolchain.md](workflows/01-host-prep-and-toolchain.md) |
| Ch 7–8 chroot & base system build | [workflows/02-chroot-and-system-build.md](workflows/02-chroot-and-system-build.md) |
| Ch 9–11 systemd, kernel 7.1.8 & GRUB | [workflows/03-systemd-kernel-and-boot.md](workflows/03-systemd-kernel-and-boot.md) |
| Post-reboot `chroot` / mount recovery | [workflows/04-reboot-recovery.md](workflows/04-reboot-recovery.md) |
| Book TOC, page map & host requirements | [references/book-index.md](references/book-index.md) |
| All 86 packages, URLs, MD5s & 8 patches | [references/packages-and-patches.md](references/packages-and-patches.md) |
| Ch 4–7 toolchain, `lfs` env & chroot specs | [references/toolchain-and-chroot.md](references/toolchain-and-chroot.md) |
| Ch 8 package quirks, tests & stripping | [references/chapter8-packages-and-quirks.md](references/chapter8-packages-and-quirks.md) |
| Ch 9–11 systemd, `fstab`, kernel & GRUB | [references/systemd-config-and-boot.md](references/systemd-config-and-boot.md) |
| Bundled LFS 13.1-systemd book PDF | [assets/LFS-SYSD-BOOK-13.1.pdf](assets/LFS-SYSD-BOOK-13.1.pdf) (auto-detected by `scripts/lfs_book.py`) |
| Extract any section verbatim from PDF | `python3 scripts/lfs_book.py --section 8.5` (`--help` for `--toc`, `--pages`, `--search`) |
| Check host prerequisites | `bash scripts/version-check.sh` |
| Diagnose chroot / virtual FS mounts | `bash scripts/check-chroot-env.sh --print-mounts` |
| Track chapter results & errors | Copy [assets/lfs-progress.md](assets/lfs-progress.md) to a host dir outside `$LFS` |
| Starting `/etc/fstab` template | Copy [assets/fstab.template](assets/fstab.template) to `/etc/fstab` in `chroot` |
| Track Linux-7.1.8 `.config` changes | Copy [assets/kernel-notes.md](assets/kernel-notes.md) to a host dir outside `$LFS` |

## Non-Negotiable Rules

1. **Enforce build user boundaries:** Ch 2–4 as `root` (with `$LFS` set); Ch 5–6 **strictly as `lfs`** (never `root`); Ch 7.2–7.4 as `root`; Ch 7.4–11 inside `chroot`.
2. **Never create `/usr/lib64`:** Patch `gcc/config/i386/t-linux64` on `x86_64` and pass `libc_cv_slibdir=/usr/lib` to Glibc.
3. **Never skip critical sanity checks or test suites:** Ch 5.5 `dummy.c` `readelf` check, Ch 8.5 Glibc (`make check`), Ch 8.22 Binutils, Ch 8.23–8.25 GMP/MPFR/MPC, and Ch 8.32 GCC (`make -k check` + dummy check).
4. **Always delete extracted source dirs** after installing each package (except retained kernel source with `chown -R 0:0`).
5. **Log build state outside `$LFS`:** Copy `assets/lfs-progress.md` and `assets/kernel-notes.md` to the user's host working directory (never inside `$LFS`, so Chapter 7/8 cleanup or wipes never erase them).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Adding `proc`/`sysfs`/`devpts`/`/run` to `/etc/fstab` | Omit them—systemd mounts virtual filesystems automatically ([assets/fstab.template](assets/fstab.template)). |
| Running `cd ..` before `limits.h` in GCC Pass 1 | Run `cat ../gcc/{limitx,glimits,limity}.h > ...` directly from `build/`. |
| Running `timedatectl` / `localectl` in chroot | Fails without booted systemd; edit `/etc/adjtime`, `/etc/vconsole.conf`, `/etc/locale.conf` directly. |
| Leaving static `/etc/resolv.conf` with `systemd-resolved` | Delete it before rebooting so `systemd-resolved` auto-symlinks its stub, or disable `systemd-resolved`. |
| Using `root=UUID=` in `grub.cfg` without initramfs | Use `root=PARTUUID=<uuid>` (`lsblk -o UUID,PARTUUID,PATH,MOUNTPOINT`) or `/dev/<xxx>`. |
| Running `bash` scripts without interpreter | Always invoke via `bash scripts/...` or `python3 scripts/...`. |

## Red Flags — STOP and Correct

| Excuse | Reality |
|---|---|
| "I'll run Ch 5–6 as `root` carefully to save time" | One unset `$LFS` or `DESTDIR` overwrites host glibc/binutils and bricks the host. Use `su - lfs`. |
| "Skip `version-check.sh`, my distro is modern" | Host GCC > 16.2.0, `dash` as `/bin/sh`, or `mawk` as `awk` breaks builds silently. Run `bash scripts/version-check.sh`. |
| "Skip `dummy.c` or Ch 8 `make check` to go faster" | Toolchain/Glibc/GCC mislinkage only surfaces hours later or causes broken binaries. Always run mandatory checks. |
| "I remember LFS flags/fstab from an older version" | LFS 13.1-systemd uses GCC-16.2.0, Glibc-2.44, Systemd-261.2, Linux-7.1.8, and no virtual FS lines in `fstab`. Verify first. |
