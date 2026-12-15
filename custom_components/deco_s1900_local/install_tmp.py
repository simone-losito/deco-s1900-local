"""Explicit CLI installer for isolated TMP dependencies; never run on HA startup."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

UPSTREAM = "pydeco @ https://github.com/mthsg/pydeco/archive/1e187b68befbc0dfc8f30b19fa5e229cc91388f9.zip"


def check(worker, packages):
    result = subprocess.run(
        [sys.executable, "-I", "-S", str(worker), str(packages)],
        input=json.dumps({"operation": "selftest"}), text=True,
        capture_output=True, timeout=30, check=True,
    )
    if not json.loads(result.stdout).get("ok"):
        raise RuntimeError("TMP import self-test failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("/config"))
    parser.add_argument("--check", action="store_true", help="Check existing runtime without modifying it")
    args = parser.parse_args()
    worker = Path(__file__).with_name("tmp_worker.py").resolve()
    root = args.config / "deco_tmp_runtime"
    target = root / "packages"
    if args.check:
        check(worker, target)
        print("TMP runtime import check OK")
        return
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if target.exists():
        check(worker, target)
        print("Existing runtime works in this interpreter; no changes made")
        return
    stage = Path(tempfile.mkdtemp(prefix=".tmp-install-", dir=root))
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "--isolated", "install",
             "--disable-pip-version-check", "--target", str(stage),
             "paramiko==4.0.0", UPSTREAM],
            check=True,
        )
        check(worker, stage)
        if target.exists():
            raise RuntimeError("Runtime appeared during installation; refusing overwrite")
        stage.rename(target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    print("TMP packages installed; repeat --check in HA Core's interpreter")


if __name__ == "__main__":
    main()
