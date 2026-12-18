#!/bin/bash
# baseline_domenico: exactly the colleague's files (config_ap13_train.yml + streams in config/streams/eobs_era5/).
# Usage: bash experiments/{name}/run.sh smoke|full     (see experiments/common/launch.sh for options)
exec bash "$(dirname "$0")/../common/launch.sh" config/config_ap13_train.yml config/streams/eobs_era5/ "${1:-smoke}"
