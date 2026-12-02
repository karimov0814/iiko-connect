"""Self-update of the Windows .exe from the public GitHub Releases of this project.

Flow: check() asks GitHub for the latest release. apply() downloads the new .exe next to
the running one, verifies its SHA-256 against the published .sha256 file, renames the
running .exe to *.old.exe (Windows allows renaming a running file, not deleting it) and
moves the new one into its place. restart_command() starts the new .exe; the old one exits.
Download URLs always come from the GitHub answer on the server side, never from the page.
"""
import hashlib
import json
import os
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import truststore

from src.version import VERSION

REPO = 'karimov0814/iiko-connect'
LATEST_API = f'https://api.github.com/repos/{REPO}/releases/latest'
ASSET = 'iiko_connect.exe'
CHECKSUM = ASSET + '.sha256'
MAX_EXE = 250 * 1024 * 1024
TRUSTED_HOSTS = ('github.com', 'api.github.com')
TRUSTED_SUFFIX = '.githubusercontent.com'  # release asset downloads redirect here

_latest = None  # last check() answer from GitHub: {'version': (..), 'tag': .., 'assets': {name: url}}


def parse_version(text):
    m = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)', (text or '').strip())
    return tuple(int(x) for x in m.groups()) if m else None


def can_apply():
    """Only the frozen Windows .exe replaces itself; from source, use git pull."""
    return bool(getattr(sys, 'frozen', False)) and sys.platform == 'win32'


def _trusted(url):
    u = urllib.parse.urlsplit(url)
    host = (u.hostname or '').lower()
    return u.scheme == 'https' and (host in TRUSTED_HOSTS or host.endswith(TRUSTED_SUFFIX))


def _open(url, accept, timeout):
    if not _trusted(url):
        raise ValueError('Yangilanish manzili ishonchli emas.')
    req = urllib.request.Request(url, headers={'Accept': accept, 'User-Agent': 'iiko-connect/' + VERSION})
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)))
    response = opener.open(req, timeout=timeout)
    if not _trusted(response.geturl()):  # redirects must stay on GitHub
        response.close()
        raise ValueError('Yangilanish manzili ishonchli emas.')
    return response


def check():
    """Ask GitHub for the latest release. Network problems are reported, never raised to the user as errors."""
    global _latest
    result = {'current': VERSION, 'available': False, 'canApply': can_apply()}
    try:
        with _open(LATEST_API, 'application/vnd.github+json', 15) as r:
            data = json.loads(r.read(2 * 1024 * 1024))
    except Exception:
        result['offline'] = True
        return result
    latest = parse_version(data.get('tag_name'))
    assets = {a.get('name'): a.get('browser_download_url') for a in data.get('assets') or [] if isinstance(a, dict)}
    if not latest or data.get('draft') or data.get('prerelease') or ASSET not in assets or CHECKSUM not in assets:
        return result
    _latest = {'version': latest, 'tag': data['tag_name'], 'assets': assets}
    result.update(latest='.'.join(map(str, latest)), available=latest > parse_version(VERSION),
                  notes=(data.get('body') or '')[:3000])
    return result


def _expected_sha256(url):
    with _open(url, 'application/octet-stream', 30) as r:
        text = r.read(4096).decode('ascii', errors='replace')
    m = re.search(r'\b([0-9a-fA-F]{64})\b', text)
    if not m:
        raise ValueError('Yangilanish nazorat yig‘indisi (SHA-256) topilmadi.')
    return m.group(1).lower()


def download(url, target, expected):
    digest, size = hashlib.sha256(), 0
    try:
        with _open(url, 'application/octet-stream', 60) as r, open(target, 'wb') as f:
            while True:
                chunk = r.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_EXE:
                    raise ValueError('Yangilanish fayli juda katta.')
                digest.update(chunk)
                f.write(chunk)
        if digest.hexdigest() != expected:
            raise ValueError('Yuklangan fayl buzilgan (SHA-256 mos emas). Keyinroq qayta urinib ko‘ring.')
    except Exception:
        try: os.unlink(target)
        except OSError: pass
        raise


def swap(exe, new):
    """Put the verified new .exe in place of the running one; roll back on failure."""
    old = exe.with_name(exe.stem + '.old.exe')
    try: old.unlink()
    except OSError: pass
    os.replace(exe, old)
    try:
        os.replace(new, exe)
    except OSError:
        os.replace(old, exe)
        raise


def apply():
    if not can_apply():
        raise ValueError('Avtomatik yangilanish faqat Windows .exe dasturida ishlaydi.')
    if not _latest or _latest['version'] <= parse_version(VERSION):
        raise ValueError('Yangi versiya topilmadi. Dasturni qayta oching.')
    exe = Path(sys.executable)
    new = exe.with_name(exe.stem + '.new.exe')
    try:
        expected = _expected_sha256(_latest['assets'][CHECKSUM])
        download(_latest['assets'][ASSET], new, expected)
        swap(exe, new)
    except ValueError:
        raise
    except Exception:
        raise ValueError('Yangilanishni yuklab bo‘lmadi. Internetni tekshirib, qayta urinib ko‘ring.') from None
    return _latest['tag']


def restart_command():
    """Command and environment that start the (new) .exe as an independent process."""
    env = dict(os.environ)
    env['PYINSTALLER_RESET_ENVIRONMENT'] = '1'  # new onefile instance unpacks itself afresh
    return [sys.executable, '--after-update'], env


def cleanup():
    """Remove leftovers of a previous update (the old .exe may still be closing for a moment)."""
    if not getattr(sys, 'frozen', False):
        return
    exe = Path(sys.executable)
    for _ in range(20):
        left = [p for p in (exe.with_name(exe.stem + '.old.exe'), exe.with_name(exe.stem + '.new.exe')) if p.exists()]
        for p in left:
            try: p.unlink()
            except OSError: pass
        if not any(p.exists() for p in left):
            return
        time.sleep(1)
