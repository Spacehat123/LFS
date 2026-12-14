# Workflow 01: Host Prep & Cross-Toolchain (Chapters 2–6)

Copy `assets/lfs-progress.md` to a host directory outside `$LFS` to track progress. Read `references/toolchain-and-chroot.md` and `references/packages-and-patches.md` before running commands.

## Checklist
- [ ] **Step 1 (root):** Run `bash scripts/version-check.sh` and fix any missing tool, symlink (`/bin/sh -> bash`, `/usr/bin/yacc -> bison`, `/usr/bin/awk -> gawk`), or GCC > 16.2.0 / Binutils > 2.47 warning.
- [ ] **Step 2 (root):** Create/format LFS partition(s), set `export LFS=/mnt/lfs && umask 022`, mount `$LFS` **without** `nosuid` or `nodev`, and verify `chown root:root $LFS && chmod 755 $LFS`.
- [ ] **Step 3 (root):** Create `$LFS/sources` (`chmod -v a+wt $LFS/sources`), download the 86 tarballs + 8 patches (`references/packages-and-patches.md`), verify `md5sum -c md5sums`, and run `chown root:root $LFS/sources/*`.
- [ ] **Step 4 (root):** Create limited directory layout (4.2 — never `/usr/lib64`), create `lfs` user and transfer ownership (4.3), and move `/etc/bash.bashrc` to `/etc/bash.bashrc.NOUSE` if present.
- [ ] **Step 5 (`lfs` user):** Run `su - lfs`, create `~/.bash_profile` and `~/.bashrc` (`LFS=/mnt/lfs`, `LC_ALL=POSIX`, `LFS_TGT=$(uname -m)-lfs-linux-gnu`, `PATH`, `CONFIG_SITE`, `MAKEFLAGS=-j$(nproc)`), and `source ~/.bash_profile`.
- [ ] **Step 6 (`lfs` user — Ch 5):** Build Pass 1 in exact order: `5.2 Binutils-2.47` -> `5.3 GCC-16.2.0` (with `mpfr`, `gmp`, `mpc`, `t-linux64` sed, and `limits.h` generation from `build/`) -> `5.4 Linux-7.1.8` headers -> `5.5 Glibc-2.44` (`glibc-fhs-1.patch` + `glibc-2.44-upstream_fixes-1.patch` + **mandatory `dummy.c` `readelf` sanity check**) -> `5.6 Libstdc++`.
- [ ] **Step 7 (`lfs` user — Ch 6):** Cross-compile temporary tools (`6.2`–`6.16`), then `6.17 Binutils-2.47 Pass 2` (delete `.{a,la}`) and `6.18 GCC-16.2.0 Pass 2` (`ln -sv gcc $LFS/usr/bin/cc`).

## Hard Gates
- **NEVER** run Chapter 5 or 6 commands as `root`.
- **NEVER** skip the Section 5.5 `dummy.c` dynamic-linker check before moving to Chapter 6.
- Always delete each extracted source directory after installation (`cd $LFS/sources && rm -rf <pkg>`).
