"""Use the same frame reader and comparison-first layout in both reports."""
from pathlib import Path
HERE=Path(__file__).parent

def configure(html,js,css):
    assert html.index('<section id="board"') < html.index('<div id="layout" hidden>')
    if 'id="all-scores"' in html:
        css+='\n'+(HERE.parent/'compare.css').read_text().split('.split-row')[0]
    css+='\n'+(HERE/'frames.css').read_text()
    js=(HERE/'frames.js').read_text()+'\n'+js
    return html,js,css
