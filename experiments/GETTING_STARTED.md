# Getting started: from zero to a fine-tuning run on JUPITER

For someone who has never used the WeatherGenerator or JUPITER. Follow the sections in order.
Commands are meant for the JUPITER **login node** unless a step says otherwise.

How much of this has been checked: sections 1-6 and the launch/submission part of section 8 were done and
seen working on 2026-12-18 (integration test passed, jobs accepted by the queue). **Nothing has run to
completion yet**, so section 9 (reading the log of a finished run) is what we expect to see, not what we
have seen. Things marked **TODO** are not documented yet.

Contents: 1 Accounts - 2 First login - 3 uv - 4 Code - 5 Links - 6 Integration test - 7 Data and model
- 8 Run an experiment - 9 Read the smoke-test log - 10 Limits - 11 Troubleshooting - 12 Working rules

---

## 1. Accounts (JuDoor, once)

Create an account at https://judoor.fz-juelich.de/ and join three projects (the project page has a
"join" link for each):

| Project | What it is for |
|---|---|
| `weatherai` | the project folder, shared storage and setup |
| `e-ext-2025e01-128` | **the core-hour project: use this account for jobs** |
| `slmet` | the shared training data (ERA5 zarrs etc.) |

Also register your SSH key and the IP address you connect from in JuDoor, then log in with ssh (see the
JUPITER user documentation, "Access"). The compute hours are limited: use them only for project work.

You also need a GitLab access token for the private repository (GitLab -> your avatar -> Edit profile ->
Access tokens, scopes `read_repository` and `write_repository`). Keep it secret; never put it in a file in
the repository or paste it in a chat.

## 2. First login: environment

```bash
jutil env activate -p weatherai          # sets $PROJECT; add this line to ~/.bashrc as well
mkdir -p /e/project1/weatherai/$USER     # your working directory (the home directory is very small)
```

Add these lines to `~/.bashrc`, then run `source ~/.bashrc`:

```bash
jutil env activate -p weatherai
ml Stages/2025 GCCcore/.13.3.0 git
ml Python/3.12.3
ml CUDA/12
ml NCCL
ml git/2.45.1
export PATH=$PATH:~/.local/bin/
export UV_CACHE_DIR="/e/project1/weatherai/uv_cache_shared"
alias agpu="srun --gres=gpu:1 -p booster --ntasks-per-node=1 --account=e-ext-2025e01-128 -t 02:00:00 --pty bash -i"
```

`agpu` asks for one interactive GPU for two hours. It may wait a long time: the machine is busy.

Check: `echo $BUDGET_ACCOUNTS` prints `weatherai`. (That is the default account of the launcher. The jobs
below use `e-ext-2025e01-128` explicitly, see section 10.)

## 3. Install uv (once)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

`uv` manages the Python packages. It needs internet, so do package installs on the login node only: the
compute nodes have none.

## 4. Get the code

Two repositories, side by side in the same folder (the launcher expects that):

```bash
cd /e/project1/weatherai/$USER
git clone https://gitlab.jsc.fz-juelich.de/esde/WeatherGenerator-private.git   # username: your JuDoor user, password: your token
git clone https://github.com/etsartsa33/WeatherGenerator.git
cd WeatherGenerator
git checkout experiments-eobs
```

- `WeatherGenerator-private` (GitLab): the launcher, cluster settings (paths, slurm scripts).
- `WeatherGenerator` here is a **fork** of the ECMWF code. The branch `develop` is the unchanged ECMWF code
  at the time of the fork; the branch `experiments-eobs` adds the experiments in this folder, a new reader
  (`eobs`) and configs. A plain `git clone` gives you `develop`; the `git checkout` line gives you the experiments.
- Optional: `ln -s /e/project1/weatherai/$USER/WeatherGenerator ~` (and the same for the private one) so that
  they are reachable from your home directory.

## 5. Links to data, models and results

```bash
cd /e/project1/weatherai/$USER/WeatherGenerator
./scripts/actions.sh create-links
```

This makes `models/`, `results/`, `logs/`, ... point to the shared folder `/e/scratch/weatherai/shared_work`.

## 6. Integration test (checks that everything is installed and a GPU job works)

The login node must not run it, and an interactive GPU (`agpu`) can take long to get, so submit it as a job.
Create `integration_test.sbatch` (not part of the repository, put it in your folder):

