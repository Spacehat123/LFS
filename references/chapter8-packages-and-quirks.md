# Chapter 8 Packages, Build Quirks & Test Suites (LFS 13.1-systemd)

Source: LFS 13.1-systemd (`LFS-SYSD-BOOK-13.1.pdf`, Book pp. 99–251 / PDF pp. 118–270).
All Chapter 8 commands run **inside chroot** as `root`. Always delete extracted source directories after install unless instructed otherwise. For verbatim commands of any package, run `python3 scripts/lfs_book.py --section 8.<N>`.

## Contents
- [Mandatory Test Suites vs Known Ignorable Failures](#mandatory-test-suites-vs-known-ignorable-failures)
- [Package-Specific Patches & Caveats](#package-specific-patches--caveats)
- [Stripping & Final Cleanup (8.83–8.85)](#stripping--final-cleanup-883885)

## Mandatory Test Suites vs Known Ignorable Failures

Book policy (Section 4.6): test suites for **Glibc**, **Binutils**, **GCC**, and **GMP/MPFR/MPC** are critical—do not skip them.

- **8.5 Glibc-2.44 (`make check`):**
  - Known ignorable in chroot: `io/tst-lchmod`; timeouts on slower/high-`-j` hosts (`nss/tst-nss-files-hosts-multi`, `nptl/tst-thread-affinity*` — check `grep "Timed out" $(find -name \*.out)`, retest with `TIMEOUTFACTOR=10 make test t=<name>`); CPU/kernel-dependent (`elf/tst-cpu-features-cpuinfo`, `stdlib/tst-arc4random-thread`, or host kernel > 7.1.8).
- **8.22 Binutils-2.47 (`make -k check`):**
  - Inspect failures (`grep '^FAIL:' $(find -name '*.log')`). Known: `libctf`/`ld-sframe` or minor architecture/host-dependent cases documented in 8.22.1; verify against book section before continuing.
- **8.23–8.25 GMP-6.3.0 / MPFR-4.2.2 / MPC-1.4.1:** Check exact pass counts (`199` tests in GMP; `make check` in MPFR/MPC).
- **8.32 GCC-16.2.0 (`ulimit -s -H unlimited`, `su tester -c "PATH=$PATH make -k check"`):**
  - Known failures from `--enable-default-ssp` / `--enable-default-pie`: `gcc.target/i386/{auto-init-padding-9.c,builtin-memmove-*.c,mem{cpy,set}-pr120683-*.c,pr111657-1.c,pr115102.c,pr116896.c,pr120881-2a.c,pr122343-4a.c,shift-gf2p8affine-2.c}`, `g++.target/i386/{memset-pr108585-1{a,b}.C,mv{,c}-symbols*.C,pr112824-2.C,pr116896-1.C}`, `gcc.dg/ipa/pr122458.c`, `gcc.dg/lto/toplevel-*-asm-*`, `gcc.dg/plugin/crash-test-nested-*.c`, intermittently `g++.dg/gomp/deprecate-1.C`.
- **8.61 Coreutils-9.11:** Run root-only tests first, then `NON_ROOT_USERNAME=tester` tests with `chown -R tester .` and `su tester -c "PATH=$PATH make -k RUN_EXPENSIVE_TESTS=yes check"`.
- **8.77 Systemd-261.2 (`echo 'NAME="Linux From Scratch"' > /etc/os-release && unshare -m ninja test`):**
  - Known chroot failures: `core - systemd:test-namespace`, `test - systemd:test-chase`, `tmpfiles - systemd:test-systemd-tmpfiles`; `test - systemd:test-copy` may time out under heavy parallel I/O (`meson test test-copy` alone passes).

## Package-Specific Patches & Caveats

- **8.5 Glibc-2.44 (p.106):**
  - Patches: `glibc-fhs-1.patch` + `glibc-2.44-upstream_fixes-1.patch`.
  - Flags: `--prefix=/usr --disable-werror --disable-nscd libc_cv_slibdir=/usr/lib --enable-stack-protector=strong --enable-kernel=5.10`.
  - Before `make install`: `touch /etc/ld.so.conf` and `sed '/test-installation/s@$(PERL)@echo not running@' -i ../Makefile`.
  - Post-install: `sed '/RTLDLIST=/s@/usr@@g' -i /usr/bin/ldd`, install locales (`localedef` including `C.UTF-8` or `make localedata/install-locales`), configure systemd `/etc/nsswitch.conf` (`passwd/group/shadow: files systemd`, `hosts: mymachines resolve [!UNAVAIL=return] files myhostname dns`), install `tzdata2026c` (`zoneinfo`, `posix`, `right`, symlink `/etc/localtime`), configure `/etc/ld.so.conf`.
- **8.7 Bzip2-1.0.8 (p.115):** Patch `bzip2-1.0.8-install_docs-1.patch`; build `libbz2.so` via `Makefile-libbz2_so` first, `make clean`, then `make` + `make PREFIX=/usr install`.
- **8.18 Expect-5.45.4 (p.131):** Verify PTYs first (`python3 -c 'from pty import spawn; spawn(["echo", "ok"])'`); patch `expect-5.45.4-gcc15-1.patch`.
- **8.22 Binutils-2.47 (p.136):** Build in `build/`; `--enable-gold` removed in modern LFS, check `8.22` flags (`--enable-ld=default --enable-plugins --enable-shared --disable-werror --enable-64-bit-bfd --enable-new-dtags --with-system-zlib --enable-default-hash-style=gnu`).
- **8.30 Shadow-4.20.2 (p.148):** Disable groups program and man pages (`--disable-groups` or sed out `groups`—verify `8.30` verbatim), enable `yescrypt` hashing, run `pwconv` and `grpconv`, set `passwd root`.
- **8.32 GCC-16.2.0 (p.153):**
  - On `x86_64`: `sed -e '/m64=/s/lib64/lib/' -i.orig gcc/config/i386/t-linux64`.
  - Configure in `build/` with `LD=ld --enable-languages=c,c++ --enable-default-pie --enable-default-ssp --enable-host-pie --enable-targets=all --disable-multilib --disable-bootstrap --disable-fixincludes --with-system-zlib`.
  - Post-install: `chown -v -R root:root $(gcc -print-file-name=include){,-fixed}`, `ln -svr /usr/bin/cpp /usr/lib`, `ln -sv gcc.1 /usr/share/man/man1/cc.1`, `ln -sfvr $(gcc -print-prog-name=liblto_plugin.so) /usr/lib/bfd-plugins/`, run mandatory dummy compile check (`grep 'SEARCH.*/usr/lib'`, `libc.so.6`, `ld-linux-x86-64.so.2`), move `/usr/lib/*gdb.py` to `/usr/share/gdb/auto-load/usr/lib`.
- **8.54 Python-3.14.7 (p.189):** Patch `Python-3.14.7-openssl_4-1.patch`; configure with `--enable-shared --with-system-expat --enable-optimizations --without-static-libpython` (plus `pip` / `/etc/pip.conf` or `--no-index`).
- **8.61 Coreutils-9.11 (p.198):** Patch `coreutils-9.11-i18n-1.patch`; configure with `FORCE_UNSAFE_CONFIGURE=1` and `--enable-no-install-program=kill,uptime`.
- **8.65 GRUB-2.14 (p.208):** Build BIOS (`--disable-efiemu --disable-werror`) and/or 64-bit UEFI (`make clean`, then `--target=x86_64 --with-platform=efi --disable-efiemu --disable-werror`). Also unset `CFLAGS`/`CXXFLAGS`/`LDFLAGS` if set (`unset {C,CPP,CXX,LD}FLAGS`).
- **8.68 Kbd-2.10.0 (p.215):** Patch `kbd-2.10.0-backspace-1.patch`.
- **8.72 Tar-1.35 (p.220):** Patch `tar-1.35-acl_fix-1.patch`.
- **8.77 Systemd-261.2 (p.228):**
  - Requires `8.75 MarkupSafe-3.0.3` and `8.76 Jinja2-3.1.6`.
  - Patch udev rules: `sed -e 's/GROUP="render"/GROUP="video"/' -e 's/GROUP="sgx", //' -i rules.d/50-udev-default.rules.in`.
  - Meson options: `--prefix=/usr --buildtype=release -D default-dnssec=no -D firstboot=false -D install-tests=false -D ldconfig=false -D sysusers=false -D rpmmacrosdir=no -D homed=disabled -D man=disabled -D mode=release -D pamconfdir=no -D dev-kvm-mode=0660 -D nobody-group=nogroup -D sysupdate=disabled -D ukify=disabled -D docdir=/usr/share/doc/systemd-261.2`.
  - Post-install: `ninja install`, unpack `systemd-man-pages-261.2.tar.xz` to `/usr/share/man`, run `systemd-machine-id-setup`, run `systemctl preset-all`.

## Stripping & Final Cleanup (8.83–8.85)

- **8.84 Stripping (p.249, optional):** Must use exact LFS 13.1-systemd versioned `.so` names (`libstdc++.so.6.0.36`, `libbfd-2.47.20260726.so`, `libsframe.so.3.0.0`, `libhistory.so.8.3`, `libncursesw.so.6.6`, etc.) and copy live libraries/binaries to `/tmp` before `strip --strip-unneeded` and `install`. Run `python3 scripts/lfs_book.py --section 8.84` for the exact script.
- **8.85 Cleaning Up (p.251):**
  ```bash
  rm -rf /tmp/{*,.*}
  find /usr/lib /usr/libexec -name \*.la -delete
  find /usr -depth -name $(uname -m)-lfs-linux-gnu\* | xargs rm -rf
  userdel -r tester
  ```
