#!/usr/bin/env python
"""
Make an SDSS (or DSS) color cutout centered on a galaxy with a circle overlaid.

Usage:
    sdss_cutout.py NAME    [-o out.png] [--fov 10] [--diam 9] [--survey sdss|dss|dss2r|dss2b]
    sdss_cutout.py RA DEC  [-o out.png] [--fov 10] [--diam 9] [--name NAME]

--survey sdss   SDSS DR18 color (SkyServer ImgCutout), default; northern sky only
--survey dss    DSS2 color (CDS hips2fits), all-sky
--survey dss2r  DSS2 red  (CDS hips2fits), all-sky, grayscale
--survey dss2b  DSS2 blue (CDS hips2fits), all-sky, grayscale

NAME is resolved to RA/DEC via CDS Sesame (SIMBAD/NED/VizieR), e.g. NGC5194.
RA/DEC in decimal degrees, or sexagesimal ("12:30:49.4" "+12:23:28").
FOV and circle diameter are in arcmin.
"""
import argparse
import io
import re
import sys
import urllib.parse
import urllib.request

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from PIL import Image

URL = "https://skyserver.sdss.org/dr18/SkyServerWS/ImgCutout/getjpeg"
HIPS2FITS = "https://alasky.cds.unistra.fr/hips-image-services/hips2fits"
HIPS = {"dss":   "CDS/P/DSS2/color",
        "dss2r": "CDS/P/DSS2/red",
        "dss2b": "CDS/P/DSS2/blue"}


def get_image(survey, ra, dec, fov, npix):
    """Return a PIL image of size npix x npix, fov [arcmin], North up, East left."""
    if survey == "sdss":
        scale = fov * 60.0 / npix                  # arcsec/pixel
        q = urllib.parse.urlencode(dict(ra=ra, dec=dec, scale=scale,
                                        width=npix, height=npix))
        url = f"{URL}?{q}"
    else:
        q = urllib.parse.urlencode(dict(hips=HIPS[survey], ra=ra, dec=dec,
                                        fov=fov / 60.0, width=npix, height=npix,
                                        projection="TAN", format="jpg"))
        url = f"{HIPS2FITS}?{q}"
    with urllib.request.urlopen(url, timeout=120) as r:
        return Image.open(io.BytesIO(r.read()))


def parse_coord(ra, dec):
    if ":" in ra or " " in ra.strip():
        h, m, s = [float(x) for x in ra.replace(":", " ").split()]
        ra = 15.0 * (h + m / 60 + s / 3600)
    else:
        ra = float(ra)
    if ":" in dec or " " in dec.strip():
        sign = -1 if dec.strip().startswith("-") else 1
        d, m, s = [abs(float(x)) for x in dec.replace(":", " ").split()]
        dec = sign * (d + m / 60 + s / 3600)
    else:
        dec = float(dec)
    return ra, dec


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pos", nargs="+", metavar="NAME | RA DEC",
                   help="object name, or RA and DEC")
    p.add_argument("-o", "--out", default=None, help="output PNG")
    p.add_argument("--fov", type=float, default=10.0, help="field of view [arcmin]")
    p.add_argument("--diam", type=float, default=9.0, help="circle diameter [arcmin]")
    p.add_argument("--npix", type=int, default=1200, help="image size [pixels], max 2048")
    p.add_argument("--name", default=None, help="label for the plot title")
    p.add_argument("--survey", default="sdss", choices=["sdss"] + list(HIPS),
                   help="image survey (default: sdss)")
    # protect negative sexagesimal DEC (e.g. -05:42:40) from being seen as an option
    argv = [" " + x if re.match(r"^-\d+[: ]", x) else x for x in sys.argv[1:]]
    a = p.parse_args(argv)

    if len(a.pos) == 1:
        from astropy.coordinates import SkyCoord
        from astropy.coordinates.name_resolve import NameResolveError
        obj = a.pos[0]
        try:
            c = SkyCoord.from_name(obj)
        except NameResolveError as e:
            sys.exit(f"Could not resolve '{obj}': {e}")
        ra, dec = c.ra.deg, c.dec.deg
        if a.name is None:
            a.name = obj.replace(" ", "")
        print(f"{obj}: RA={c.ra.to_string(unit='hour', sep=':', precision=2)} "
              f"DEC={c.dec.to_string(sep=':', precision=1, alwayssign=True)}")
    elif len(a.pos) == 2:
        ra, dec = parse_coord(*a.pos)
    else:
        p.error("give either NAME, or RA DEC")
    img = get_image(a.survey, ra, dec, a.fov, a.npix)
    cmap = None if img.mode in ("RGB", "RGBA") else "gray"

    # extent in arcmin offsets; RA increases to the left (East left)
    h = a.fov / 2
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.imshow(img, cmap=cmap, extent=[h, -h, -h, h], origin="upper")
    ax.add_patch(Circle((0, 0), a.diam / 2, fill=False, ec="cyan", lw=1.5))
    ax.plot(0, 0, "+", color="red", ms=10)
    ax.set_xlim(h, -h)
    ax.set_ylim(-h, h)
    ax.set_xlabel(r"$\Delta\alpha$ [arcmin]")
    ax.set_ylabel(r"$\Delta\delta$ [arcmin]")
    title = f"{a.survey.upper()}  RA={ra:.5f}  DEC={dec:+.5f}   FOV={a.fov}'  circle D={a.diam}'"
    if a.name:
        title = f"{a.name}   " + title
    ax.set_title(title, fontsize=10)

    tag = a.survey
    out = a.out or (f"{a.name}_{tag}.png" if a.name else f"{tag}_{ra:.4f}_{dec:+.4f}.png")
    fig.savefig(out, dpi=120, bbox_inches="tight")
    print(out)


if __name__ == "__main__":
    main()