```bash
#!/bin/bash -l
#SBATCH --job-name=wg-integration
#SBATCH --account=e-ext-2025e01-128
#SBATCH --partition=booster
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --gres=gpu:1
#SBATCH --time=02:00:00
#SBATCH --output=wg-integration-%j.log
jutil env activate -p weatherai
ml Stages/2025 GCCcore/.13.3.0 git
ml Python/3.12.3
ml CUDA/12
ml NCCL
ml git/2.45.1
export PATH=$PATH:~/.local/bin/
export UV_CACHE_DIR="/e/project1/weatherai/uv_cache_shared"
cd /e/project1/weatherai/$USER/WeatherGenerator
./scripts/actions.sh integration-test
```

Submit with `sbatch integration_test.sbatch`, follow with `squeue -u $USER`. When it ends, the last lines of
`wg-integration-<jobid>.log` must say `1 passed` (it took about 14 minutes). Warnings about `properscoring`,
`fork()` and a deprecated plot flag are harmless. If it fails in the `uv sync --offline` step, run
`./scripts/actions.sh sync` once on the login node and submit again.

## 7. Data and models (check once)

```bash
ls -d /e/scratch/weatherai/shared_work/models/atmofs03          # the pre-trained model
ls /e/data1/slmet/ml_training | grep -i "aifs-ea-an"            # shared ERA5 zarrs (6-hourly O96 etc.)
ls -d /e/scratch/weatherai/tsartsali1/ERA5_d_1deg_1979-2020.zarr \
      /e/scratch/weatherai/tsartsali1/E-OBS_d_.1deg_1980-2024_v2.zarr
```

- `atmofs03` is the model that is fine-tuned.
- The daily ERA5 (1 deg, 1979-2020) and the E-OBS (0.1 deg, 1980-2024) zarr files used by the streams are in
  `/e/scratch/weatherai/tsartsali1/`. **TODO: document how these two files were produced** (source, variables,
  grid, the `*_mean`/`*_std` normalisation variables of E-OBS).
- If you are not the person who owns that folder, copy the files to your own scratch folder, or edit the
  `filenames:` lines in `config/streams/*/*.yml` (the paths there are absolute) and make sure you can read them.
- Only for the `oro` experiment: the static elevation file. Download the E-OBS elevation netCDF on the login node
  (the compute nodes have no internet) and build the static zarr from it:

  ```bash
  cd /e/scratch/weatherai/$USER
  curl -fL -o elev_ens_0.1deg_reg_v34.0e.nc "https://knmi-ecad-assets-prd.s3.amazonaws.com/ensembles/data/Grid_0.1deg_reg_ensemble/elev_ens_0.1deg_reg_v34.0e.nc"
  cd /e/project1/weatherai/$USER/WeatherGenerator
  .venv/bin/python scripts/eobs_make_static.py \
    --eobs /e/scratch/weatherai/$USER/E-OBS_d_.1deg_1980-2024_v2.zarr \
    --elevation /e/scratch/weatherai/$USER/elev_ens_0.1deg_reg_v34.0e.nc \
    --probe-var tg \
    --out /e/scratch/weatherai/$USER/E-OBS_static_0.1deg.zarr
  ```

  Done on 2026-12-18 with E-OBS version v34.0e (548 KB file, variable `elevation`, 465 x 705 points at 0.1 deg,
  25.05-71.45 N, -24.95-45.45 E). The script reported 130140 land points (39.7 %, from `tg`), elevation over land
  -405 to 4164 m, no missing values over land, and stops with an error if a point of the E-OBS grid is more than
  0.01 deg from the elevation grid. The result opens with `xr.open_zarr(..., consolidated=None)` and has `elevation`
  and `land_mask`. The zarr warning about consolidated metadata (format 3) is harmless. The `geoinfo_file` line in
  `config/streams/oro/eobs.yml` points to this file; change the path if yours is elsewhere. The reader has **not**
  yet been run on it on the cluster.
- ncdump (to look into a netCDF header): `ml netCDF/4.9.2-serial` works in the default environment
  (the 4.9.3 versions need `Stages/2026`).

## 8. Run an experiment

Run these from `WeatherGenerator/` on the login node. They only **submit** jobs; training happens on a GPU
node later. First a tiny test, then the real run:

```bash
ACCOUNT=e-ext-2025e01-128 bash experiments/baseline16/run.sh smoke
MAIL_USER=you@example.org ACCOUNT=e-ext-2025e01-128 TIME=12:00:00 bash experiments/baseline16/run.sh full
```

