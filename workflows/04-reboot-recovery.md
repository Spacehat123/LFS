# Workflow 04: Post-Reboot Recovery (Chapters 1–10)

Use when resuming an interrupted LFS 13.1-systemd build after a host reboot or seeing `chroot: failed to run command '/usr/bin/env': No such file or directory` / missing `/dev/pts`.

## Checklist
- [ ] **Step 1 (Diagnose):** Run `bash scripts/check-chroot-env.sh` as host `root` to see which mountpoints, env vars, or linker files are missing.
- [ ] **Step 2 (Set root env & mount `$LFS`):**
  ```bash
  export LFS=/mnt/lfs
  umask 022
  mount -v -t ext4 /dev/<xxx> $LFS   # if not mounted; never use nosuid/nodev
  ```
- [ ] **Step 3 (Branch by stage when rebooted):**
  - **Rebooted in Ch 1–4:** Ensure `LFS=/mnt/lfs` is set for `root`, verify `$LFS` permissions/ownership, resume Ch 4.
  - **Rebooted in Ch 5–6:** Mount `$LFS`, switch to `su - lfs` (verify `echo $LFS $LFS_TGT $PATH`), delete any half-built package directory in `$LFS/sources`, re-extract, and rebuild from the interrupted section.
  - **Rebooted in Ch 7–10:** Stay as host `root` with `LFS=/mnt/lfs`. If interrupted before Section 7.2 finished, re-run `chown --from lfs -R root:root $LFS/{usr,var,etc,tools}` (and `$LFS/lib64`).
- [ ] **Step 4 (Remount virtual kernel filesystems & re-enter chroot — Sections 7.3–7.4):**
  Run `bash scripts/check-chroot-env.sh --print-mounts` and execute the printed Section 7.3–7.4 commands (`mkdir`, `mount --bind /dev`, `devpts`, `proc`, `sysfs`, `tmpfs /run`, `/dev/shm`, then `chroot "$LFS" /usr/bin/env -i ... /bin/bash --login`).
- [ ] **Step 5 (Clean interrupted package):** Inside chroot, delete any partially built source directory in `/sources` before re-extracting and rebuilding that section (`python3 scripts/lfs_book.py --section <X.Y>`).
