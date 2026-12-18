#!/bin/bash
# Common launcher for all fine-tuning experiments (submits a slurm job; run it on the login node).
#
# Usage: launch.sh <config under config/> <streams dir under config/> <smoke|full> [from_run_id]
#   from_run_id defaults to BASE_RUN (atmofs03, the pre-trained model).
#
# Optional environment variables:
#   ACCOUNT=<slurm account>   overrides BUDGET_ACCOUNTS (this project's core hours: e-ext-2025e01-128)
#   TIME=HH:MM:SS             wall time of the job (the weatherai account allows < 12 h, e-ext allows 12 h)
#   CHAIN=N                   chain N consecutive jobs (max 4), each continues from the previous one
#   MAIL_USER=<address>       email when the job ends or fails (not stored in the repo)
#   BASE      your directory in the project (default /e/project1/weatherai/$USER); it must contain
#             WeatherGenerator/ and WeatherGenerator-private/
#   WG, PRIV, BASE_RUN, NODES   override the checkout paths / base model / number of nodes
set -euo pipefail

CONFIG="${1:?config file (relative to WeatherGenerator/, e.g. config/baseline16.yml)}"
STREAMS="${2:?streams directory (relative to WeatherGenerator/, e.g. config/streams/baseline16/)}"
MODE="${3:-smoke}"

BASE="${BASE:-/e/project1/weatherai/$USER}"
WG="${WG:-$BASE/WeatherGenerator}"
PRIV="${PRIV:-$BASE/WeatherGenerator-private}"
BASE_RUN="${BASE_RUN:-atmofs03}"
FROM_RUN="${4:-$BASE_RUN}"
NODES="${NODES:-1}"

export PATH="$PATH:$HOME/.local/bin/"
export UV_CACHE_DIR="${UV_CACHE_DIR:-/e/project1/weatherai/uv_cache_shared}"

[ -f "$WG/$CONFIG" ] || { echo "missing $WG/$CONFIG" >&2; exit 1; }
[ -d "$WG/$STREAMS" ] || { echo "missing $WG/$STREAMS" >&2; exit 1; }

OPTS=(streams_directory="$STREAMS")
EXTRA=()
case "$MODE" in
  smoke)
    # tiny test: 1 mini-epoch of 64 samples, short validation, gradient-norm logging (shows what is frozen)
    OPTS+=(training_config.num_mini_epochs=1
           training_config.samples_per_mini_epoch=64
           validation_config.samples_per_mini_epoch=16
           train_logging.log_grad_norms=True)
    EXTRA+=(--no-register --time=02:00:00)
    ;;
  full) ;;
  *) echo "Usage: launch.sh <config> <streams dir> smoke|full [from_run_id]" >&2; exit 1 ;;
esac

if [ -n "${MAIL_USER:-}" ]; then
  EXTRA+=(--mail-type=END,FAIL --mail-user="$MAIL_USER")
fi
if [ -n "${ACCOUNT:-}" ]; then EXTRA+=(--account "$ACCOUNT"); fi
if [ -n "${TIME:-}" ]; then EXTRA+=(--time="$TIME"); fi
if [ -n "${CHAIN:-}" ]; then EXTRA+=(--chain-jobs "$CHAIN"); fi

echo "mode=$MODE  config=$CONFIG  streams=$STREAMS  from_run=$FROM_RUN  wgen_dir=$WG"
cd "$WG"
uv run --project "$PRIV" \
  "$PRIV/hpc/launch-slurm.py" \
  --from-run-id "$FROM_RUN" \
  --wgen-dir "$WG" \
  --config "$CONFIG" \
  --options "${OPTS[@]}" \
  --nodes "$NODES" \
  ${EXTRA[@]+"${EXTRA[@]}"}
