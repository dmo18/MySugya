#!/usr/bin/env bash
# Run a slow test suite beside the other CI steps, on its own copy of the checkout.
#
#   scripts/ci_background.sh start <name> <command>   returns at once
#   scripts/ci_background.sh wait <name>              prints the log, exits with the suite's exit code
#
# The copy keeps suites apart: several of them rebuild dist/. A suite that was
# never started, or that ends without an exit code, fails its wait step.
set -euo pipefail
action=$1 name=$2
dir="${RUNNER_TEMP:-/tmp}/ci-background/$name"

case "$action" in
  start)
    rm -rf "$dir"
    mkdir -p "$dir"
    cp -a "$(git rev-parse --show-toplevel)" "$dir/repo"
    # The suite's exit code is written last, by a rename, so a reader never sees half of it.
    CI_DIR="$dir" CI_COMMAND="$3" nohup setsid bash -c '
      cd "$CI_DIR/repo"
      code=0
      bash -eo pipefail -c "$CI_COMMAND" || code=$?
      echo "$code" > "$CI_DIR/exit.part"
      mv "$CI_DIR/exit.part" "$CI_DIR/exit"
    ' > "$dir/log" 2>&1 < /dev/null &
    echo $! > "$dir/pid"
    echo "started $name: $3"
    ;;
  wait)
    [ -f "$dir/pid" ] || { echo "$name was never started"; exit 1; }
    while [ ! -f "$dir/exit" ]; do
      if ! kill -0 "$(cat "$dir/pid")" 2>/dev/null; then
        sleep 1
        [ -f "$dir/exit" ] && break
        cat "$dir/log"
        echo "$name ended without an exit code"
        exit 1
      fi
      sleep 2
    done
    cat "$dir/log"
    code=$(cat "$dir/exit")
    echo "$name finished with exit code $code"
    exit "$code"
    ;;
  *)
    echo "usage: $0 start|wait <name> [command]"
    exit 2
    ;;
esac
