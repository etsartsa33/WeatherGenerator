# baseline_domenico

`baseline16` with the colleague's freezing list: `global`, `local`, `adapter`, `q_cells` and `latent` are
frozen, the **forecast engine is trainable** (in `baseline16` it is frozen). Everything else is identical:
streams `config/streams/baseline16/` (daily ERA5 + E-OBS, no 6-hourly `ERA5` stream), all E-OBS points,
16 mini-epochs, lr_max 1e-4, train 1980-2010, validation 2011-2012.

- config: `config/baseline_domenico.yml`; streams: `config/streams/baseline16/`
- `bash experiments/baseline_domenico/run.sh smoke|full`
- `baseline16` vs `baseline_domenico` shows the effect of training the forecast engine.

The colleague's original files (`config/config_ap13_train.yml`, `config/streams/eobs_era5/`, with the 6-hourly
`ERA5` stream and `source: ['']` in the daily stream) are kept only as a record of the earlier setup; no run uses them.

Status: not submitted.
