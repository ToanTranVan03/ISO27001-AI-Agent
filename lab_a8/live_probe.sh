#!/bin/sh
# Read-only observations at collection time. Names are fixed, never caller paths.
set -eu
case "$1" in conforming|mixed|nonconforming|incomplete) ;; *) exit 64;; esac
case "$2" in
  A.8.3|A.8.10|A.8.13|A.8.15|A.8.19) ;;
  A.8.1|A.8.2|A.8.5|A.8.7|A.8.8|A.8.9|A.8.12|A.8.16|A.8.17|A.8.20|A.8.22|A.8.24|A.8.32)
    exec python /extended_probe.py probe "$1" "$2" ;;
  *) exit 64;;
esac
root=/lab/live/$1
emit() {
  printf '%s\t' "$1"
  if [ -r "$2" ]; then base64 -w 0 "$2"; else printf 'MISSING'; fi
  printf '\n'
}
value() { printf '%s\t' "$1"; printf '%s' "$2" | base64 -w 0; printf '\n'; }
if [ "$2" = A.8.13 ] || [ "$2" = A.8.15 ]; then
  value observed_at "$(date -u +%Y-%m-%dT%H:%M:%S.%6NZ)"
else
  value observed_at "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
fi
value asset_id "$(hostname)"
case "$2" in
  A.8.3)
    if su -s /bin/sh labworker -c "test -w '$root/data/restricted.txt'"; then rc=0; else rc=$?; fi
    value write_access_rc "$rc"
    value resource_stat "$(stat -c '%a %U %G' "$root/data/restricted.txt")"
    emit access-review.csv "$root/access-review.csv"
    ;;
  A.8.10)
    emit retention.conf "$root/retention.conf"
    emit deletion-receipt "$root/deletion-receipt"
    if [ -e "$root/data/expired-record.txt" ]; then rc=0; else rc=1; fi
    value object_exists_rc "$rc"
    ;;
  A.8.13)
    backup_root="$root/backup-exercise"
    if [ ! -d "$backup_root" ]; then backup_root=$root; fi
    emit backup.dat "$backup_root/backup.dat"
    emit backup.sha256 "$backup_root/backup.sha256"
    emit restored.dat "$backup_root/restored.dat"
    emit backup-receipt.json "$backup_root/backup-receipt.json"
    emit restore-receipt.json "$backup_root/restore-receipt.json"
    ;;
  A.8.15)
    log_root="/lab/a815/$1"
    if [ ! -d "$log_root" ]; then log_root="$root/logs"; fi
    emit application.log "$log_root/application.log"
    emit application.sha256 "$log_root/application.sha256"
    emit application-seal.json "$log_root/application-seal.json"
    value resource_stat "$(stat -c '%a %U %G' "$log_root/application.log")"
    ;;
  A.8.19)
    if su -s /bin/sh labworker -c "test -w '$root/install'"; then rc=0; else rc=$?; fi
    value install_access_rc "$rc"
    value install_stat "$(stat -c '%a %U %G' "$root/install")"
    # Query the package database now; do not reuse a prepared status Boolean.
    printf 'installed.tsv\t'
    dpkg-query -W -f='${Package}\t${Version}\n' | sort | base64 -w 0
    printf '\n'
    emit approved.tsv "$root/approved.tsv"
    ;;
esac
