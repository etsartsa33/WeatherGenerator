# Experiment log

One entry per submitted run. Add results only after they have been seen.

| Date | Experiment | Run id | Job id | Account / time | What | Status |
|---|---|---|---|---|---|---|
| 2026-12-18 | baseline16 (smoke) | jd7zvq7t | 3236957 | e-ext-2025e01-128, 2 h | 1 mini-epoch, 64 samples. Submitted with the colleague's freezing list (before `baseline16.yml` froze the forecast engine) | ran 2026-12-19, stopped after about 25-65 s, exit code 0; error text not read, cause presumably the same. No training |
| 2026-12-18 | baseline16 (full) | drk3clns | 3237236 | e-ext-2025e01-128, 12 h | 16 mini-epochs, forecast engine frozen | ran 2026-12-19, stopped after about 30 s, exit code 0; log has the same size as `psmkf578`, cause presumably the same (error text not read). No training |
| 2026-12-18 | plain stage 1 (smoke) | psmkf578 | 3238874 | e-ext-2025e01-128, 2 h | 1 mini-epoch, 64 samples; first test of the `eobs` reader (land only) | ran 2026-12-19, stopped after about 30 s at the first reader (`TypeError ... unexpected keyword argument 'stage'`), no training. Fixed, see below |
| 2026-12-18 | plain stage 1 (full) | hq2vk0v6 | 3238910 | e-ext-2025e01-128, 12 h | 16 mini-epochs, everything frozen except the decoder, land-only targets, mail on end/failure | ran 2026-12-19, stopped after about 25-65 s, exit code 0; error text not read, cause presumably the same. No training |
| 2026-12-18 | oro stage 1 (full) | hcm3e9gl | 3239509 | e-ext-2025e01-128, 12 h | 16 mini-epochs, everything frozen except the decoder, land-only targets + elevation as target geoinfo, mail on end/failure. No smoke test (same reader and freezing as `plain`) | ran 2026-12-19, stopped after about 25-65 s, exit code 0; error text not read, cause presumably the same. No training |

## Verified so far

- 2026-12-21, from `output.3238874.txt` (`psmkf578`): the daily ERA5 stream opens and selects exactly the 56 expected variables
  (`10u`, `10v`, `2t`, `q/t/u/v` on 13 levels, `z_500`), with the train window 1980-01-01 to 2010-12-31, 24 h. Source and target
  channels are the same list (the stream is input only through `forcing: True`). The statistics (`mean`, `stdev`, `maximum`,
  `minimum`) are found in the zarr.
- 2026-12-21: all five jobs of 2026-12-18 ended after 1-2 minutes. Cause (seen for `psmkf578`): the data sampler passes a
  `stage` argument to every reader, and the `grep` reader (used by `baseline16`) and the new `eobs` reader did not accept it.
  Both now take an optional, unused `stage` argument. Not yet re-run.

- Integration test (`./scripts/actions.sh integration-test`) passed on JUPITER in the `weatherai` project
  (1 passed, 825 s).
- Job submission works through `launch-slurm.py` with `--wgen-dir` (the snapshot is copied from the local
  checkout, including uncommitted files under `config/`).
- With the `weatherai` account jobs of 12 h are rejected (`QOSMaxWallDurationPerJobLimit`); 6 h and 2 h are
  accepted. With `e-ext-2025e01-128` 12 h is accepted.
- Static elevation file for `oro` built from E-OBS v34.0e (`E-OBS_static_0.1deg.zarr`): grid matches the E-OBS zarr,
  130140 land points, no missing elevation over land (the reader has not read it yet).
- `atmofs03`, the daily ERA5 and E-OBS zarr files and the 6-hourly O96 ERA5 file exist at the expected paths.

## Not verified yet

- Training itself (nothing has run to completion): stream/variable lists in the log, checkpoint loading
  without the `ERA5` stream, loss values, which layers are frozen (`log_grad_norms`).
- The `eobs` reader (`drop_nan_points`, elevation geoinfo) has not been run beyond its constructor: the first jobs stopped there
  (missing `stage` argument, fixed). The rest of the reader (`_lazy_init`, `_get`) is untested; use `scripts/test_readers.py` on the login node.
- Inference and evaluation, decadal predictions.

## Notes

- With the anemoi reader, `source: ['']` selects no variable (read from the code, not yet seen in a log). The
  original `config/streams/eobs_era5/dailyEra5.yml` has that line, so in the colleague's setup the daily stream may
  have contributed no input, with the 6-hourly `ERA5` stream as the only input. `baseline16` and `baseline_domenico`
  use only the daily stream, with the line removed.
