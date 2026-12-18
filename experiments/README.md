# ERA5 (1 deg, daily) -> E-OBS (0.1 deg, daily) fine-tuning experiments

Goal: fine-tune the pre-trained WeatherGenerator model `atmofs03` to downscale daily ERA5 (1 deg)
to daily E-OBS (0.1 deg), to be used later on decadal predictions. All runs are on JUPITER (JSC).

**Status: submitted, no results yet.** See [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md) for what was
submitted and what has been verified. Nothing in this folder describes results that have not been seen.

## Experiments

| Name | Frozen | Streams | Targets | Purpose |
|---|---|---|---|---|
| `baseline_domenico` | colleague's list (forecast engine trainable) | exactly his: `ERA5` (6-hourly) + `dailyEra5` + `EOBS` | all points | exact copy of the colleague's setup (16 mini-epochs, lr 1e-4) |
| `baseline16` | everything except the decoder (forecast engine frozen too) | `dailyEra5` + `EOBS` | all points | baseline for the method below |
| `plain` stage 1 -> stage 2 | stage 1: everything except the decoder; stage 2: nothing | `dailyEra5` + `EOBS` (reader `eobs`) | land only | the method |
| `oro` stage 1 -> stage 2 | as `plain` | as `plain` + elevation as target `geoinfo` | land only | as `plain`, with orography |

Comparisons: `baseline16` vs `plain_s1` (only difference: land-only targets), `plain` vs `oro`
(only difference: elevation), stage 1 vs stage 2.

Common settings: train 1980-2010, validation 2011-2012, daily windows, 16 mini-epochs of 4096
samples, `max_num_targets: -1` (all points), stage 1 lr_max 1e-4, stage 2 lr_max 1e-5.

## Where things are

- `config/baseline16.yml`, `config/config_ap13_train.yml`, `config/eobs_ft_stage1.yml`,
  `config/eobs_ft_stage2.yml`: training configs. They live under `config/` because the launcher
  copies uncommitted files only from there.
- `config/streams/{baseline16,eobs_era5,plain,oro}/`: one folder of stream files per experiment
  (every `.yml` in the folder is loaded as a stream).
- `packages/readers_extra/.../data_reader_eobs.py`: the `eobs` reader (type `eobs`), with
  `drop_nan_points` and static `geoinfo_*` fields. The existing `grep` reader is unchanged.
- `scripts/eobs_make_static.py`: builds the static elevation file needed by `oro`.
- `experiments/<name>/run*.sh`: one command per run; `experiments/common/launch.sh` does the work.

## How to run (JUPITER login node, in the WeatherGenerator checkout)

```bash
# tiny test first (1 mini-epoch of 64 samples, 2 h), then the real run
ACCOUNT=e-ext-2025e01-128 bash experiments/baseline16/run.sh smoke
MAIL_USER=you@example.org ACCOUNT=e-ext-2025e01-128 TIME=12:00:00 bash experiments/baseline16/run.sh full
```

- `plain` / `oro`: `run_s1.sh`, then `STAGE1_RUN_ID=<run id> bash experiments/plain/run_s2.sh full`.
- `ACCOUNT=e-ext-2025e01-128` is the core-hour project of this work; the `weatherai` account only
  allows jobs shorter than 12 h (12 h was rejected, 6 h accepted).
- The launcher prints the run id; results are in `/e/scratch/weatherai/shared_work/{models,results,logs}/<run_id>`.
- Before the first `oro` run: build the static file (`scripts/eobs_make_static.py`).
