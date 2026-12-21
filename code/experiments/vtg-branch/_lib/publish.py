"""Render this project with the shared builders, keeping earlier experiments read-only."""
import contextlib, io, json, os, runpy, shutil, subprocess, sys, tempfile
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent
LIB = SHARED / '_lib'
PROJECTS = {PROJECT.name: 'VTG Branch'}
FAMILY = Path('grounding/start_branch')
RESULT = PROJECT / 'results' / FAMILY
WEB = PROJECT / 'artifacts/runs' / FAMILY / 'overview/web'
RUN = PROJECT / 'artifacts/runs' / FAMILY / 'pilot/96'
CATALOG = SHARED / 'artifacts/maintenance/family_catalog.json'
ENTRY = WEB / 'catalog_entry.json'
sys.path.insert(0, str(LIB))
import build_index, family_catalog

def write(target, content):
    assert target.resolve().is_relative_to(PROJECT)
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp = target.with_suffix(target.suffix+'.pending')
    tmp.write_bytes(content)
    tmp.replace(target)

def render_project():
    from detail import generate
    generate()
    names = ['detail.html','REPORT.md','APPENDIX.md']
    if (RUN/'metrics/timing.csv').is_file():
        from specification import generate as generate_specification
        names.append(generate_specification().name)
    with tempfile.TemporaryDirectory(dir=RUN/'validation') as d:
        sandbox = Path(d)
        local = sandbox / PROJECT.name
        dest = local / 'results' / FAMILY / 'pilot/96'
        dest.mkdir(parents=True)
        for name in names:
            shutil.copyfile(RESULT/'pilot/96'/name, dest/name)
        with patch.object(build_index,'ROOT',sandbox), patch.object(family_catalog,'ROOT',sandbox), \
             patch.dict(family_catalog.TOPICS,grounding='Video temporal grounding'), \
             patch.dict(family_catalog.FAMILIES,start_branch='시작 시각 분기와 종료 예측'):
            [entry] = family_catalog.build_family_catalog(PROJECTS)
        assert entry['html_count']==1 and entry['entry_count']==len(names)
        for path in (dest/'detail.html', sandbox/entry['href'], sandbox/entry['manifest']):
            write(PROJECT/path.relative_to(local),path.read_bytes())
        write(ENTRY,(json.dumps(entry,ensure_ascii=False,indent=2)+'\n').encode())

def landing():
    """Generate the combined index in temporary storage. Serve the bytes from memory."""
    import pilot_catalog, project_pilot_catalog, report_appendices
    meta = json.loads(CATALOG.read_text())
    entry = json.loads(ENTRY.read_text())
    families = [f for f in meta['families'] if f['href']!=entry['href']]+[entry]
    projects = {**build_index.PROJECTS, **PROJECTS}
    meta.update(families=families,project_order=list(projects))
    # Those three preparatory tasks edit registered results. Their output is
    # already reflected in the existing catalog and must stay untouched.
    with tempfile.TemporaryDirectory(dir=RUN/'validation') as d, \
         patch.object(build_index,'ROOT',Path(d)),patch.object(build_index,'PROJECTS',projects), \
         patch.object(pilot_catalog,'build_pilot_catalog',return_value=None), \
         patch.object(project_pilot_catalog,'build_project_pilot_catalogs',return_value=None), \
         patch.object(report_appendices,'build_report_appendices',return_value=None), \
         patch.object(family_catalog,'build_family_catalog',return_value=families), \
         contextlib.redirect_stdout(io.StringIO()):
        build_index.build()
        document = (Path(d)/'index.html').read_bytes()
    assert all(f['href'].encode() in document for f in families)
    return document, json.dumps(meta,ensure_ascii=False).encode()

def refresh():
    """Use the shared 8780 launcher with project-local logs and a read-only index handler."""
    path = LIB/'refresh_result_servers.py'
    logs = RUN/'logs'
    original_open, original_popen = Path.open, subprocess.Popen
    def log_file(p,*args,**kwargs):
        if p.parent.resolve()==CATALOG.parent.resolve() and p.name in ('serve_index.log','servers.json'):
            p = logs/p.name
        return original_open(p,*args,**kwargs)
    def launch(args,**kwargs):
        assert Path(args[-1]).resolve()==(LIB/'serve_index.py').resolve()
        return original_popen([*args[:-1],str(PROJECT/'_lib/serve_index.py')],**kwargs)
    with patch.object(Path,'open',log_file), patch.object(subprocess,'Popen',launch), \
         patch.object(os,'kill',side_effect=RuntimeError('A different service is running. Left untouched.')), \
         patch.object(sys,'argv',[str(path)]), contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(str(path),run_name='__main__')
    result=json.loads((logs/'servers.json').read_text())
    result['active_server']['log']=str(logs/'serve_index.log')
    write(logs/'servers.json',(json.dumps(result,indent=2)+'\n').encode())
    print(json.dumps(result,indent=2))
    with urlopen('http://127.0.0.1:8780/',timeout=5) as response:
        assert json.loads(ENTRY.read_text())['href'].encode() in response.read()

if __name__=='__main__':
    render_project()
    landing()
    refresh()
