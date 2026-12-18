# oro

As `plain`, plus the static elevation passed to the decoder as target `geoinfo` (`geoinfo_channels: ['elevation']`). Needs the static file `E-OBS_static_0.1deg.zarr` from `scripts/eobs_make_static.py` (built from the E-OBS v34.0e elevation netCDF from ECA&D; build steps in GETTING_STARTED.md, section 7). Target stream type `eobs` (new reader), `max_num_targets: -1`.

- streams: `config/streams/oro/`
- stage 1: `config/eobs_ft_stage1.yml` (everything frozen except the decoder), `bash experiments/oro/run_s1.sh smoke|full`
- stage 2: `config/eobs_ft_stage2.yml` (nothing frozen, lr_max 1e-5), `STAGE1_RUN_ID=<run id> bash experiments/oro/run_s2.sh smoke|full`

Status: stage 1 submitted on 2026-12-18 (run `hcm3e9gl`, job 3239509, queued; see `experiments/EXPERIMENT_LOG.md`). No smoke test was run for `oro`. The `eobs` reader has not been tested on the cluster yet.
