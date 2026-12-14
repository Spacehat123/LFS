# LFS 13.1-systemd Book Index & Host Requirements

Source: `LFS-SYSD-BOOK-13.1.pdf` (Published September 1st, 2026 — 344 pages).
Page mapping: `PDF page = Book page + 19` (e.g., Book p.1 = PDF p.20).

## Contents
- [Lookup Usage](#lookup-usage)
- [Host System Requirements (Section 2.2)](#host-system-requirements-section-22)
- [Complete Table of Contents](#complete-table-of-contents)

## Lookup Usage

Extract any section verbatim using `pdftotext -layout` via:
```bash
python3 scripts/lfs_book.py --section 8.5
python3 scripts/lfs_book.py --pages 269-276
python3 scripts/lfs_book.py --search "systemd-resolved"
```

## Host System Requirements (Section 2.2)

- **Hardware:** >= 4 CPU cores, >= 8 GB RAM recommended.
- **Kernel:** Linux >= 5.10 with `CONFIG_UNIX98_PTYS=y`.
- **Upper-bound warnings:** GCC > 16.2.0 or Binutils > 2.47 are untested and likely to break the build.
- **Required symlinks:** `/bin/sh -> bash`, `/usr/bin/yacc -> bison` (or wrapper), `/usr/bin/awk -> gawk`.
- **Minimum tool versions:** Bash 3.2, Binutils 2.13.1, Bison 2.7, GNU Coreutils 8.1 (or Uutils Coreutils 0.8), Diffutils 2.8.1, Findutils 4.2.31, Gawk 4.0.1, GCC/G++ 5.4, Grep 2.5.1a, Gzip 1.3.12, M4 1.4.10, Make 4.0, Patch 2.5.4, Perl 5.8.8, Python 3.4, Sed 4.1.5, Tar 1.22, Texinfo 5.0, Xz 5.0.0 (`dosfstools` if creating UEFI ESP).
- Run `bash scripts/version-check.sh` on the host before starting.

## Complete Table of Contents

| Section | Title | Book Page | PDF Page |
|---|---|---|---|
| I | Introduction | 1 | 20 |
| 1 | Introduction | 2 | 21 |
| 1.1 | How to Build an LFS System | 2 | 21 |
| 1.2 | What's new since the last release | 2 | 21 |
| 1.3 | Changelog | 4 | 23 |
| 1.4 | Resources | 9 | 28 |
| 1.5 | Help | 10 | 29 |
| II | Preparing for the Build | 12 | 31 |
| 2 | Preparing the Host System | 13 | 32 |
| 2.1 | Introduction | 13 | 32 |
| 2.2 | Host System Requirements | 13 | 32 |
| 2.3 | Building LFS in Stages | 16 | 35 |
| 2.4 | Creating a New Partition | 17 | 36 |
| 2.5 | Creating a File System on the Partition | 19 | 38 |
| 2.6 | Setting the $LFS Variable and the Umask | 20 | 39 |
| 2.7 | Mounting the New Partition | 21 | 40 |
| 3 | Packages and Patches | 23 | 42 |
| 3.1 | Introduction | 23 | 42 |
| 3.2 | All Packages | 24 | 43 |
| 3.3 | Needed Patches | 33 | 52 |
| 4 | Final Preparations | 35 | 54 |
| 4.1 | Introduction | 35 | 54 |
| 4.2 | Creating a Limited Directory Layout in the LFS Filesystem | 35 | 54 |
| 4.3 | Adding the LFS User | 35 | 54 |
| 4.4 | Setting Up the Environment | 36 | 55 |
| 4.5 | About SBUs | 39 | 58 |
| 4.6 | About the Test Suites | 39 | 58 |
| III | Building the LFS Cross Toolchain and Temporary Tools | 41 | 60 |
| 5 | Compiling a Cross-Toolchain | 49 | 68 |
| 5.1 | Introduction | 49 | 68 |
| 5.2 | Binutils-2.47 - Pass 1 | 50 | 69 |
| 5.3 | GCC-16.2.0 - Pass 1 | 52 | 71 |
| 5.4 | Linux-7.1.8 API Headers | 55 | 74 |
| 5.5 | Glibc-2.44 | 56 | 75 |
| 5.6 | Libstdc++ from GCC-16.2.0 | 60 | 79 |
| 6 | Cross Compiling Temporary Tools | 62 | 81 |
| 6.1 | Introduction | 62 | 81 |
| 6.2 | M4-1.4.21 | 63 | 82 |
| 6.3 | Ncurses-6.6 | 64 | 83 |
| 6.4 | Bash-5.3 | 66 | 85 |
| 6.5 | Coreutils-9.11 | 67 | 86 |
| 6.6 | Diffutils-3.12 | 68 | 87 |
| 6.7 | File-5.48 | 69 | 88 |
| 6.8 | Findutils-4.11.0 | 70 | 89 |
| 6.9 | Gawk-5.4.1 | 71 | 90 |
| 6.10 | Grep-3.12 | 72 | 91 |
| 6.11 | Gzip-1.14 | 73 | 92 |
| 6.12 | Make-4.4.1 | 74 | 93 |
| 6.13 | Patch-2.8 | 75 | 94 |
| 6.14 | Sed-4.10 | 76 | 95 |
| 6.15 | Tar-1.35 | 77 | 96 |
| 6.16 | Xz-5.8.3 | 78 | 97 |
| 6.17 | Binutils-2.47 - Pass 2 | 79 | 98 |
| 6.18 | GCC-16.2.0 - Pass 2 | 80 | 99 |
| 7 | Entering Chroot and Building Additional Temporary Tools | 82 | 101 |
| 7.1 | Introduction | 82 | 101 |
| 7.2 | Changing Ownership | 82 | 101 |
| 7.3 | Preparing Virtual Kernel File Systems | 82 | 101 |
| 7.4 | Entering the Chroot Environment | 83 | 102 |
| 7.5 | Creating Directories | 84 | 103 |
| 7.6 | Creating Essential Files and Symlinks | 85 | 104 |
| 7.7 | Gettext-1.0 | 88 | 107 |
| 7.8 | Bison-3.8.2 | 89 | 108 |
| 7.9 | Perl-5.44.0 | 90 | 109 |
| 7.10 | Zlib-1.3.2 | 91 | 110 |
| 7.11 | mpdecimal-4.0.1 | 92 | 111 |
| 7.12 | Python-3.14.7 | 93 | 112 |
| 7.13 | Texinfo-7.3 | 94 | 113 |
| 7.14 | Util-linux-2.42.2 | 95 | 114 |
| 7.15 | Cleaning up and Saving the Temporary System | 96 | 115 |
| IV | Building the LFS System | 98 | 117 |
| 8 | Installing Basic System Software | 99 | 118 |
| 8.1 | Introduction | 99 | 118 |
| 8.2 | Package Management | 100 | 119 |
| 8.3 | Man-pages-6.18 | 104 | 123 |
| 8.4 | Iana-Etc-20260805 | 105 | 124 |
| 8.5 | Glibc-2.44 | 106 | 125 |
| 8.6 | Zlib-1.3.2 | 114 | 133 |
| 8.7 | Bzip2-1.0.8 | 115 | 134 |
| 8.8 | Xz-5.8.3 | 117 | 136 |
| 8.9 | Lz4-1.10.0 | 119 | 138 |
| 8.10 | Zstd-1.5.7 | 120 | 139 |
| 8.11 | File-5.48 | 121 | 140 |
| 8.12 | Readline-8.3 | 122 | 141 |
| 8.13 | Pcre2-10.47 | 124 | 143 |
| 8.14 | M4-1.4.21 | 126 | 145 |
| 8.15 | Bc-7.0.3 | 127 | 146 |
| 8.16 | Flex-2.6.4 | 128 | 147 |
| 8.17 | Tcl-8.6.18 | 129 | 148 |
| 8.18 | Expect-5.45.4 | 131 | 150 |
| 8.19 | DejaGNU-1.6.3 | 133 | 152 |
| 8.20 | Ninja-1.13.2 | 134 | 153 |
| 8.21 | Pkgconf-3.0.5 | 135 | 154 |
| 8.22 | Binutils-2.47 | 136 | 155 |
| 8.23 | GMP-6.3.0 | 139 | 158 |
| 8.24 | MPFR-4.2.2 | 141 | 160 |
| 8.25 | MPC-1.4.1 | 142 | 161 |
| 8.26 | Attr-2.6.0 | 143 | 162 |
| 8.27 | Acl-2.4.0 | 144 | 163 |
| 8.28 | Libcap-2.78 | 145 | 164 |
| 8.29 | Libxcrypt-4.5.2 | 146 | 165 |
| 8.30 | Shadow-4.20.2 | 148 | 167 |
| 8.31 | Gawk-5.4.1 | 152 | 171 |
| 8.32 | GCC-16.2.0 | 153 | 172 |
| 8.33 | Ncurses-6.6 | 159 | 178 |
| 8.34 | Sed-4.10 | 162 | 181 |
| 8.35 | Psmisc-23.7 | 163 | 182 |
| 8.36 | Gettext-1.0 | 164 | 183 |
| 8.37 | Bison-3.8.2 | 166 | 185 |
| 8.38 | Grep-3.12 | 167 | 186 |
| 8.39 | Bash-5.3 | 168 | 187 |
| 8.40 | Libtool-2.6.2 | 170 | 189 |
| 8.41 | GDBM-1.26 | 171 | 190 |
| 8.42 | Gperf-3.3 | 172 | 191 |
| 8.43 | Expat-2.8.3 | 173 | 192 |
| 8.44 | Inetutils-2.8 | 174 | 193 |
| 8.45 | Less-704 | 176 | 195 |
| 8.46 | Perl-5.44.0 | 177 | 196 |
| 8.47 | Autoconf-2.73 | 180 | 199 |
| 8.48 | Automake-1.18.1 | 181 | 200 |
| 8.49 | OpenSSL-4.0.1 | 182 | 201 |
| 8.50 | Libelf from Elfutils-0.195 | 184 | 203 |
| 8.51 | Libffi-3.8.0 | 185 | 204 |
| 8.52 | Sqlite-3530400 | 186 | 205 |
| 8.53 | mpdecimal-4.0.1 | 188 | 207 |
| 8.54 | Python-3.14.7 | 189 | 208 |
| 8.55 | Flit-Core-4.0.2 | 192 | 211 |
| 8.56 | Packaging-26.3 | 193 | 212 |
| 8.57 | Wheel-0.48.0 | 194 | 213 |
| 8.58 | Setuptools-84.0.0 | 195 | 214 |
| 8.59 | Meson-1.12.0 | 196 | 215 |
| 8.60 | Kmod-34.2 | 197 | 216 |
| 8.61 | Coreutils-9.11 | 198 | 217 |
| 8.62 | Diffutils-3.12 | 203 | 222 |
| 8.63 | Findutils-4.11.0 | 204 | 223 |
| 8.64 | Groff-1.24.1 | 205 | 224 |
| 8.65 | GRUB-2.14 | 208 | 227 |
| 8.66 | Gzip-1.14 | 212 | 231 |
| 8.67 | IPRoute2-7.1.0 | 213 | 232 |
| 8.68 | Kbd-2.10.0 | 215 | 234 |
| 8.69 | Libpipeline-1.5.8 | 217 | 236 |
| 8.70 | Make-4.4.1 | 218 | 237 |
| 8.71 | Patch-2.8 | 219 | 238 |
| 8.72 | Tar-1.35 | 220 | 239 |
| 8.73 | Texinfo-7.3 | 221 | 240 |
| 8.74 | Vim-9.2.1025 | 223 | 242 |
| 8.75 | MarkupSafe-3.0.3 | 226 | 245 |
| 8.76 | Jinja2-3.1.6 | 227 | 246 |
| 8.77 | Systemd-261.2 | 228 | 247 |
| 8.78 | D-Bus-1.16.2 | 234 | 253 |
| 8.79 | Man-DB-2.13.1 | 236 | 255 |
| 8.80 | Procps-ng-4.0.7 | 239 | 258 |
| 8.81 | Util-linux-2.42.2 | 241 | 260 |
| 8.82 | E2fsprogs-1.47.4 | 246 | 265 |
| 8.83 | About Debugging Symbols | 249 | 268 |
| 8.84 | Stripping | 249 | 268 |
| 8.85 | Cleaning Up | 251 | 270 |
| 9 | System Configuration | 252 | 271 |
| 9.1 | Introduction | 252 | 271 |
| 9.2 | General Network Configuration | 252 | 271 |
| 9.3 | Overview of Device and Module Handling | 256 | 275 |
| 9.4 | Managing Devices | 259 | 278 |
| 9.5 | Configuring the System Clock | 260 | 279 |
| 9.6 | Configuring the Linux Console | 261 | 280 |
| 9.7 | Configuring the System Locale | 262 | 281 |
| 9.8 | Creating the /etc/inputrc File | 264 | 283 |
| 9.9 | Creating the /etc/shells File | 265 | 284 |
| 9.10 | Systemd Usage and Configuration | 266 | 285 |
| 10 | Making the LFS System Bootable | 269 | 288 |
| 10.1 | Introduction | 269 | 288 |
| 10.2 | Creating the /etc/fstab File | 269 | 288 |
| 10.3 | Linux-7.1.8 | 271 | 290 |
| 10.4 | Using GRUB to Set Up the Boot Process | 277 | 296 |
| 11 | The End | 282 | 301 |
| 11.1 | The End | 282 | 301 |
| 11.2 | Get Counted | 282 | 301 |
| 11.3 | Rebooting the System | 282 | 301 |
| 11.4 | Additional Resources | 283 | 302 |
| 11.5 | Getting Started After LFS | 284 | 303 |
| V | Appendices | 287 | 306 |
| A | Acronyms and Terms | 288 | 307 |
| B | Acknowledgments | 291 | 310 |
| C | Dependencies | 294 | 313 |
| D | LFS Licenses | 309 | 328 |
| D.1 | Creative Commons License | 309 | 328 |
| D.2 | The MIT License | 313 | 332 |
