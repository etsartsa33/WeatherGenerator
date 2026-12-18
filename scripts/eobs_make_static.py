#!/usr/bin/env python3
"""
Build the small static-field zarr used by the E-OBS stream option `geoinfo_file`.

It samples an elevation field (e.g. the E-OBS elevation file `elev_ens_0.1deg_reg_*.nc` from
ECA&D) onto the exact grid of the E-OBS zarr and writes:
  elevation  [m]   NaN where the source has no value (e.g. sea)
  land_mask  [0/1] 1 where the E-OBS data has a value (derived from the data itself)

Usage:
  python scripts/eobs_make_static.py \
      --eobs /e/scratch/.../E-OBS_d_.1deg_1980-2024_v2.zarr \
      --elevation /path/to/elev_ens_0.1deg_reg_v31.0e.nc \
      --out /e/scratch/.../E-OBS_static_0.1deg.zarr
"""

import argparse

import numpy as np
import xarray as xr


def _open_any(path: str) -> xr.Dataset:
    if path.endswith(".zarr"):
        return xr.open_zarr(path, consolidated=None, chunks=None)
    return xr.open_dataset(path)


def _standardise_dims(da: xr.DataArray) -> xr.DataArray:
    rename = {}
    for d in da.dims:
        if d.lower() in ("lat", "latitude"):
            rename[d] = "latitude"
        elif d.lower() in ("lon", "longitude"):
            rename[d] = "longitude"
    return da.rename(rename)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--eobs", required=True, help="E-OBS zarr used as target in the stream")
    ap.add_argument("--elevation", required=True, help="elevation file (netCDF or zarr)")
    ap.add_argument("--elevation-var", default="elevation")
    ap.add_argument("--probe-var", default=None, help="E-OBS variable for the land mask")
    ap.add_argument("--probe-days", type=int, default=60, help="days scanned for the land mask")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    eobs = xr.open_zarr(args.eobs, consolidated=True, chunks=None, zarr_format=2)
    lat = eobs["latitude"].values
    lon = eobs["longitude"].values

    # --- elevation on the E-OBS grid -------------------------------------------------------
    elev = _standardise_dims(_open_any(args.elevation)[args.elevation_var])
    if "time" in elev.dims:
        raise SystemExit("The elevation field must not have a time dimension.")
    elev = elev.assign_coords(longitude=((elev["longitude"].values + 180.0) % 360.0) - 180.0)
    elev = elev.sortby("longitude").sortby("latitude")
    elev = elev.sel(latitude=lat, longitude=lon, method="nearest", tolerance=0.01)
    elev = elev.transpose("latitude", "longitude")

    # --- land mask from the data itself ----------------------------------------------------
    var = args.probe_var or next(
        v for v in eobs.data_vars if "time" in eobs[v].dims and not v.endswith(("_mean", "_std"))
    )
    probe = eobs[var].isel(time=slice(0, args.probe_days)).transpose("time", "latitude", "longitude")
    land = np.isfinite(probe.values).any(axis=0).astype(np.float32)

    out = xr.Dataset(
        {
            "elevation": (("latitude", "longitude"), elev.values.astype(np.float32)),
            "land_mask": (("latitude", "longitude"), land),
        },
        coords={"latitude": lat, "longitude": lon},
    )
    out["elevation"].attrs["units"] = "m"
    out.to_zarr(args.out, mode="w")

    n_land = int(land.sum())
    ev = elev.values[land > 0]
    print(f"grid: {len(lat)} x {len(lon)} = {len(lat) * len(lon)} points")
    print(f"land points (from '{var}'): {n_land} ({100 * n_land / land.size:.1f}%)")
    print(
        f"elevation over land: min={np.nanmin(ev):.1f} max={np.nanmax(ev):.1f} "
        f"mean={np.nanmean(ev):.1f}; NaN over land: {int(np.isnan(ev).sum())}"
    )
    print(f"written: {args.out}")


if __name__ == "__main__":
    main()
