"""Shared paths and the cell command used by the baseline and protocol runners."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)

from prt import integrity  # noqa: E402

VENV_PY = os.path.join(PKG, "private", "venv", "bin", "python")
DRIVER = os.path.join(PKG, "src", "drive_cell.py")
UPSTREAM_SETUP = os.path.join(PKG, "private", "code", "metadentify", "experiments", "paper", "adjustment.py")
CLEAN_ENV = {"HOME": "/tmp/study-run-home", "PATH": "/usr/bin:/bin", "WANDB_MODE": "disabled"}


def cell_cmd(out_json, work_dir, adjustment, scale, source="upstream", prior="binary", proxy=True):
    cmd = [VENV_PY, DRIVER, "--source", source, "--adjustment", adjustment,
           "--out_json", out_json, "--work_dir", work_dir, "--prior", prior,
           "--proxy" if proxy else "--no-proxy"]
    if source == "upstream":
        cmd += ["--upstream_setup", UPSTREAM_SETUP]
    for key, value in scale.items():
        cmd += [f"--{key}", str(value)]
    return cmd
