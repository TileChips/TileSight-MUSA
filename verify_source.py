"""Verify or deliberately refresh the local source inventory."""
import argparse
from scripts.tilesight_checkout import MANIFEST, manifest_text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="replace the inventory after reviewed source changes")
    args = parser.parse_args()
    actual = manifest_text()
    if args.refresh:
        MANIFEST.write_bytes(actual.encode("utf-8"))
    expected = MANIFEST.read_text(encoding="utf-8") if MANIFEST.is_file() else ""
    if not actual or actual != expected:
        for row in sorted(set(expected.splitlines()) ^ set(actual.splitlines())):
            print(row)
        raise SystemExit("Source inventory mismatch. Review the files before refreshing.")
    print(f"PASS: {len(actual.splitlines())} source files")


if __name__ == "__main__":
    main()