| Experiment | Command |
|---|---|
| `baseline16` | `bash experiments/baseline16/run.sh smoke\|full` |
| `baseline_domenico` | `bash experiments/baseline_domenico/run.sh smoke\|full` |
| `plain` stage 1 | `bash experiments/plain/run_s1.sh smoke\|full` |
| `plain` stage 2 | `STAGE1_RUN_ID=<run id of stage 1> bash experiments/plain/run_s2.sh smoke\|full` |
| `oro` stage 1 / 2 | same with `experiments/oro/` (needs the static elevation file) |

Options (environment variables, all optional): `ACCOUNT` (slurm account), `TIME` (wall time), `CHAIN` (chain up
to 4 consecutive jobs), `MAIL_USER` (email at end/failure; not stored in the repository), `BASE` (your project
folder, default `/e/project1/weatherai/$USER`), `NODES`.

What happens: the launcher copies the code and every file under `config/` into a snapshot folder
`/e/scratch/weatherai/slurm/slurm_weathergen_<run_id>_dir`, builds (the first time, about 2 minutes) or reuses a
Python environment image, and submits two slurm jobs: the training job and a cleanup job that runs after it.
It prints the **run id** (8 characters) and the job ids: write them in `EXPERIMENT_LOG.md`.

Follow the jobs with `squeue -u $USER`. A job that waits shows `PD`; `R` means it runs. The estimated queue time was
about two days on 2026-12-18 (an estimate; no job has started yet). Cancel with `scancel <jobid>` (also the cleanup job).

Outputs (links in your clone point to the same places):

| What | Where |
|---|---|
| job output / errors | `/e/scratch/weatherai/shared_work/logs/<run_id>/weathergen.part1.<jobid>.out` and `.err` |
| checkpoints | `/e/scratch/weatherai/shared_work/models/<run_id>/` |
| metrics, gradient norms | `/e/scratch/weatherai/shared_work/results/<run_id>/` |

## 9. Read the smoke-test log (what we expect; to be confirmed with the first real log)

Open the `.out`/`.err` of the smoke test and check:

1. The streams are `dailyEra5` and `EOBS` (all four experiments).
2. The line `dailyEra5: source channels: [...]` lists variables. **An empty list `[]` means the stream gets no
   input** (this is what `source: ['']` does with the anemoi reader).
3. The model `atmofs03` is loaded without a size-mismatch error.
4. The loss values are numbers, not `nan`.
5. `plain`/`oro` only: the log shows `drop_nan_points` for `EOBS` (and the elevation `geoinfo channels` for `oro`).
6. The smoke test runs with `log_grad_norms=True`: the gradient file in `results/<run_id>/` lists the layers that
   receive gradients. The frozen layers must be absent and the decoder must be present.

A small script that does these checks automatically is planned (**TODO**) once a real log exists.

## 10. Account and time limits (seen on 2026-12-18)

| Account | Longest job | Note |
|---|---|---|
| `e-ext-2025e01-128` | 12 h accepted | use this one for jobs |
| `weatherai` | 12 h rejected (`QOSMaxWallDurationPerJobLimit`), 6 h accepted | default of the launcher, so pass `ACCOUNT=` |

Trying a limit costs nothing: `sbatch --test-only --account=<acct> --partition=booster --nodes=1 --gres=gpu:4 --time=<hh:mm:ss> --wrap=hostname`
only reports whether a job would be accepted. A job uses a whole node (4 GPUs) for up to the time you ask.

## 11. Troubleshooting

Add an entry whenever something goes wrong and gets solved (message, cause, fix).

| Message | Cause and fix |
|---|---|
| Job ends after 30-60 s with state COMPLETED, exit code 0, no training | The shell trace (`.err`) shows no Python error, because the Python output is in `output.<jobid>.txt` in the log folder (`/e/scratch/weatherai/shared_work/logs/<run_id>/`). Look at its last lines for a `Traceback`. Example: `TypeError: DataReaderEOBS.__init__() got an unexpected keyword argument 'stage'` = the data sampler passes `stage` to every reader and the reader did not accept it; fixed by adding the argument. To find such errors early, run `uv run python scripts/test_readers.py config/streams/<folder>` on the login node before submitting. |

## 12. Working rules

- Every submitted run gets a line in `EXPERIMENT_LOG.md` (date, experiment, run id, job id, account, status).
  Only write results there after you have seen them.
- Experiment READMEs describe what was really run. Mark anything untested as untested.
- Do not commit data, logs, tokens or email addresses. The stream files contain absolute paths of the project;
  change them if you share the repository more widely.
- Use up compute hours carefully: always run the `smoke` mode before `full` when something changed.
