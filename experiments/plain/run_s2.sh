#!/bin/bash
# plain stage 2: continue from the stage 1 run with everything unfrozen and lower lr.
# Usage: STAGE1_RUN_ID=<run id of stage 1> bash experiments/plain/run_s2.sh smoke|full
: "${STAGE1_RUN_ID:?set STAGE1_RUN_ID to the run id of the finished stage 1 run}"
exec bash "$(dirname "$0")/../common/launch.sh" config/eobs_ft_stage2.yml config/streams/plain/ "${1:-smoke}" "$STAGE1_RUN_ID"
