# baseline_domenico

The colleague's setup as it was: `config/config_ap13_train.yml` (freezes `global`, `local`, `adapter`,
`q_cells`, `latent`, `ERA5`; the forecast engine is trainable) with the streams in `config/streams/eobs_era5/`
(`ERA5` 6-hourly O96, `dailyEra5`, `EOBS`). Only here so it exists as a reference.

- `bash experiments/baseline_domenico/run.sh smoke|full`
- The `ERA5` stream reads `aifs-ea-an-oper-0001-mars-o96-1979-2023-6h-v8.zarr` from the shared data folder
  (the file exists in `/e/data1/slmet/ml_training`).
- The `dailyEra5` stream has `source: ['']`; see the note in EXPERIMENT_LOG.md.

Status: not submitted.
