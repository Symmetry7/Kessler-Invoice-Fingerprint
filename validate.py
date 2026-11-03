"""Usage: python validate.py outputs/  ->  outputs/validation_report.md"""
import sys


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: python validate.py <outputs-dir>")
    sys.exit("validate: not implemented yet")


if __name__ == "__main__":
    main(sys.argv)
