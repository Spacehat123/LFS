# Workflow 02: Chroot & System Build (Chapters 7–8)

Read `references/toolchain-and-chroot.md` (Ch 7) and `references/chapter8-packages-and-quirks.md` (Ch 8) before starting.

## Checklist
- [ ] **Step 1 (host `root`):** Set `export LFS=/mnt/lfs && umask 022`. Run `chown --from lfs -R root:root $LFS/{usr,var,etc,tools}` (and `$LFS/lib64` on `x86_64`).
- [ ] **Step 2 (host `root`):** Mount virtual kernel filesystems (7.3: `/dev`, `/dev/pts`, `/proc`, `/sys`, `/run`, `/dev/shm`) and verify with `bash scripts/check-chroot-env.sh`.
- [ ] **Step 3 (host `root` -> chroot):** Enter chroot with Section 7.4 `chroot "$LFS" /usr/bin/env -i ... /bin/bash --login`.
- [ ] **Step 4 (chroot):** Create FHS directories (7.5 — verify `/usr/lib64` does **not** exist), create `/etc/mtab`, `/etc/hosts`, `/etc/passwd`, `/etc/group` (all `systemd-*` accounts + `tester`), run `exec /usr/bin/bash --login`, and initialize `/var/log/{btmp,lastlog,faillog,wtmp}` (7.6).
- [ ] **Step 5 (chroot — Ch 7.7–7.15):** Build `Gettext`, `Bison`, `Perl`, `Zlib`, `mpdecimal`, `Python`, `Texinfo`, `Util-linux`. Then run 7.15.1 cleanup (`rm -rf /usr/share/{info,man,doc}/*`, delete `*.la`, `rm -rf /tools`). Optionally exit, unmount, and back up `$LFS` (7.15.2).
- [ ] **Step 6 (chroot — Ch 8.3–8.82):** Build all packages in exact book order (`python3 scripts/lfs_book.py --section 8.<N>` for exact commands).
  - Do **NOT** skip `make check` on `8.5 Glibc-2.44`, `8.22 Binutils-2.47`, `8.23–8.25 GMP/MPFR/MPC`, or `8.32 GCC-16.2.0`.
  - Verify `8.32 GCC-16.2.0` post-install `tester` ownership fix, symlinks, and dummy compile checks.
  - On `8.77 Systemd-261.2`, apply udev `render`/`sgx` sed, build with meson/ninja, test via `echo 'NAME="Linux From Scratch"' > /etc/os-release && unshare -m ninja test`, install man pages, and run `systemd-machine-id-setup` + `systemctl preset-all`.
- [ ] **Step 7 (chroot — Ch 8.84–8.85):** Optionally strip binaries/libraries using exact LFS 13.1-systemd filenames (`python3 scripts/lfs_book.py --section 8.84`), then clean `/tmp`, delete `*.la`, remove `$(uname -m)-lfs-linux-gnu*`, and `userdel -r tester`.

## Hard Gates
- **NEVER** skip Glibc, Binutils, GMP/MPFR/MPC, or GCC test suites.
- **NEVER** skip `systemd-machine-id-setup` or `systemctl preset-all` in `8.77`.
