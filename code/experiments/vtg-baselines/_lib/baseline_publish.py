"""Publish the completed pilot to the shared localhost viewer without editing older results.

Run with the project's Python environment after both evaluation files and the three
reports are final. Only the two explicitly allowed viewer processes on 8780 can
be replaced. Shared builders render against a temporary copy of this family.
"""
from __future__ import annotations

import contextlib
import fcntl
import io
import json
import os
from pathlib import Path
import runpy
import shutil
import signal
import subprocess
import sys
import tempfile
from unittest.mock import patch
from urllib.request import urlopen

import baseline_view as view
from baseline_view import PROJECT, SHARED, RUN, RESULT, FAMILY, SCOPE, OUT, write, encode

LIB = SHARED / "_lib"
CATALOG = SHARED / "artifacts/maintenance/family_catalog.json"
ENTRY = PROJECT / "artifacts/runs" / FAMILY / "overview/web/catalog_entry.json"
LAUNCHER = LIB / "refresh_result_servers.py"
SERVER = PROJECT / "_lib/serve_index.py"
RETIRED = SHARED / "vtg-branch/_lib/serve_index.py"
PROJECTS = {PROJECT.name: "VTG Baselines"}
FILES = ("detail.html", "REPORT.md", "APPENDIX.md", "SPECIFICATION.md")
BASE = "http://127.0.0.1:8780/"
sys.path.insert(0, str(LIB))
import build_index
import family_catalog


def render():
    for name in FILES[1:]:
        if not (OUT / name).read_text().strip():
            raise ValueError("Missing document: " + name)
    index = view.generate()
    with tempfile.TemporaryDirectory(dir=RUN / "validation") as temp:
        sandbox = Path(temp)
        local = sandbox / PROJECT.name
        dest = local / "results" / FAMILY / SCOPE
        dest.mkdir(parents=True)
        for name in FILES:
            shutil.copyfile(OUT / name, dest / name)
        with patch.object(build_index, "ROOT", sandbox), patch.object(family_catalog, "ROOT", sandbox), \
             patch.dict(family_catalog.TOPICS, grounding="Video temporal grounding"), \
             patch.dict(family_catalog.FAMILIES, gt_sft="Base와 GT-SFT 구간 비교"):
            [entry] = family_catalog.build_family_catalog(PROJECTS)
        assert entry["html_count"] == 1 and entry["entry_count"] == len(FILES)
        assert entry["default"] == "pilot/96/detail.html"
        manifest = json.loads((sandbox / entry["manifest"]).read_text())
        node = manifest["navigation"]["children"][0]["children"][0]["children"][0]
        assert node["result"] == entry["default"] and node["report"] == "pilot/96/REPORT.md"
        assert sorted(node["documents"]) == ["pilot/96/APPENDIX.md","pilot/96/SPECIFICATION.md"]
        for path in (dest / "detail.html", sandbox / entry["href"], sandbox / entry["manifest"]):
            write(PROJECT / path.relative_to(local), path.read_bytes())
        write(ENTRY, encode(entry))
    return index


def previous_families(meta):
    return [f for f in meta["families"] if f["project"] not in {"vtg-branch", PROJECT.name}]


def landing():
    """Reuse the shared catalog without invoking its mutating preparatory steps."""
    import pilot_catalog, project_pilot_catalog, report_appendices
    meta = json.loads(CATALOG.read_text())
    entry = json.loads(ENTRY.read_text())
    families = previous_families(meta) + [entry]
    projects = {k:v for k,v in build_index.PROJECTS.items() if k != "vtg-branch"}
    for f in families:
        projects.setdefault(f["project"], f["project_label"])
    projects.update(PROJECTS)
    meta.update(families=families, project_order=list(projects))
    with tempfile.TemporaryDirectory(dir=RUN / "validation") as temp, \
         patch.object(build_index, "ROOT", Path(temp)), patch.object(build_index, "PROJECTS", projects), \
         patch.object(pilot_catalog, "build_pilot_catalog", return_value=None), \
         patch.object(project_pilot_catalog, "build_project_pilot_catalogs", return_value=None), \
         patch.object(report_appendices, "build_report_appendices", return_value=None), \
         patch.object(family_catalog, "build_family_catalog", return_value=families), \
         contextlib.redirect_stdout(io.StringIO()):
        build_index.build()
        document = (Path(temp) / "index.html").read_bytes()
    assert all(f["href"].encode() in document for f in families)
    assert b"vtg-branch/results/" not in document
    return document, encode(meta).encode()


