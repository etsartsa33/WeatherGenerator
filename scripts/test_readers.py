"""Open every stream of a streams folder the way the training data sampler does, and read a few days.

Purpose: find reader problems on the login node in a minute, instead of after days in the job queue.
No GPU needed. It runs no training.

Usage (from the WeatherGenerator clone):
    uv run python scripts/test_readers.py config/streams/plain
    uv run python scripts/test_readers.py config/streams/oro --days 0 100 5000

What it does for each stream:
  1. builds the reader with the same arguments as multi_stream_data_sampler (tw_handler, stream_info, stage)
  2. prints the length, number of source/target channels, coordinate and geoinfo sizes
  3. reads the target (and source for input streams) of a few time windows and prints shapes and NaN counts
It stops at the first error and prints the traceback, so nothing is hidden.
"""

import argparse
import logging
import pathlib
import traceback

import numpy as np

from weathergen.common.config import load_streams
from weathergen.datasets.data_reader_anemoi import DataReaderAnemoi
from weathergen.datasets.data_reader_base import TimeWindowHandler
from weathergen.readers_extra.registry import get_extra_reader


def build_reader(stream_info, tw, stage):
    kwargs = {"tw_handler": tw, "stream_info": stream_info, "stage": stage}
    match stream_info["type"]:
        case "anemoi":
            cls = DataReaderAnemoi
        case type_name:
            cls = get_extra_reader(type_name)
            if cls is None:
                raise ValueError(f"Unsupported stream type {type_name}")
    filename = pathlib.Path(stream_info["filenames"][0])
    if not filename.exists():
        raise FileNotFoundError(filename)
    return cls(filename=filename, **kwargs)


def describe(name, arr):
    arr = np.asarray(arr)
    n_nan = int(np.isnan(arr).sum()) if arr.dtype.kind == "f" else 0
    print(f"      {name}: shape={arr.shape} dtype={arr.dtype} nan={n_nan}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("streams_dir", type=pathlib.Path)
    p.add_argument("--start", default="1980-01-01T00:00")
    p.add_argument("--end", default="2010-12-31T00:00")
    p.add_argument("--hours", type=int, default=24, help="window length and step in hours")
    p.add_argument("--days", type=int, nargs="*", default=[0, 100], help="window indices to read")
    p.add_argument("--stage", default="train")
    args = p.parse_args()

    logging.basicConfig(level=logging.WARNING)
    streams = load_streams(args.streams_dir)
    tw = TimeWindowHandler(
        np.datetime64(args.start),
        np.datetime64(args.end),
        np.timedelta64(args.hours, "h"),
        np.timedelta64(args.hours, "h"),
    )
    failed = False
    for name, stream_info in streams.items():
        print(f"== stream {name} (type {stream_info['type']})")
        try:
            ds = build_reader(stream_info, tw, args.stage)
            print(f"   length: {ds.length()} windows")
            print(
                f"   source channels: {ds.get_source_num_channels()}, "
                f"target channels: {ds.get_target_num_channels()}, "
                f"coords size: {ds.get_coords_size()}, geoinfo size: {ds.get_geoinfo_size()}"
            )
            print(f"   target channels: {list(ds.target_channels)}")
            for idx in args.days:
                if idx >= ds.length():
                    print(f"   window {idx}: skipped (length is {ds.length()})")
                    continue
                print(f"   window {idx}:")
                tgt = ds.get_target(np.int64(idx))
                describe("target data", tgt.data)
                describe("target coords", tgt.coords)
                describe("target geoinfos", tgt.geoinfos)
                if ds.get_source_num_channels() > 0:
                    src = ds.get_source(np.int64(idx))
                    describe("source data", src.data)
        except Exception:
            failed = True
            print("   FAILED:")
            traceback.print_exc()
    print("\nRESULT:", "FAILED, see above" if failed else "all streams opened and read")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
