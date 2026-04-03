#!/usr/bin/env python3
import sys
import subprocess
import json
import argparse

def main():
    parser = argparse.ArgumentParser(description="PyVersionsHelper: List available versions and supported platforms for a package")
    parser.add_argument("package", help="Package to check versions for")
    parser.add_argument("-n", "--limit", default="15", help="Number of recent versions to display (default: 15, 'all' for all)")
    args = parser.parse_args()

    pkg_name = args.package
    url = f"https://pypi.org/pypi/{pkg_name}/json"
    print(f"Fetching version info for '{pkg_name}'...")
    try:
        # Use curl to avoid python SSL certificate warnings on macOS
        res = subprocess.run(["curl", "-s", url], capture_output=True, text=True)
        if res.returncode != 0 or not res.stdout.strip():
            print(f"Failed to fetch data for {pkg_name}.")
            sys.exit(1)
        data = json.loads(res.stdout)
        if "info" not in data or "releases" not in data:
            print(f"Package '{pkg_name}' not found on PyPI.")
            sys.exit(1)
    except Exception as e:
        print(f"Error fetching versions: {e}")
        sys.exit(1)

    releases = data.get("releases", {})
    if not releases:
        print("No releases found.")
        sys.exit(0)

    print(f"\nAvailable versions for {pkg_name}:")
    
    limit_arg = str(args.limit).lower()
    if limit_arg == "all" or limit_arg == "0":
        limit = 0
    else:
        try:
            limit = int(limit_arg)
        except ValueError:
            print(f"Invalid limit: {args.limit}. Must be an integer or 'all'.")
            sys.exit(1)

    if limit > 0:
        versions = list(releases.keys())[-limit:]
        if len(releases) > limit:
            print(f"(Showing latest {limit} of {len(releases)} versions)")
    else:
        versions = list(releases.keys())
        print(f"(Showing all {len(releases)} versions)")

    for version in reversed(versions):
        dists = releases[version]
        platforms = set()
        for dist in dists:
            if dist['packagetype'] == 'bdist_wheel':
                filename = dist.get('filename', '')
                if filename.endswith(".whl"):
                    parts = filename[:-4].split('-')
                    if len(parts) >= 5:
                        plat = parts[-1].lower()
                        if "mac" in plat:
                            if "arm64" in plat: platforms.add("macOS (Apple Silicon)")
                            elif "x86_64" in plat: platforms.add("macOS (Intel)")
                            elif "universal2" in plat: platforms.add("macOS (Universal)")
                            else: platforms.add("macOS")
                        if "win" in plat: platforms.add("Windows")
                        if "linux" in plat or "manylinux" in plat or "musllinux" in plat: platforms.add("Linux")
            elif dist['packagetype'] == 'sdist':
                platforms.add("Source")
                
        plats_str = ", ".join(sorted(platforms)) if platforms else "Unknown/None"
        print(f"  {version.ljust(15)} -> Platforms: {plats_str}")

    if limit > 0 and len(releases) > limit:
        print("\n(Use '--limit all' flag to see all versions)")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAborted.")
        sys.exit(1)
