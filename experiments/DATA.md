# Data used in the experiments

What goes into the fine-tuning runs, which periods are used, and which facts have been checked. Each fact is
marked **verified** (read from a file or a config on JUPITER, date given) or **to be confirmed**. Nothing here
describes results.

## Overview

| | ERA5 daily (input) | E-OBS daily (target) | CMCC DPS decadal (later, inference input) |
|---|---|---|---|
| Role | model input (`forcing: True`) | model target (`diagnostic: True`) | replaces ERA5 as input at inference |
| Period | 1979-2020 | 1980-2024 (as in the file name) | start dates 1960-2022 |
| Resolution | 1 deg, global | 0.1 deg, Europe | to be checked |
| Frequency | daily | daily | daily |
| File | `/e/scratch/weatherai/tsartsali1/ERA5_d_1deg_1979-2020.zarr` | `/e/scratch/weatherai/tsartsali1/E-OBS_d_.1deg_1980-2024_v2.zarr` | not set up |
| Stream file | `config/streams/*/dailyEra5.yml` | `config/streams/*/eobs.yml` | `experiments/templates/dailyEra5_decadal_hindcast.yml` (untested draft) |

## ERA5 daily, 1 deg (input)

Verified on 2026-12-18 from the zarr metadata (`.zattrs`):

- 1979-01-01 to 2020-12-31, frequency `1d`, no missing dates, no constant fields.
- Global grid, 65160 points per field (= 360 x 181 at 1 deg, flattened).
- Format: anemoi dataset (anemoi.datasets 0.5.34), created 2026-02-20 (how it was created is **to be documented**).
- 56 variables:

| Group | Variables | Count |
|---|---|---|
| Surface | `10u`, `10v`, `2t` | 3 |
| Pressure levels 50, 100, 150, 200, 250, 300, 400, 500, 600, 700, 850, 925, 1000 hPa | `q`, `t`, `u`, `v` (one per level) | 52 |
| Geopotential | `z_500` | 1 |

- The stream files have no `source` line, so all 56 variables are used as input. These are exactly the variables
  marked as inputs on the colleague's variables slide.
- The commented variable list inside `dailyEra5.yml` mentions 21 pressure levels; the zarr has 13. The comment is
  not what the code uses.

Not in the daily file (but in the 6-hourly O96 file that `atmofs03` was pre-trained on, 101 variables): dew point
`2d`, `msl`, `sp`, `skt`, `tcw`, `w` on 13 levels, `z` on 13 levels, precipitation `tp` and `cp`, static and
time-encoding fields.

## E-OBS daily, 0.1 deg (target)

Verified on 2026-12-18 from the static file built with `scripts/eobs_make_static.py`:

- Grid 465 x 705 points, latitude 25.05 to 71.45, longitude -24.95 to 45.45.
- Land points: 130140 of 327825 (39.7 %), counted from the variable `tg`. `plain` and `oro` drop the sea points
  with `drop_nan_points: True`; `baseline16` keeps all points.
- Static elevation from the E-OBS elevation file v34.0e (`elev_ens_0.1deg_reg_v34.0e.nc`), minimum -405 m,
  maximum 4163.6 m, mean 387.0 m over land. Used only in `oro`.

**To be confirmed** (the variable list of the zarr has not been read yet): the colleague's slide lists 2m
temperature, precipitation, 10 m wind speed, relative humidity and 2m minimum and maximum temperature as targets,
and mean sea level pressure and shortwave radiation flux as available. The stream files have no `source` line, so
every variable of the zarr is a target. Also unknown: the E-OBS release behind the file (the name `_v2` is a
personal label) and why the file starts in 1980.

## CMCC DPS decadal predictions (later)

Not examined yet. What is known: start dates 1960-2022, daily, 8 members selected because they have the ERA5
variables and levels. To be checked before any inference: same 56 variables on the same 13 levels, same names and
order, same 1 deg global grid and point ordering as the ERA5 file, same normalisation (`*_mean`, `*_std` of the ERA5
zarr). The model's input layer is fixed by the variable list used in fine-tuning.

## Periods

| Use | Years | Status |
|---|---|---|
| Training | 1980-01-01 to 2010-12-31 | set in all configs |
| Validation | 2011-01-01 to 2012-12-31 | set in all configs |
| Test, ERA5 as input | 2013-2020 (ERA5 ends 2020) | planned, not set up |
| Decadal hindcasts compared with E-OBS | all years with E-OBS, reported in blocks (1961-1979 only if a longer E-OBS from 1950 is obtained, 1980-2010, 2013-2024) | planned, not set up |

All runs use daily windows (24 h), forecast `num_steps: 0`, all points of the day per sample
(`max_num_targets: -1`).

## Why the variable lists matter

Outputs can be reduced freely at evaluation time. Inputs cannot: the stream embedding is built for a fixed list of
variables. A fine-tuning with fewer input variables or levels (to use more decadal members) is a separate
experiment, not yet planned in detail.
