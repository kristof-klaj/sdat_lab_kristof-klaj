#!/usr/bin/env bash

if [[ $# -eq 0 ]]; then
    echo "Usage: ../tdd.sh \"[RED] 2.2 description\"" >&2
    exit 1
fi

if [[ ! -d "tests" ]]; then
    echo "Error: no tests directory found in the current directory." >&2
    exit 1
fi

log_file="./tdd_log.txt"
printf '\n===== %s — %s =====\n' "$*" "$(date '+%Y-%m-%d %H:%M')" | tee -a "$log_file"

printf '%s\n' '--- unittest:' | tee -a "$log_file"
python -m unittest -v 2>&1 | tee -a "$log_file"
unittest_status=${PIPESTATUS[0]}

printf '%s\n' '--- pytest:' | tee -a "$log_file"
python -m pytest -v tests 2>&1 | tee -a "$log_file"
pytest_status=${PIPESTATUS[0]}

if [[ $unittest_status -ne 0 || $pytest_status -ne 0 ]]; then
    exit 1
fi
