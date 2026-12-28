"""Check tracked Git paths for common cross-platform checkout problems."""
import argparse
import json
import re
import subprocess
import sys
import unicodedata

DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])", re.I)


def inspect_paths(paths):
    seen = {}
    for path in sorted(set(paths)):
        parts = path.split("/")
        key = ()
        for i, part in enumerate(parts):
            prefix = "/".join(parts[:i + 1])
            kind = "file" if i == len(parts) - 1 else "directory"
            key += (unicodedata.normalize("NFC", part.casefold()),)
            if key in seen:
                original, previous = seen[key]
                if original != prefix or previous != kind:
                    yield {"code": "collision", "path": path, "prefix": prefix,
                           "conflicts_with": original}
                continue
            seen[key] = prefix, kind
            if DEVICE.fullmatch(part.split(".")[0].rstrip(" ")):
                yield {"code": "reserved-device", "path": prefix}
            if part.endswith((" ", ".")):
                yield {"code": "trailing-space-or-dot", "path": prefix}
            if re.search(r'[<>:"\\|?*\x00-\x1f]', part):
                yield {"code": "invalid-character", "path": prefix}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--json", action="store_true", help="print a JSON array")
    args = parser.parse_args(argv)
    try:
        root = subprocess.check_output(["git", "-C", args.repo, "rev-parse",
                                        "--show-toplevel"]).decode().rstrip("\n")
        data = subprocess.check_output(["git", "-C", root, "ls-files", "-z"])
        issues = list(inspect_paths(data.decode().split("\0")[:-1]))
    except (OSError, UnicodeError, subprocess.CalledProcessError) as exc:
        print(f"Cannot read Git index: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(issues, indent=2))
    else:
        for item in issues:
            detail = ""
            if "prefix" in item:
                detail = f" ({item['prefix']!a} conflicts with {item['conflicts_with']!a})"
            print(f"{item['code']}: {item['path']!a}{detail}")
        print(f"{len(issues)} issue(s)")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
