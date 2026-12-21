# ERA5 (1 deg, daily) -> E-OBS (0.1 deg, daily) fine-tuning experiments

**Never used the WeatherGenerator or JUPITER? Start with [GETTING_STARTED.md](GETTING_STARTED.md).**

Goal: fine-tune the pre-trained WeatherGenerator model `atmofs03` so that it turns daily ERA5 (1 deg)
into daily E-OBS (0.1 deg), and later use it to downscale decadal predictions (daily, CMCC DPS).
All runs are on JUPITER (JSC). The code is a fork of the ECMWF WeatherGenerator; this branch
(`experiments-eobs`) only adds files, plus one new reader.

Data, periods and variables: [DATA.md](DATA.md).

**Status (2026-12-21): the five jobs submitted on 2026-12-18 all stopped after about a minute at the reader (a missing `stage` argument, fixed in the code); no training has run yet, no results.** What was submitted and
what is verified is in [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md). Nothing here describes results that have not been seen.

## The idea in short

- The pre-trained model already knows the atmosphere. Fine-tuning teaches it a new job: predict E-OBS
  (a **target** only, never an input) from ERA5 (an **input** only).
- "Frozen" parts keep their weights; only the unfrozen parts learn. The model is, in order: input embeddings ->
  `local`/`adapter`/`q_cells`/`global` blocks (the understanding of the atmosphere) -> `forecast_engine`
  -> the decoder (`target_token_engines` and `pred_heads` per target stream), which has to learn the new job.
- Stage 1 trains only the decoder (and the new daily-ERA5 embedding) at lr_max 1e-4. Stage 2 unfreezes
  everything and continues from stage 1 at lr_max 1e-5, so that nothing learned is destroyed.
- "Land only" (`drop_nan_points`): E-OBS has no values over sea; the old setup still asked the model for
  sea points. The new `eobs` reader drops points where all variables are NaN.

## Experiments

| Name | Frozen | Streams | Targets | Purpose |
|---|---|---|---|---|
| `baseline_domenico` | the colleague's list: `global`, `local`, `adapter`, `q_cells`, `latent` (forecast engine **trainable**) | `dailyEra5` + `EOBS` (same folder as `baseline16`) | all points (reader `grep`) | `baseline16` with only the forecast engine unfrozen |
| `baseline16` | `global`, `local`, `adapter`, `q_cells`, `latent`, `forecast_engine` (all except the decoder) | `dailyEra5` + `EOBS` | all points (reader `grep`) | baseline for the method below |
| `plain` stage 1 -> 2 | stage 1: as `baseline16`; stage 2: nothing | `dailyEra5` + `EOBS` (reader `eobs`) | land only | the method |
| `oro` stage 1 -> 2 | as `plain` | as `plain` + elevation as target `geoinfo` | land only | `plain` with orography |

Comparisons: `baseline16` vs `plain` stage 1 (only difference: land-only targets), `plain` vs `oro`
(only difference: elevation), `baseline16` vs `baseline_domenico` (only difference: forecast engine frozen or
trainable), stage 1 vs stage 2 of the same experiment.

### Differences at a glance

Everything not listed is identical in all runs (see "Common settings" below).

| | `baseline_domenico` | `baseline16` | `plain` stage 1 | `plain` stage 2 | `oro` stage 1 | `oro` stage 2 |
|---|---|---|---|---|---|---|
| Starts from | `atmofs03` | `atmofs03` | `atmofs03` | `plain` stage 1 | `atmofs03` | `oro` stage 1 |
| Input streams | `dailyEra5` | `dailyEra5` | `dailyEra5` | `dailyEra5` | `dailyEra5` | `dailyEra5` |
| Target reader | `grep` | `grep` | `eobs` | `eobs` | `eobs` | `eobs` |
| Target points | all (sea included) | all (sea included) | land only | land only | land only | land only |
| Elevation as decoder input | no | no | no | no | **yes** | **yes** |
| `global`, `local`, `adapter`, `q_cells`, `latent` | frozen | frozen | frozen | **trainable** | frozen | **trainable** |
| `forecast_engine` | **trainable** | frozen | frozen | **trainable** | frozen | **trainable** |
| Decoder, new daily-ERA5 embedding | trainable | trainable | trainable | trainable | trainable | trainable |
| lr_max | 1e-4 | 1e-4 | 1e-4 | **1e-5** | 1e-4 | **1e-5** |
| Mini-epochs | 16 | 16 | 16 | 16 | 16 | 16 |
| Config file | `baseline_domenico.yml` | `baseline16.yml` | `eobs_ft_stage1.yml` | `eobs_ft_stage2.yml` | `eobs_ft_stage1.yml` | `eobs_ft_stage2.yml` |
| Streams folder | `streams/baseline16/` | `streams/baseline16/` | `streams/plain/` | `streams/plain/` | `streams/oro/` | `streams/oro/` |

