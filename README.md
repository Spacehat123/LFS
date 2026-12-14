# lfs

Agent skill and host-side CLI toolkit for building **Linux From Scratch 13.1-systemd** (`LFS-SYSD-BOOK-13.1.pdf`).

Without grounded references, coding agents routinely pull outdated LFS 11/12 package versions from training weights, paste SysVinit entries (`proc`, `sysfs`, `devpts`) into systemd `/etc/fstab`, or waste context grepping a 344-page PDF with plain `pdftotext` (which silently strips trailing `-` in commands like `g++ -x c++ -`). This skill pins the build to 13.1-systemd (`GCC-16.2.0`, `Glibc-2.44`, `Binutils-2.47`, `Systemd-261.2`, `Linux-7.1.8`, `GRUB-2.14`) and pairs compact markdown references with host-side verification scripts.

If you are building SysVinit LFS or a different LFS release, do not use these instructions directly.

## Layout

```text
lfs/
├── SKILL.md                             # Agent entrypoint, hard gates, routing table
├── LICENSE                              # MIT License
├── README.md
├── assets/
│   ├── fstab.template                   # Systemd /etc/fstab starter (PARTUUID, optional UEFI ESP)
│   ├── kernel-notes.md                  # Linux-7.1.8 mandatory symbol checklist + diff log
│   └── lfs-progress.md                  # Blank Ch 2-11 status and error log
├── references/
│   ├── book-index.md                    # 186-entry TOC (book -> PDF page) + host minimums
│   ├── packages-and-patches.md          # All 86 tarballs + 8 patches with URLs and MD5s
│   ├── toolchain-and-chroot.md          # Ch 4-7 setup, lfs env, Pass 1/2, chroot mounts
│   ├── chapter8-packages-and-quirks.md  # Ch 8 test rules, known chroot failures, stripping
│   └── systemd-config-and-boot.md       # Ch 9-11 networkd, resolved, fstab, kernel, GRUB
├── scripts/
│   ├── lfs_book.py                      # PDF section/page/search extractor (pdftotext -layout)
│   ├── version-check.sh                 # Section 2.2 host check + GCC/Binutils upper bounds
│   └── check-chroot-env.sh              # Pre-chroot / post-reboot mount & ownership check
└── workflows/
    ├── 01-host-prep-and-toolchain.md    # Ch 2-6
    ├── 02-chroot-and-system-build.md    # Ch 7-8
    ├── 03-systemd-kernel-and-boot.md    # Ch 9-11
    └── 04-reboot-recovery.md            # Interrupted build / chroot ENOENT recovery
```

## Setup

1. Place this folder at `.agents/skills/lfs/` (project-local) or `~/.agents/skills/lfs/` (global).
2. Make sure `bash`, `python3`, and `pdftotext` (`poppler-utils`) are installed on the host.
3. Put `LFS-SYSD-BOOK-13.1.pdf` (not bundled here) in your working directory, in `assets/`, or point to it with `LFS_BOOK_PDF=/path/to/LFS-SYSD-BOOK-13.1.pdf` or `--pdf`. Book pages map as `pdf_page = book_page + 19`.

## Scripts

Run all scripts from the **host**, not inside `chroot` (where the skill directory is unmounted). Invoke them through `bash` or `python3` in case executable bits were stripped.

```bash
# Check host tools, symlinks (sh->bash, yacc->bison, awk->gawk), PTYs, g++, nproc.
# Exits non-zero on any ERROR:; prints WARNING: if ld > 2.47 or gcc/g++ > 16.2.0.
bash scripts/version-check.sh

# Verify $LFS mount options (no nosuid/nodev), $LFS/usr root:root ownership,
# absence of /usr/lib64, virtual kernel filesystems, and dynamic linker readiness.
bash scripts/check-chroot-env.sh --print-mounts

# Extract verbatim sections, book pages, or search hits via pdftotext -layout.
python3 scripts/lfs_book.py --toc --chapter 8
python3 scripts/lfs_book.py --section 8.5
python3 scripts/lfs_book.py --pages 269-275
python3 scripts/lfs_book.py --search "systemd-resolved"
```

## Operational Notes

- Copy `assets/lfs-progress.md` and `assets/kernel-notes.md` to a host directory outside `$LFS` so Chapter 7/8 cleanup or target wipes do not delete your logs.
- Keep user boundaries strict: Ch 2-4 as `root`, Ch 5-6 as `lfs` (never `root`), Ch 7.2-7.4 as `root`, Ch 7.4-11 inside `chroot`.
- Do not skip the Section 5.5 `dummy.c` dynamic-linker check or the Chapter 8 test suites for Glibc, Binutils, GMP/MPFR/MPC, and GCC.

## License

MIT. See [LICENSE](LICENSE). Command sequences and excerpts referenced from `LFS-SYSD-BOOK-13.1.pdf` are covered under the MIT License per Appendix D.2 of Linux From Scratch (Copyright 1999-2026 Gerard Beekmans).
