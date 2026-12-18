#!/bin/bash
# baseline16: colleague's setting (16 mini-epochs, lr 1e-4) with everything frozen except the decoder, daily ERA5 input only.
# Usage: bash experiments/{name}/run.sh smoke|full     (see experiments/common/launch.sh for options)
exec bash "$(dirname "$0")/../common/launch.sh" config/baseline16.yml config/streams/baseline16/ "${1:-smoke}"