### Scope: what each comparison tells you

| Compare | Only difference | Question it answers |
|---|---|---|
| `baseline16` vs `baseline_domenico` | forecast engine frozen or trainable | does training the forecast engine help ERA5 -> E-OBS? |
| `baseline16` vs `plain` stage 1 | land-only targets (and the `eobs` reader) | does dropping the sea points help? |
| `plain` vs `oro` (same stage) | elevation as decoder input | does orography help? |
| stage 1 vs stage 2 of one experiment | everything unfrozen, lr 1e-5, 16 more mini-epochs | is the second stage worth it? (it also has more training, so part of a gain can come from that) |

Scope of the whole study: daily ERA5 (1 deg) -> daily E-OBS (0.1 deg) over Europe, fine-tuned from `atmofs03`;
evaluation first on held-out years (2013-2020), then on decadal hindcasts compared with observations.
Not in scope for now: forecasts beyond the E-OBS period, sub-daily output, other regions, pre-training from scratch.

Common settings: train 1980-2010, validation 2011-2012, daily windows (24 h), forecast `num_steps: 0`,
16 mini-epochs of 4096 samples (the default), `max_num_targets: -1` (all points of the day), 1 node (4 GPUs),
masking training mode. Stage 2 uses 16 mini-epochs as well (adjustable in `config/eobs_ft_stage2.yml`).
Intended later: test 2013-2020 (ERA5 ends 2020) and decadal hindcasts compared with E-OBS; not set up yet.

## What the stream files contain

| File | Contents |
|---|---|
| `config/streams/*/dailyEra5.yml` | daily ERA5 1 deg zarr, reader `anemoi`, `forcing: True` (input only), stream_id 1, all time-varying variables (humidity, temperature, wind at pressure levels, `z_500`, `10u`, `10v`, `2t`); `baseline16`/`plain`/`oro` have no `source` line |
| `config/streams/eobs_era5/dailyEra5.yml` | the colleague's original (record only, no run uses it); has `source: ['']`, which with the anemoi reader selects no variable |
| `config/streams/eobs_era5/era5.yml` | the pre-training ERA5 stream (6-hourly O96, `forcing: True`, stream_id 0), from the shared data folder |
| `config/streams/{baseline16,eobs_era5}/eobs.yml` | E-OBS target, reader `grep`, `diagnostic: True`, `max_num_targets: -1` |
| `config/streams/{plain,oro}/eobs.yml` | E-OBS target, reader `eobs`, `diagnostic: True`, `drop_nan_points: True`, `max_num_targets: -1`; `oro` adds `geoinfo_channels: ['elevation']` and `geoinfo_file` |

Every `.yml` in the streams folder given by `streams_directory` is loaded as a stream, so one folder per experiment.
The stream files are short; open them directly (`config/streams/<name>/`) to see all options.

## Where things are

- `config/baseline16.yml`, `config/baseline_domenico.yml`, `config/eobs_ft_stage1.yml`, `config/eobs_ft_stage2.yml`:
  training configs (`config/config_ap13_train.yml` is the colleague's original, kept as a record). They live under `config/` because the launcher copies uncommitted files only from there
  (`plain` and `oro` share the two stage configs and differ only in the streams folder).
- `config/streams/{baseline16,plain,oro}/`: the stream files (`eobs_era5/` is the colleague's original, record only).
- `packages/readers_extra/.../data_reader_eobs.py` (+ 4 lines in `registry.py`): the `eobs` reader. A copy of the
  `grep` reader with the extra options `drop_nan_points` and `geoinfo_*`; the `grep` reader itself only gained an optional `stage` argument (the data sampler passes it to every reader).
- `scripts/eobs_make_static.py`: builds the static elevation file needed by `oro`.
- `experiments/<name>/run*.sh`: one command per run; `experiments/common/launch.sh` builds the launcher call.
- `experiments/templates/`: a draft stream for decadal hindcasts (not tested).

## How to run

```bash
# in WeatherGenerator/ on the JUPITER login node; submits jobs only
ACCOUNT=e-ext-2025e01-128 bash experiments/baseline16/run.sh smoke        # tiny test first
MAIL_USER=you@example.org ACCOUNT=e-ext-2025e01-128 TIME=12:00:00 bash experiments/baseline16/run.sh full
```

`plain` / `oro`: `run_s1.sh`, then `STAGE1_RUN_ID=<run id> bash experiments/plain/run_s2.sh full`.
The launcher prints the run id; results are in `/e/scratch/weatherai/shared_work/{models,results,logs}/<run_id>`.
Details, limits and troubleshooting: [GETTING_STARTED.md](GETTING_STARTED.md).
