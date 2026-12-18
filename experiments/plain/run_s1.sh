#!/bin/bash
# plain stage 1: everything frozen except the decoder. Usage: bash experiments/plain/run_s1.sh smoke|full
exec bash "$(dirname "$0")/../common/launch.sh" config/eobs_ft_stage1.yml config/streams/plain/ "${1:-smoke}"
