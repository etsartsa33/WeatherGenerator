# plain

Land-only targets (`drop_nan_points`), no static fields. Target stream type `eobs` (new reader), `max_num_targets: -1`.

- streams: `config/streams/plain/`
- stage 1: `config/eobs_ft_stage1.yml` (everything frozen except the decoder), `bash experiments/plain/run_s1.sh smoke|full`
- stage 2: `config/eobs_ft_stage2.yml` (nothing frozen, lr_max 1e-5), `STAGE1_RUN_ID=<run id> bash experiments/plain/run_s2.sh smoke|full`

Status: not run. The `eobs` reader has not been tested on the cluster yet.