def _script(proc):
    """Match an actual Python script argument, never a substring in a shell command."""
    try:
        if proc.stat().st_uid != os.getuid():
            return None
        args = (proc / "cmdline").read_bytes().decode().strip("\0").split("\0")
        if not Path(args[0]).name.startswith("python"):
            return None
        script = next((a for a in args[1:] if a not in {"-u", "-B"}), "")
        if not Path(script).is_absolute():
            return None
        return Path(script).resolve()
    except (OSError, UnicodeDecodeError):
        return None


def _listener():
    """Resolve the 8780 listening socket to its owner, failing closed on ambiguity."""
    inodes = set()
    for table in (Path("/proc/net/tcp"), Path("/proc/net/tcp6")):
        if not table.is_file():
            continue
        for row in table.read_text().splitlines()[1:]:
            fields = row.split()
            if fields[3] == "0A" and int(fields[1].split(":")[-1],16) == 8780:
                inodes.add("socket:[" + fields[9] + "]")
    if not inodes:
        return None
    owners = []
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        script = _script(proc)
        if script not in (SERVER, RETIRED):
            continue
        try:
            for fd in (proc / "fd").iterdir():
                try:
                    if os.readlink(fd) in inodes:
                        owners.append((int(proc.name),script))
                        break
                except OSError:
                    continue
        except OSError:
            continue
    if len(inodes) != 1 or len(owners) != 1:
        raise RuntimeError("8780 belongs to an unrecognized service. No server was stopped.")
    return owners[0]


def refresh():
    """Use the approved launcher, with its log destinations and kill scope restricted."""
    logs = RUN / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    owner = _listener()
    if owner and owner[1] == SERVER:
        with urlopen(BASE,timeout=10) as h:
            if h.read() == landing()[0]:
                return dict(action="reused", pid=owner[0])
    started = []
    original_kill = os.kill
    start = Path(f"/proc/{owner[0]}/stat").read_text().rsplit(")",1)[1].split()[19] if owner else None
    original_open, original_popen = Path.open, subprocess.Popen
    def local_log(p, *args, **kwargs):
        if p.parent.resolve() == CATALOG.parent and p.name in ("serve_index.log", "servers.json"):
            p = logs / p.name
        return original_open(p,*args,**kwargs)
    def launch(args, **kwargs):
        if Path(args[-1]).resolve() != LIB / "serve_index.py" or _listener() is not None:
            raise RuntimeError("Refusing to launch over a live service")
        process = original_popen([*args[:-1],str(SERVER)], **kwargs)
        started.append(process.pid)
        return process
    def restricted_stop(pid, sig):
        if owner is None or pid != owner[0] or sig != signal.SIGTERM:
            raise PermissionError("Unrelated server left untouched")
        # Recheck the owner and Linux process start time just before termination.
        proc = Path(f"/proc/{pid}")
        if (_listener() != owner or _script(proc) != owner[1] or
                proc.joinpath("stat").read_text().rsplit(")",1)[1].split()[19] != start):
            raise RuntimeError("8780 ownership changed, stopping publication")
        original_kill(pid,sig)
    # Restrict the launcher's process discovery to the exact permitted owner.
    # An unrelated legacy viewer must never receive even a cleanup signal.
    original_iterdir = Path.iterdir
    def scoped_processes(p):
        if p == Path("/proc"):
            return iter([p / str(owner[0])] if owner else [])
        return original_iterdir(p)
    with patch.object(Path,"open",local_log), patch.object(subprocess,"Popen",launch), \
         patch.object(Path,"iterdir",scoped_processes), patch.object(os,"kill",restricted_stop), patch.object(sys,"argv",[str(LAUNCHER),"--restart"]), \
         contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(str(LAUNCHER),run_name="__main__")
    actual = _listener()
    if len(started) != 1 or actual != (started[0],SERVER):
        raise RuntimeError("Could not confirm the baseline viewer on localhost:8780")
    state = json.loads((logs / "servers.json").read_text())
    state["active_server"]["log"] = str(logs / "serve_index.log")
    state["stopped_servers"] = [dict(pid=owner[0],script=str(owner[1]),action="stopped")] if owner else []
    write(logs / "servers.json",encode(state))
    return dict(action="replaced" if owner else "started", pid=actual[0])


def main():
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    (RUN / "validation").mkdir(parents=True,exist_ok=True)
    with (RUN / "metadata/publication.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        index = render()
        landing()
        import baseline_validate
        server = refresh()
        result = baseline_validate.verify(index)
        result["server"] = server
        write(RUN / "validation/viewer.json",encode(result))
        print(encode(result),flush=True)


if __name__ == "__main__":
    main()
