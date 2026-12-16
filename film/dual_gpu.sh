#!/usr/bin/env bash
# Run from the repository root, with the rendering environment already activated.
set -eu
mkdir -p build
for gpu in 0 1; do
  CUDA_VISIBLE_DEVICES="$gpu" python -u film/render.py --device CUDA \
    --start "$gpu" --stride 2 "$@" > "build/worker-$gpu.log" 2>&1 &
  pids[$gpu]=$!
done
status=0
for worker in "${pids[@]}"; do
  wait "$worker" || status=1
done
exit "$status"
