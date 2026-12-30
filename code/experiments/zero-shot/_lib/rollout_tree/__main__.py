"""Detached supervisor. From zero-shot run PYTHONPATH=_lib .venv/bin/python -m rollout_tree."""
import argparse
import fcntl
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from .build import (LOGS, META, MODEL_NAME, PROJECT, VALID, now, read, save, setup)


def memory():
    root = Path("/sys/fs/cgroup")
    values = {a: int(b) for a, b in (row.split() for row in (root / "memory.stat").read_text().splitlines())}
    current = {k: values[k] for k in ("anon", "kernel", "file", "file_dirty", "file_writeback")}
    current["limit"] = int((root / "memory.max").read_text())
    return current


def log(snapshot, started, **fields):
    data = dict(snapshot, **fields, timestamp=now(), elapsed_seconds=time.monotonic()-started,
                memory_bytes=memory())
    save(META / "status.json", data)
    with (LOGS / "progress.log").open("a") as dst:
        detail = " ".join(f"{k}={v}" for k, v in data.items() if k not in ("memory_bytes", "by_model"))
        print(detail, file=dst, flush=True)


def stop(proc):
    if proc.poll() is None:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def run(stage):
    started = time.monotonic()
    module = {"merge": "rollout_tree.build", "expand": "rollout_tree.expand",
              "precision": "rollout_tree.precision"}[stage]
    default = dict(stage=stage, phase="launching", model=MODEL_NAME, completed=0, total=900,
                   percent=0, by_dataset={}, by_model={MODEL_NAME: 0}, eta_seconds=None,
                   eta_scope="current stage queries only, excludes validation")
    state = default
    for retry in range(4):
        # A supervisor invoked outside the project may have a relative
        # PYTHONPATH. Resolve the package independently of the child cwd.
        pythonpath = os.pathsep.join(filter(None, (str(PROJECT / "_lib"), os.getenv("PYTHONPATH"))))
        env = dict(os.environ, PYTHONPATH=pythonpath, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
                   OPENBLAS_NUM_THREADS="1",
                   TOKENIZERS_PARALLELISM="false", TREE_WORKERS=str(max(1, 8 >> retry)),
                   # Historical BF16 replay must preserve the original batch shapes.
                   ROLLOUT_TREE_BATCH=("128" if stage == "precision" else
                                       str(max(8, int(os.environ.get("ROLLOUT_TREE_BATCH", "128")) >> retry))),
                   TREE_PREFETCH=str(int(retry < 2)))
        worker_state = META / "worker.json"
        worker_state.unlink(missing_ok=True)
        with (LOGS / f"{stage}.log").open("ab", buffering=0) as f:
            proc = subprocess.Popen([sys.executable, "-u", "-m", module],
                                    cwd=PROJECT, start_new_session=True, stdin=subprocess.DEVNULL,
                                    stdout=f, stderr=subprocess.STDOUT, env=env)
        last, pressure = -1e6, None
        prev_phase = None
        try:
            while True:
                code = proc.poll()
                state = read(worker_state) if worker_state.exists() else default
                t = time.monotonic()
                if code is not None:
                    break
                if t-last >= 20 or (state["phase"] in ("gpu_smoke", "validating", "publishing")
                                    and state["phase"] != prev_phase and t-last >= 3):
                    log(state, started, state="running", worker=proc.pid, retries=retry)
                    last, prev_phase = t, state["phase"]
                mem = memory()
                busy = mem["anon"] + mem["kernel"] + mem["file_dirty"] + mem["file_writeback"]
                if mem["anon"] > min(110 * 2**30, mem["limit"] * .75) or busy > mem["limit"] * .8:
                    pressure = pressure or t
                    if t-pressure >= 15:
                        log(state, started, state="memory_pressure", worker=proc.pid, retries=retry)
                        stop(proc)
                else:
                    pressure = None
                time.sleep(1)
        finally:
            stop(proc)
        if code == 0:
            verified = read(VALID / {"merge": "merge.json", "expand": "complete.json",
                                     "precision": "precision.json"}[stage])
            assert verified["passed"] and verified["queries"] == 900
            log(state, started, state="complete", completed=900, percent=100, eta_seconds=0,
                exit_code=0, retries=retry)
            return
        log(state, started, state="failed" if retry == 3 else "restarting",
            exit_code=code, retries=retry)
        if retry < 3:
            time.sleep(12)
    raise RuntimeError(f"{stage} failed, see {LOGS / (stage + '.log')}")


def main():
    args = argparse.ArgumentParser(prog="python -m rollout_tree",
                                   description="Supervise rollout tree construction and recovery.")
    args.add_argument("stage", nargs="?", default="all", choices=["merge", "expand", "all", "precision"],
                      help="Run merge and expand by default. Use precision for the original 4-digit store.")
    stage = args.parse_args().stage
    setup()
    with (META / "supervisor.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if stage == "precision":
            run(stage)
            return
        if stage != "expand" and not (VALID / "merge.json").exists():
            run("merge")
        if stage != "merge" and not (VALID / "complete.json").exists():
            if not read(VALID / "merge.json")["passed"]:
                raise RuntimeError("stage 1 validation required")
            run("expand")


if __name__ == "__main__":
    main()

