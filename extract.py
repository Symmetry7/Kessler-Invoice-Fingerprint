"""Usage: python extract.py pack/<file>.pdf  ->  outputs/<file>.json"""
import sys
from pathlib import Path

from core.json_out import write_json
from suppliers.kessler import extract


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: python extract.py <path-to-pdf>")
    pdf_path = Path(argv[1])
    out_path = Path("outputs") / (pdf_path.stem + ".json")
    write_json(extract(pdf_path), out_path)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main(sys.argv)
