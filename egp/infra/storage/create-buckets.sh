#!/bin/sh
# Creates the Phase 1 buckets. Safe to re-run: existing buckets are left alone.
#   egp-notices    - published tender notices and tender documents (public once published)
#   egp-documents  - internal procurement records (plans, evaluation reports, minutes)
#   egp-backups    - database dumps; copied to the DR site
# Retention: procurement records are kept at least 7 years (reg 88). Bid storage with
# write-once retention is a Phase 3 item, after electronic submission is lawful (LI-01).
set -eu

MASTER="storage:9333"
for bucket in egp-notices egp-documents egp-backups; do
  if echo "s3.bucket.list" | weed shell -master="$MASTER" 2>/dev/null | grep -qw "$bucket"; then
    echo "exists  $bucket"
  else
    echo "s3.bucket.create -name $bucket" | weed shell -master="$MASTER"
    echo "created $bucket"
  fi
done
