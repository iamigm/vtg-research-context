"""Serve the experiment index and all viewers with video byte-range support."""
import io
import os
import posixpath
import sys
from pathlib import Path
from urllib.parse import urlsplit,unquote,quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'zero-shot/_lib'))
from build_index import build
import timelens_top30_serve as server
from result_layout import relocate_path
from rollout_storage import managed_json, packed_path, read_bytes


class IndexHandler(server.GalleryHandler):
    def guess_type(self, path):
        # Browsers otherwise assume windows-1252 for directly opened Markdown.
        # The formatted version is provided by the family viewer's report tab.
        if Path(path).suffix.lower() == '.md':
            return 'text/plain; charset=utf-8'
        return super().guess_type(path)

    def send_head(self):
        if self.path.split('?', 1)[0] == '/':
            self.path = '/index.html'
        parts=urlsplit(self.path)
        old=Path(str(ROOT / unquote(parts.path).lstrip('/')).replace('/home1/irteam/','/home/irteam/'))
        new=relocate_path(old)
        if str(new)!=str(old):
            target='/' + new.relative_to(Path(str(ROOT).replace('/home1/irteam/','/home/irteam/'))).as_posix()
            # Preserve the notebook proxy's path prefix when following an old bookmark.
            target = posixpath.relpath(target, posixpath.dirname(unquote(parts.path)))
            if new.is_dir():
                target += '/'
            self.send_response(302)
            self.send_header('Location',quote(target,safe='/')+('?' + parts.query if parts.query else ''))
            self.send_header('Content-Length','0')
            self.end_headers()
            return None
        # Keep historical viewer URLs and file contents stable. Restrict the
        # fallback to archived data under the served experiments directory.
        path = Path(self.translate_path(self.path))
        if not path.exists() and path.resolve().is_relative_to(ROOT.resolve()):
            target = (path.name.endswith('.json.gz') and
                      '/attribution/greedy_attribution/pilot/900/targets/' in str(path))
            if target or (path.suffix == '.json' and managed_json(path)):
                physical = packed_path(path)
                if physical.is_file() and physical.resolve().is_relative_to(ROOT.resolve()):
                    data = read_bytes(path)
                    self.byte_count = None
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/gzip' if target else 'application/json')
                    self.send_header('Content-Length', str(len(data)))
                    self.send_header('Cache-Control', 'no-cache')
                    self.end_headers()
                    return io.BytesIO(data)
        return super().send_head()

    def translate_path(self, path):
        return str(relocate_path(Path(super().translate_path(path))))


if __name__ == '__main__':
    build(project=os.environ.get('RESULT_STUDIO_BUILD_PROJECT') or None)
    server.ROOT = ROOT
    server.LANDING = '/index.html'
    server.GalleryHandler = IndexHandler
    if '--port' not in sys.argv:
        sys.argv.extend(['--port', '8780'])
    server.main()
