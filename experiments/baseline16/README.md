# baseline16

Colleague's fine-tuning settings, but with the forecast engine frozen too (everything except the
decoder is frozen) and **daily ERA5 input only** (no 6-hourly `ERA5` stream). Targets: all E-OBS points
(`grep` reader, sea points included). Reference for `plain`.

- config: `config/baseline16.yml`; streams: `config/streams/baseline16/`
- 16 mini-epochs, lr_max 1e-4, train 1980-2010, validation 2011-2012
- `bash experiments/baseline16/run.sh smoke|full`

Status: smoke test and full run submitted on 2026-12-18 (see EXPERIMENT_LOG.md); no results yet.
