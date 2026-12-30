import argparse, json, sys
from .core import build_manifest, save_manifest, read_manifest, verify_manifest

def main():
    parser = argparse.ArgumentParser(description="Create or verify SHA-256 file manifests.")
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("create"); c.add_argument("directory"); c.add_argument("-o", "--output", default="SHA256-MANIFEST.json")
    v = sub.add_parser("verify"); v.add_argument("directory"); v.add_argument("manifest")
    args = parser.parse_args()
    try:
        if args.command == "create":
            save_manifest(build_manifest(args.directory), args.output)
            print(f"Manifest written to {args.output}")
        else:
            result = verify_manifest(args.directory, read_manifest(args.manifest))
            print(json.dumps(result, indent=2))
            if result["modified"] or result["missing"] or result["invalid"]: raise SystemExit(1)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr); raise SystemExit(2)
if __name__ == "__main__": main()
