# Toolchain, Temporary Tools & Chroot Reference (Chapters 4–7)

Source: LFS 13.1-systemd (`LFS-SYSD-BOOK-13.1.pdf`, Book pp. 35–97 / PDF pp. 54–116).
For full verbatim commands of any section, run `python3 scripts/lfs_book.py --section <X.Y>`.

## Contents
- [Chapter 4: Final Preparations & Environment](#chapter-4-final-preparations--environment)
- [Chapter 5: Cross-Toolchain (Pass 1)](#chapter-5-cross-toolchain-pass-1)
- [Chapter 6: Cross-Compiled Temporary Tools (Pass 2)](#chapter-6-cross-compiled-temporary-tools-pass-2)
- [Chapter 7: Chroot, Virtual Kernel FS & Essential Files](#chapter-7-chroot-virtual-kernel-fs--essential-files)

## Chapter 4: Final Preparations & Environment

- **Partition & Mount (2.6–2.7):** Set `export LFS=/mnt/lfs` and `umask 022` for `root`. Never mount `$LFS` with `nosuid` or `nodev`.
- **Limited Directory Layout (4.2):**
  ```bash
  mkdir -pv $LFS/{etc,var} $LFS/usr/{bin,lib,sbin}
  for i in bin lib sbin; do ln -sv usr/$i $LFS/$i; done
  case $(uname -m) in x86_64) mkdir -pv $LFS/lib64 ;; esac
  mkdir -pv $LFS/tools
  ```
  **Critical:** Never create `$LFS/usr/lib64` or `/usr/lib64`.
- **`lfs` User & Ownership (4.3):**
  ```bash
  groupadd lfs && useradd -s /bin/bash -g lfs -m -k /dev/null lfs
  chown -v lfs $LFS/{usr{,/*},var,etc,tools}
  case $(uname -m) in x86_64) chown -v lfs $LFS/lib64 ;; esac
  ```
- **Host `/etc/bash.bashrc` trap (4.4):** Move `/etc/bash.bashrc` aside before `su - lfs`:
  `[ ! -e /etc/bash.bashrc ] || mv -v /etc/bash.bashrc /etc/bash.bashrc.NOUSE`
- **`~lfs/.bash_profile` & `~lfs/.bashrc` (4.4):**
  ```bash
  cat > ~/.bash_profile << "EOF"
  exec env -i HOME=$HOME TERM=$TERM PS1='\u:\w\$ ' /bin/bash
  EOF
  cat > ~/.bashrc << "EOF"
  set +h
  umask 022
  LFS=/mnt/lfs
  LC_ALL=POSIX
  LFS_TGT=$(uname -m)-lfs-linux-gnu
  PATH=/usr/bin
  if [ ! -L /bin ]; then PATH=/bin:$PATH; fi
  PATH=$LFS/tools/bin:$PATH
  CONFIG_SITE=$LFS/usr/share/config.site
  export LFS LC_ALL LFS_TGT PATH CONFIG_SITE
  EOF
  cat >> ~/.bashrc << "EOF"
  export MAKEFLAGS=-j$(nproc)
  EOF
  ```

## Chapter 5: Cross-Toolchain (Pass 1)

Run **strictly as user `lfs`** in `$LFS/sources`. Delete extracted source dir after each install.

1. **5.2 Binutils-2.47 - Pass 1** (p.50): Build in `build/`. Key flags: `--prefix=$LFS/tools --with-sysroot=$LFS --target=$LFS_TGT --disable-nls --enable-gprofng=no --disable-werror --enable-new-dtags --enable-default-hash-style=gnu`.
2. **5.3 GCC-16.2.0 - Pass 1** (p.52):
   - Unpack `mpfr-4.2.2`, `gmp-6.3.0`, `mpc-1.4.1` inside source tree as `mpfr/`, `gmp/`, `mpc/`.
   - On `x86_64`: `sed -e '/m64=/s/lib64/lib/' -i.orig gcc/config/i386/t-linux64`.
   - Configure in `build/` with `--with-glibc-version=2.44 --with-sysroot=$LFS --with-newlib --without-headers --enable-default-pie --enable-default-ssp --disable-fixincludes --disable-nls --disable-shared --disable-multilib --disable-threads --disable-libatomic --disable-libgomp --disable-libquadmath --disable-libssp --disable-libvtv --disable-libstdcxx --enable-languages=c,c++`.
   - From `build/` after `make install`:
     `cat ../gcc/{limitx,glimits,limity}.h > $($LFS_TGT-gcc -print-file-name=include)/limits.h`
3. **5.4 Linux-7.1.8 API Headers** (p.55): `make mrproper`, `make headers`, `find usr/include -type f ! -name '*.h' -delete`, `cp -rv usr/include $LFS/usr`.
4. **5.5 Glibc-2.44** (p.56):
   - Create `x86_64` loader symlinks in `$LFS/lib64`:
     `ln -sfv ../lib/ld-linux-x86-64.so.2 $LFS/lib64` and `ln -sfv ../lib/ld-linux-x86-64.so.2 $LFS/lib64/ld-lsb-x86-64.so.3`.
   - Apply **both** `glibc-fhs-1.patch` and `glibc-2.44-upstream_fixes-1.patch`.
   - `echo "rootsbindir=/usr/sbin" > configparms`.
   - Configure with `--prefix=/usr --host=$LFS_TGT --build=$(../scripts/config.guess) --disable-nscd libc_cv_slibdir=/usr/lib --enable-kernel=5.10`.
   - `make` (use `-j1` if parallel fails), `make DESTDIR=$LFS install`.
   - Fix `ldd`: `sed '/RTLDLIST=/s@/usr@@g' -i $LFS/usr/bin/ldd`.
   - **Mandatory sanity check** (`dummy.c` -> `$LFS_TGT-gcc` -> `readelf -l a.out | grep ld-linux` -> `/lib64/ld-linux-x86-64.so.2`).
5. **5.6 Libstdc++ from GCC-16.2.0** (p.60): Build in `build/` via `../libstdc++-v3/configure ... --with-gxx-include-dir=/tools/$LFS_TGT/include/c++/16.2.0`, then `rm -v $LFS/usr/lib/lib{stdc++{,exp,fs},supc++}.la`.

## Chapter 6: Cross-Compiled Temporary Tools (Pass 2)

Run **strictly as user `lfs`**. Install with `DESTDIR=$LFS`.
- **6.2–6.16:** `M4-1.4.21`, `Ncurses-6.6`, `Bash-5.3`, `Coreutils-9.11`, `Diffutils-3.12`, `File-5.48`, `Findutils-4.11.0`, `Gawk-5.4.1`, `Grep-3.12`, `Gzip-1.14`, `Make-4.4.1`, `Patch-2.8`, `Sed-4.10`, `Tar-1.35`, `Xz-5.8.3`.
- **6.17 Binutils-2.47 - Pass 2** (p.79):
  - `sed '6031s/$add_dir//' -i ltmain.sh`
  - Configure in `build/` with `--prefix=/usr --build=$(../config.guess) --host=$LFS_TGT --disable-nls --enable-shared --enable-gprofng=no --disable-werror --enable-64-bit-bfd --enable-new-dtags --enable-default-hash-style=gnu`.
  - After `make DESTDIR=$LFS install`: `rm -v $LFS/usr/lib/lib{bfd,ctf,ctf-nobfd,opcodes,sframe}.{a,la}`.
- **6.18 GCC-16.2.0 - Pass 2** (p.80):
  - Unpack `mpfr`, `gmp`, `mpc`; on `x86_64` patch `t-linux64`.
  - Unset any custom optimization env vars before configure.
  - Configure in `build/` with `CXX_FOR_TARGET="$LFS_TGT-gcc -nostdinc++" LDFLAGS_FOR_TARGET=-L$PWD/$LFS_TGT/libgcc target_configargs=gcc_cv_target_thread_file=posix` (plus `--with-build-sysroot=$LFS --enable-default-pie --enable-default-ssp --disable-fixincludes --disable-nls --disable-multilib --disable-libatomic --disable-libgomp --disable-libquadmath --disable-libsanitizer --disable-libssp --disable-libvtv --enable-languages=c,c++`).
  - After `make DESTDIR=$LFS install`: `ln -sv gcc $LFS/usr/bin/cc`.

## Chapter 7: Chroot, Virtual Kernel FS & Essential Files

Run **7.2–7.4 as host `root`** with `LFS=/mnt/lfs` set:
1. **7.2 Ownership:**
   ```bash
   chown --from lfs -R root:root $LFS/{usr,var,etc,tools}
   case $(uname -m) in x86_64) chown --from lfs -R root:root $LFS/lib64 ;; esac
   ```
2. **7.3 Virtual Kernel Filesystems:**
   ```bash
   mkdir -pv $LFS/{dev,proc,sys,run}
   mount -v --bind /dev $LFS/dev
   mount -vt devpts devpts -o gid=5,mode=0620 $LFS/dev/pts
   mount -vt proc proc $LFS/proc
   mount -vt sysfs sysfs $LFS/sys
   mount -vt tmpfs tmpfs $LFS/run
   if [ -h $LFS/dev/shm ]; then
     install -v -d -m 1777 $LFS$(realpath /dev/shm)
   else
     mount -vt tmpfs -o nosuid,nodev tmpfs $LFS/dev/shm
   fi
   ```
3. **7.4 Enter Chroot:**
   ```bash
   chroot "$LFS" /usr/bin/env -i HOME=/root TERM="$TERM" \
     PS1='(lfs chroot) \u:\w\$ ' PATH=/usr/bin:/usr/sbin \
     MAKEFLAGS="-j$(nproc)" TESTSUITEFLAGS="-j$(nproc)" /bin/bash --login
   ```
   `$LFS` is unused inside chroot; `/tools/bin` is intentionally absent from `PATH`.
4. **7.5–7.6 Essential Files & Systemd Accounts (p.84–87):**
   - Create FHS directories (`7.5`), `/etc/mtab -> /proc/self/mounts`, `/etc/hosts`, `/etc/passwd`, `/etc/group` (must include `systemd-journal`, `systemd-network`, `systemd-resolve`, `systemd-timesync`, `systemd-coredump`, `systemd-oom`, `nogroup:x:65534`, and `tester:x:101:101`), then `exec /usr/bin/bash --login`, and initialize `/var/log/{btmp,lastlog,faillog,wtmp}`.
5. **7.7–7.14 Chroot Temp Tools (p.88–95):** `Gettext-1.0`, `Bison-3.8.2`, `Perl-5.44.0`, `Zlib-1.3.2`, `mpdecimal-4.0.1`, `Python-3.14.7`, `Texinfo-7.3`, `Util-linux-2.42.2`.
6. **7.15 Cleanup & Optional Backup (p.96):** Inside chroot run `rm -rf /usr/share/{info,man,doc}/*`, `find /usr/{lib,libexec} -name \*.la -delete`, `rm -rf /tools`. Optionally exit chroot, unmount virtual FS (`$LFS/dev/pts`, `$LFS/{sys,proc,run,dev}`), and tar `$LFS` externally before Chapter 8.
