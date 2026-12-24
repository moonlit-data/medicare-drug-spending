"""Compare rebuilt charts with the published ones, pixel by pixel.

    python tests/compare_charts.py <published_dir> <rebuilt_dir>

PNG bytes differ between operating systems even when the chart is the same,
so GitHub Actions compares the pictures instead. The numbers behind them
(results/*.csv, *.json) are still compared byte for byte.
"""
import pathlib
import shutil
import sys
import tempfile

from matplotlib.testing.compare import compare_images

TOLERANCE = 2.0  # root-mean-square difference on the 0-255 colour scale


def main(published, rebuilt):
    published, rebuilt = pathlib.Path(published), pathlib.Path(rebuilt)
    names = sorted(p.name for p in published.glob("*.png"))
    if not names or names != sorted(p.name for p in rebuilt.glob("*.png")):
        sys.exit("the two folders do not hold the same charts")
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        for name in names:
            # work on a copy: compare_images writes a diff image next to it
            actual = shutil.copy(rebuilt / name, tmp)
            # tol=-1 returns the measured difference, or None if the pixels are identical;
            # charts of different sizes raise ImageComparisonFailure
            diff = compare_images(str(published / name), actual, tol=-1, in_decorator=True)
            rms = diff["rms"] if diff else 0.0
            print(f"{name}: rms {rms:.3f}")
            if rms > TOLERANCE:
                failed.append(name)
    if failed:
        sys.exit(f"charts changed: {', '.join(failed)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
