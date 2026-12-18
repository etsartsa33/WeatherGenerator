# Experiment log

One entry per submitted run. Add results only after they have been seen.

| Date | Experiment | Run id | Job id | Account / time | What | Status |
|---|---|---|---|---|---|---|
| 2026-12-18 | baseline16 (smoke) | jd7zvq7t | 3236957 | e-ext-2025e01-128, 2 h | 1 mini-epoch, 64 samples. Submitted with the colleague's freezing list (before `baseline16.yml` froze the forecast engine) | queued |
| 2026-12-18 | baseline16 (full) | drk3clns | 3237236 | e-ext-2025e01-128, 12 h | 16 mini-epochs, forecast engine frozen | queued |

## Verified so far

- Integration test (`./scripts/actions.sh integration-test`) passed on JUPITER in the `weatherai` project
  (1 passed, 825 s).
- Job submission works through `launch-slurm.py` with `--wgen-dir` (the snapshot is copied from the local
  checkout, including uncommitted files under `config/`).
- With the `weatherai` account jobs of 12 h are rejected (`QOSMaxWallDurationPerJobLimit`); 6 h and 2 h are
  accepted. With `e-ext-2025e01-128` 12 h is accepted.
- `atmofs03`, the daily ERA5 and E-OBS zarr files and the 6-hourly O96 ERA5 file exist at the expected paths.

## Not verified yet

- Training itself (nothing has run to completion): stream/variable lists in the log, checkpoint loading
  without the `ERA5` stream, loss values, which layers are frozen (`log_grad_norms`).
- The `eobs` reader (`drop_nan_points`, elevation geoinfo) has not been run on the cluster.
- Inference and evaluation, decadal predictions.

## Notes

- With the anemoi reader, `source: ['']` selects no variable (read from the code, not yet seen in a log). The
  original `config/streams/eobs_era5/dailyEra5.yml` has that line, so in the colleague's setup the daily stream may
  have contributed no input, with the 6-hourly `ERA5` stream as the only input. `baseline16` and `baseline_domenico`
  use only the daily stream, with the line removed.
