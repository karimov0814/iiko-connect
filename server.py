import base64
import json
import os
import secrets
import sys
import webbrowser
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from src.importer import parse, validate
from src.matching import read_catalog, match
from src.iiko import Client, data_dir
from src.settings import ProductSettings
from src import i18n, updater
import subprocess
from src.excel import convert as convert_excel
CLIENT = Client()
CLIENT.root = None  # the user enters the iiko server on first start
API_LOCK = threading.Lock()
UPDATE_LOCK = threading.Lock()
IDLE_LIMIT = int(os.environ.get('IIKO_IDLE', '150'))  # seconds without a browser heartbeat before auto-exit
LAST_PING = time.time()
NONCE = secrets.token_urlsafe(32)
ROOT = Path(sys._MEIPASS) if getattr(sys, 'frozen', False) else Path(__file__).parent
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get('Host') not in ('127.0.0.1:8765','localhost:8765'):
            self.send_error(403); return
        if self.path in ('/?lang=uz', '/?lang=ru'):
            # Remember the chosen language in a cookie and go back to the page.
            self.send_response(303); self.send_header('Location', '/')
            self.send_header('Set-Cookie', 'lang=' + self.path[-2:] + '; Path=/; Max-Age=31536000; SameSite=Strict')
            self.end_headers(); return
        if self.path != '/':
            self.send_error(404); return
        lang = 'ru' if 'lang=ru' in (self.headers.get('Cookie') or '').replace(' ', '').split(';') else 'uz'
        html = (ROOT / 'web/index.html').read_text(encoding='utf-8').replace('__API_NONCE__', NONCE).replace('__LANG__', lang)
        body = i18n.page(html, lang).encode()
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        try:
            if self.headers.get('Origin') not in (None, 'http://127.0.0.1:8765', 'http://localhost:8765'):
                raise ValueError('Origin rad etildi')
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size < 15 * 1024 * 1024:
                raise ValueError('So‘rov hajmi noto‘g‘ri')
            if self.headers.get('Host') not in ('127.0.0.1:8765','localhost:8765') or self.headers.get('X-App-Nonce') != NONCE:
                raise ValueError('Sahifani yangilang.')
            req = json.loads(self.rfile.read(size))
            if self.path == '/ping':
                global LAST_PING
                LAST_PING = time.time()
                self.reply(200, {'ok': True})
                return
            if self.path == '/update/check':
                self.reply(200, updater.check()); return
            if self.path == '/update/apply':
                with UPDATE_LOCK:
                    tag = updater.apply()
                threading.Timer(0.8, restart_after_update).start()
                self.reply(200, {'restarting': True, 'version': tag}); return
            if self.path.startswith('/iiko/'):
                with API_LOCK:
                    result = self.iiko_action(req)
                self.reply(200, result)
                return
            if self.path == '/excel':
                self.reply(200, convert_excel(base64.b64decode(req['data'], validate=True), req.get('sheet')))
                return
            parsed = parse(base64.b64decode(req['data'], validate=True), req.get('encoding', 'auto'), req.get('delimiter', 'auto'))
            if self.path == '/parse':
                result = parsed
            elif self.path == '/match':
                inventory = validate(parsed, req['mapping'], int(req['start']), req.get('decimal', '.'), req.get('documentType','inventory'), req.get('invoiceOptions'))
                cat = req['catalog']
                catalog = read_catalog(parse(base64.b64decode(cat['data'], validate=True), cat.get('encoding', 'auto'), cat.get('delimiter', 'auto')), cat['mapping'], int(cat['start']))
                result = match(inventory, catalog)
            elif self.path == '/validate':
                result = validate(parsed, req['mapping'], int(req['start']), req.get('decimal', '.'), req.get('documentType','inventory'), req.get('invoiceOptions'))
            else:
                self.send_error(404); return
            code = 200
        except Exception as e:
            code, result = 400, {'error': str(e)}
        self.reply(code, result)
    def reply(self, code, result):
        lang = self.headers.get('X-App-Lang')
        result = i18n.result(result, lang if lang in i18n.LANGS else 'uz')
        body = json.dumps(result, ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)
    def iiko_action(self, req):
        if self.path.startswith('/iiko/settings') or self.path == '/iiko/products':
            if not CLIENT.token or not CLIENT.catalog:
                raise ValueError('Avval iiko ma’lumotlarini oling.')
            settings = ProductSettings(data_dir() / 'reports' / 'product-settings.json')
            if self.path == '/iiko/products':
                return {'products':CLIENT.catalog}
            if self.path == '/iiko/settings/save':
                settings.save(CLIENT.root,CLIENT.catalog,req.get('productId'),req.get('minimum'),req.get('maximum'))
                CLIENT.drafts = {}
            elif self.path == '/iiko/settings/delete':
                settings.delete(CLIENT.root,req.get('productId'))
                CLIENT.drafts = {}
            elif self.path != '/iiko/settings':
                raise ValueError('Noma’lum amal.')
            return {'products':settings.list(CLIENT.root)}
        if self.path == '/iiko/server':
            if req.get('url'): CLIENT.set_server(req['url'])
            return {'server': CLIENT.root, 'connected': bool(CLIENT.token)}
        if self.path == '/iiko/login':
            CLIENT.login(req.get('login',''), req.get('password',''))
            return {'connected':True}
        if self.path == '/iiko/logout':
            CLIENT.logout()
            return {'connected':False}
        if self.path == '/iiko/counterparties':
            return CLIENT.counterparties(req.get('type'))
        if self.path == '/iiko/sync':
            return CLIENT.sync()
        if self.path == '/iiko/submit':
            return CLIENT.submit(req.get('draftId'), req.get('confirm'))
        if self.path == '/iiko/check':
            if not CLIENT.token or not CLIENT.catalog:
                raise ValueError('Avval iiko ma’lumotlarini oling.')
            parsed = parse(base64.b64decode(req['data'], validate=True), req.get('encoding','auto'), req.get('delimiter','auto'))
            inventory = validate(parsed, req['mapping'], int(req['start']), req.get('decimal','.'), req.get('documentType','inventory'), req.get('invoiceOptions'))
            matching = match(inventory, CLIENT.catalog, req.get('nameFixes'))
            ProductSettings(data_dir()/'reports'/'product-settings.json').annotate(CLIENT.root, matching)
            return {'matching':matching, 'ready':inventory['valid'] and matching['matched']==matching['total']}
        if self.path == '/iiko/preview':
            parsed = parse(base64.b64decode(req['data'], validate=True), req.get('encoding','auto'), req.get('delimiter','auto'))
            inventory = validate(parsed, req['mapping'], int(req['start']), req.get('decimal','.'), req.get('metadata',{}).get('type','inventory'), req.get('invoiceOptions'))
            return CLIENT.preview(inventory, req.get('metadata',{}), req.get('nameFixes'))
        raise ValueError('Noma’lum amal.')
