#!/usr/bin/env bash
# Checks the published web after a deploy: main pages answer, and the legal pages are complete.
# Usage: deploy/check-public-site.sh https://onceo.example.com
set -euo pipefail

base="${1:?Usage: $0 <public address>}"
base="${base%/}"

failed=0
for _ in $(seq 1 12); do
  failed=0
  for path in / /rules /legal/terminos /legal/privacidad; do
    if ! page="$(curl -fsSL --max-time 15 "$base$path")"; then
      echo "Not answering yet: $base$path"
      failed=1
      continue
    fi
    if [[ "$path" == /legal/* ]] && grep -q "Texto incompleto" <<<"$page"; then
      echo "::error::$base$path says «Texto incompleto»: complete LEGAL_OWNER, LEGAL_CONTACT_EMAIL and LEGAL_ADDRESS in the server's .env"
      exit 1
    fi
  done
  [ "$failed" = 0 ] && break
  sleep 10
done

if [ "$failed" != 0 ]; then
  echo "::error::The site did not answer at $base"
  exit 1
fi
echo "The site answers and its legal pages are complete: $base"
