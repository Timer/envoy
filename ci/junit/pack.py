#!/usr/bin/env python3
"""Pack the JUnit XML that collect.py collected as it is kept in the bucket.

Each run, `<in>/<workflow>/<run id>/` with its run.json and the XML of its jobs, becomes, under
`<out>/<day the run was created>/`:

- `<run id>.tar.gz`, of the run's directory, if any XML was collected for it.
- `<run id>.json`, its run.json, which says that the run was collected, whether or not any tests
  were executed in it. A run that could not all be looked at is `<run id>.partial.json` instead,
  so that it is collected again.

The JSON is for finding runs without opening their archives, and is to be uploaded after them,
as it is what says that a run is there.
"""

import argparse
import json
import os
import re
import sys
import tarfile


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--junit-dir", default="junit")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    runs = archives = 0
    for workflow in sorted(os.listdir(args.junit_dir)) if os.path.isdir(args.junit_dir) else []:
        for run_id in sorted(os.listdir(os.path.join(args.junit_dir, workflow))):
            src = os.path.join(args.junit_dir, workflow, run_id)
            try:
                with open(os.path.join(src, "run.json")) as f:
                    meta = json.load(f)
            except (FileNotFoundError, NotADirectoryError, json.JSONDecodeError) as e:
                print(f"{src}: no run.json ({e})")
                continue
            day = (meta.get("created_at") or "")[:10]
            if not run_id.isdigit() or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
                print(f"{src}: unexpected run ({run_id}, created {day!r})")
                continue
            dest = os.path.join(args.out, day)
            os.makedirs(dest, exist_ok=True)
            if any(name.endswith(".xml") for _, _, names in os.walk(src) for name in names):
                with tarfile.open(os.path.join(dest, f"{run_id}.tar.gz"), "w:gz") as tar:
                    tar.add(src, arcname=run_id)
                archives += 1
            name = f"{run_id}.partial.json" if meta.get("incomplete") else f"{run_id}.json"
            with open(os.path.join(dest, name), "w") as f:
                json.dump(meta, f)
            runs += 1
    print(f"{runs} runs, {archives} with XML")


if __name__ == "__main__":
    sys.exit(main())
