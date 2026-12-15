#!/usr/bin/env python
"""Convert a FITS binary table to CSV.

Usage:  fits2csv.py input.fits [output.csv] [--hdu N] [--cols A,B,C] [--list]
"""
import argparse
import os
from astropy.table import Table


def main():
    p = argparse.ArgumentParser(description="Convert a FITS bintable to CSV")
    p.add_argument("fitsfile", help="input FITS file")
    p.add_argument("csvfile", nargs="?", help="output CSV (default: same name, .csv)")
    p.add_argument("--hdu", type=int, default=1, help="HDU number of the table (default 1)")
    p.add_argument("--cols", help="comma-separated list of columns to keep (default: all)")
    p.add_argument("--list", action="store_true", help="list the column names, types and units, then exit")
    args = p.parse_args()

    t = Table.read(args.fitsfile, hdu=args.hdu)
    if args.list:
        for c in t.colnames:
            dt = t[c].dtype
            if dt.kind == "S":
                dtype = f"str{dt.itemsize}"
            elif dt.kind == "U":
                dtype = f"str{dt.itemsize // 4}"
            else:
                dtype = dt.name
            unit = t[c].unit or ""
            print(f"{c:20s} {dtype:10s} {unit}")
        return
    out = args.csvfile or os.path.splitext(args.fitsfile)[0] + ".csv"
    if args.cols:
        cols = [c.strip() for c in args.cols.split(",") if c.strip()]
        missing = [c for c in cols if c not in t.colnames]
        if missing:
            p.error(f"unknown column(s): {', '.join(missing)}\navailable: {', '.join(t.colnames)}")
        t = t[cols]
    t.write(out, format="csv", overwrite=True)
    print(f"Wrote {out}: {len(t)} rows, {len(t.colnames)} columns")


if __name__ == "__main__":
    main()
