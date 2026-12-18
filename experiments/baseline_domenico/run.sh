#!/bin/bash
# baseline_domenico: like baseline16 (same streams, same settings) but with the colleague's freezing list,
# i.e. the forecast engine is trainable. Usage: bash experiments/baseline_domenico/run.sh smoke|full
exec bash "$(dirname "$0")/../common/launch.sh" config/baseline_domenico.yml config/streams/baseline16/ "${1:-smoke}"
