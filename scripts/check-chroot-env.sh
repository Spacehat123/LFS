#!/bin/bash
# Read-only pre-flight / post-reboot diagnostic for LFS 13.1-systemd chroot readiness.
# Run with: bash scripts/check-chroot-env.sh [--print-mounts]

set -u

LFS_DIR="${LFS:-/mnt/lfs}"
PRINT_MOUNTS=0
if [ "${1:-}" = "--print-mounts" ]; then
  PRINT_MOUNTS=1
fi

echo "=== LFS 13.1-systemd Chroot Diagnostic ==="
echo "LFS=${LFS:-<UNSET>} (checking $LFS_DIR)"

fail=0

if [ -z "${LFS:-}" ]; then
  echo "WARN: \$LFS is not set in the current environment (Section 2.6/7.2 requires LFS=/mnt/lfs for root)."
fi

if mountpoint -q "$LFS_DIR" 2>/dev/null; then
  opts=$(findmnt -n -o OPTIONS --target "$LFS_DIR" 2>/dev/null || true)
  echo "OK:   $LFS_DIR is mounted ($opts)"
  if echo "$opts" | grep -Eq '\b(nosuid|nodev)\b'; then
    echo "ERR:  $LFS_DIR is mounted with nosuid or nodev (forbidden by Section 2.7)."
    fail=1
  fi
else
  echo "ERR:  $LFS_DIR is NOT a mountpoint (Section 2.7 / 2.3.3)."
  fail=1
fi

for mp in dev dev/pts proc sys run; do
  target="$LFS_DIR/$mp"
  if mountpoint -q "$target" 2>/dev/null; then
    echo "OK:   $target mounted"
  else
    echo "ERR:  $target NOT mounted (Section 7.3)"
    fail=1
  fi
done

if [ -h "$LFS_DIR/dev/shm" ]; then
  shm_target="$LFS_DIR$(readlink -f /dev/shm 2>/dev/null || echo /run/shm)"
  if [ -d "$shm_target" ]; then
    echo "OK:   $LFS_DIR/dev/shm symlink target exists ($shm_target)"
  else
    echo "ERR:  $LFS_DIR/dev/shm symlink target missing ($shm_target)"
    fail=1
  fi
elif mountpoint -q "$LFS_DIR/dev/shm" 2>/dev/null; then
  echo "OK:   $LFS_DIR/dev/shm mounted"
else
  echo "ERR:  $LFS_DIR/dev/shm not mounted/prepared (Section 7.3.2)"
  fail=1
fi

if [ -e "$LFS_DIR/usr" ]; then
  usr_owner=$(stat -c '%U:%G' "$LFS_DIR/usr" 2>/dev/null || echo unknown)
  if [ "$usr_owner" = "root:root" ]; then
    echo "OK:   $LFS_DIR/usr owned by root:root"
  else
    echo "ERR:  $LFS_DIR/usr owned by $usr_owner (expected root:root; run Section 7.2 chown before chroot)"
    fail=1
  fi
else
  echo "ERR:  $LFS_DIR/usr missing"
  fail=1
fi

if [ -e "$LFS_DIR/usr/lib64" ]; then
  echo "ERR:  $LFS_DIR/usr/lib64 exists! LFS 13.1-systemd strictly forbids /usr/lib64 (Section 4.2/7.5.1)."
  fail=1
else
  echo "OK:   $LFS_DIR/usr/lib64 absent"
fi

for req in "$LFS_DIR/usr/bin/env" "$LFS_DIR/bin/bash"; do
  if [ -e "$req" ]; then
    echo "OK:   $req present"
  else
    echo "ERR:  $req missing"
    fail=1
  fi
done

if [ "$(uname -m)" = "x86_64" ]; then
  if [ -e "$LFS_DIR/lib64/ld-linux-x86-64.so.2" ]; then
    echo "OK:   $LFS_DIR/lib64/ld-linux-x86-64.so.2 present"
  else
    echo "ERR:  $LFS_DIR/lib64/ld-linux-x86-64.so.2 missing (causes chroot ENOENT on /usr/bin/env)"
    fail=1
  fi
fi

if [ "$PRINT_MOUNTS" -eq 1 ] || [ "$fail" -ne 0 ]; then
  cat << 'EOF'

--- Recovery / Virtual Kernel FS Mount Commands (run as host root, Sections 7.2-7.4) ---
export LFS=/mnt/lfs
umask 022
# mount -v -t ext4 /dev/<xxx> $LFS   # if $LFS partition is not yet mounted
# chown --from lfs -R root:root $LFS/{usr,var,etc,tools} $([ "$(uname -m)" = "x86_64" ] && echo "$LFS/lib64")  # if Section 7.2 was skipped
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

chroot "$LFS" /usr/bin/env -i   \
    HOME=/root                  \
    TERM="$TERM"                \
    PS1='(lfs chroot) \u:\w\$ ' \
    PATH=/usr/bin:/usr/sbin     \
    MAKEFLAGS="-j$(nproc)"      \
    TESTSUITEFLAGS="-j$(nproc)" \
    /bin/bash --login
EOF
fi

exit "$fail"
