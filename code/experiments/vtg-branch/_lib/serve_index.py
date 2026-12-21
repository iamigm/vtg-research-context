"""One loopback server using the existing range, relocation and Markdown support."""
import io, sys, threading
from urllib.parse import urlsplit
from publish import landing, ENTRY, CATALOG, LIB
# publish adds the shared library first. Only its handler is imported.
import serve_index as shared

assert shared.__file__ and (LIB/'serve_index.py').samefile(shared.__file__)
lock = threading.Lock()
state = {}

def documents():
    with lock:
        key=(ENTRY.stat().st_mtime_ns,CATALOG.stat().st_mtime_ns)
        if state.get('key')!=key:
            html,js=landing()
            state.update(key=key,index=html,catalog=js)
        return state

class Handler(shared.IndexHandler):
    def send_head(self):
        path=urlsplit(self.path).path
        if path not in ('/', '/index.html', '/artifacts/maintenance/family_catalog.json'):
            return super().send_head()
        is_catalog=path.endswith('.json')
        body=documents()['catalog' if is_catalog else 'index']
        self.byte_count=None
        self.send_response(200)
        self.send_header('Content-Type',('application/json' if is_catalog else 'text/html')+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        return io.BytesIO(body)

if __name__=='__main__':
    documents()
    shared.server.ROOT=shared.ROOT
    shared.server.LANDING='/index.html'
    shared.server.GalleryHandler=Handler
    sys.argv=[sys.argv[0],'--port','8780']
    shared.server.main()