def watchdog(server):
    # Browser tab closed or computer asleep: sign out of iiko (frees the licence slot) and stop.
    while True:
        time.sleep(5)
        if time.time() - LAST_PING > IDLE_LIMIT:
            with API_LOCK:
                try: CLIENT.logout()
                except Exception: pass
            print('Brauzer yopildi: iiko’dan chiqildi, dastur to‘xtatildi.', flush=True)
            server.shutdown()
            return
def sign_out():
    with API_LOCK:
        try: CLIENT.logout()
        except Exception: pass
def restart_after_update():
    """Start the freshly installed .exe, then close this instance (it frees the port for the new one)."""
    cmd, env = updater.restart_command()
    flags = getattr(subprocess, 'DETACHED_PROCESS', 0) | getattr(subprocess, 'CREATE_NEW_PROCESS_GROUP', 0)
    subprocess.Popen(cmd, env=env, close_fds=True, creationflags=flags)
    try:
        import webview
        windows = list(webview.windows)
    except Exception:
        windows = []
    if windows:
        for w in windows: w.destroy()  # main thread then signs out and stops
    else:
        sign_out(); os._exit(0)
def bind_server(wait):
    """After an update the previous instance may still hold the port for a few seconds."""
    deadline = time.time() + wait
    while True:
        try:
            return ThreadingHTTPServer(('127.0.0.1', 8765), Handler)
        except OSError:
            if time.time() >= deadline: raise
            time.sleep(0.5)
def open_window(url):
    """Show the app in its own window (Windows: Edge WebView2). Blocks until the window is closed.
    Returns False when no window could be shown, so the caller can fall back to the browser."""
    try:
        import webview
        webview.settings['ALLOW_DOWNLOADS'] = True  # CSV/JSON export buttons
        webview.create_window('iiko Connect', url, width=1360, height=880, min_size=(960, 640), text_select=True, zoomable=True)
        webview.start(gui='edgechromium' if sys.platform == 'win32' else None, private_mode=False,
                      storage_path=str(data_dir() / 'webview-data'))
        return True
    except Exception as exc:
        print('Alohida oyna ochilmadi (' + exc.__class__.__name__ + '), brauzerda ochiladi.', flush=True)
        return False
if __name__ == '__main__':
    URL = 'http://127.0.0.1:8765'
    frozen = getattr(sys, 'frozen', False)
    # The .exe opens its own window; from source the browser is used unless IIKO_WINDOW=1.
    window_mode = frozen or os.environ.get('IIKO_WINDOW') == '1'
    try:
        server = bind_server(30 if '--after-update' in sys.argv else 0)
    except OSError:
        print('8765-port band: iiko Connect allaqachon ishlayotgan bo‘lishi mumkin. Brauzerda ' + URL + ' ni oching.', flush=True)
        if not (window_mode and open_window(URL)):
            webbrowser.open(URL)
            if frozen and sys.stdin: input('Chiqish uchun Enter bosing...')
        sys.exit(1)
    print('iiko Connect ' + updater.VERSION + ': ' + URL, flush=True)
    threading.Thread(target=updater.cleanup, daemon=True).start()
    if window_mode:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        if open_window(URL):
            # Window closed: sign out of iiko (frees the licence slot) and stop.
            sign_out(); server.shutdown(); sys.exit(0)
        # No window available (e.g. WebView2 missing): browser + idle watchdog, as before.
        webbrowser.open(URL)
        watchdog(server)
        sys.exit(0)
    if os.environ.get('IIKO_AUTOEXIT') == '1':
        threading.Thread(target=watchdog, args=(server,), daemon=True).start()
    else:
        print('Ish tugagach brauzerda «Chiqish» tugmasini bosing, keyin serverni to‘xtating.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        sign_out()
