#!/usr/bin/env bash
set -e
cd /e/AI接单/Clawhunt/delivery/work/2489
git add -A
git commit -q -m "WB-SOP-RUN SOP execution page clickable prototype: 6-step list, required-form gating, attachment limits, five step states, conflict/upload-fail/error frames" || true
git branch -M main
TOKEN=$(grep '^password=' tools/_gc.txt | cut -d= -f2-)
git remote remove origin 2>/dev/null || true
git remote add origin "https://liaoyuqing:${TOKEN}@github.com/liaoyuqing/clawhunt-2489-sop-run-prototype.git"
git push -u origin main 2>&1 | sed -E "s#${TOKEN}#***#g"
echo PUSH_EXIT=$?
git log -1 --format=%H
git remote set-url origin "https://github.com/liaoyuqing/clawhunt-2489-sop-run-prototype.git"
