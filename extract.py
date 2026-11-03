"""Usage: python extract.py pack/<file>.pdf  ->  outputs/<file>.json"""
import sys


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: python extract.py <path-to-pdf>")
    sys.exit("extract: not implemented yet")


if __name__ == "__main__":
    main(sys.argv)
