import hashlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import updater


class Response(io.BytesIO):
    def __init__(self, data, url='https://api.github.com/x'):
        super().__init__(data)
        self.url = url
    def geturl(self):
        return self.url
    def __enter__(self):
        return self
    def __exit__(self, *a):
        self.close()


def release(tag, assets=('iiko_connect.exe', 'iiko_connect.exe.sha256'), **extra):
    return json.dumps({'tag_name': tag, 'body': 'Notes', **extra, 'assets': [
        {'name': n, 'browser_download_url': 'https://github.com/karimov0814/iiko-connect/releases/download/' + tag + '/' + n}
        for n in assets]}).encode()


class UpdaterTests(unittest.TestCase):
    def setUp(self):
        updater._latest = None

    def test_parse_version(self):
        self.assertEqual(updater.parse_version('v1.2.10'), (1, 2, 10))
        self.assertEqual(updater.parse_version('1.0.0'), (1, 0, 0))
        for bad in ['', 'v1.2', 'latest', '1.2.3-beta', None]:
            self.assertIsNone(updater.parse_version(bad))
        self.assertGreater(updater.parse_version('v1.10.0'), updater.parse_version('v1.9.9'))

    def test_only_github_https_is_trusted(self):
        for ok in ['https://api.github.com/repos/a/b', 'https://github.com/a/b/releases/download/v1/x.exe',
                   'https://objects.githubusercontent.com/x', 'https://release-assets.githubusercontent.com/x']:
            self.assertTrue(updater._trusted(ok), ok)
        for bad in ['http://github.com/x', 'https://github.com.evil.io/x', 'https://evilgithubusercontent.com/x',
                    'https://example.com/iiko_connect.exe', 'file:///c:/x.exe']:
            self.assertFalse(updater._trusted(bad), bad)

    def test_newer_release_is_offered(self):
        with patch.object(updater, 'VERSION', '1.0.0'), patch.object(updater, '_open', return_value=Response(release('v1.1.0'))):
            r = updater.check()
        self.assertTrue(r['available']); self.assertEqual(r['latest'], '1.1.0'); self.assertEqual(r['current'], '1.0.0')

    def test_same_or_older_release_is_not_offered(self):
        for tag in ['v1.0.0', 'v0.9.9']:
            with patch.object(updater, 'VERSION', '1.0.0'), patch.object(updater, '_open', return_value=Response(release(tag))):
                self.assertFalse(updater.check()['available'], tag)

    def test_incomplete_or_prerelease_is_ignored(self):
        for body in [release('v2.0.0', assets=('iiko_connect.exe',)), release('v2.0.0', prerelease=True),
                     release('v2.0.0', draft=True), release('nightly')]:
            with patch.object(updater, 'VERSION', '1.0.0'), patch.object(updater, '_open', return_value=Response(body)):
                self.assertFalse(updater.check()['available'])

    def test_offline_is_quiet(self):
        with patch.object(updater, '_open', side_effect=OSError('no network')):
            r = updater.check()
        self.assertFalse(r['available']); self.assertTrue(r['offline'])

    def test_download_verifies_sha256(self):
        payload = b'new exe' * 1000
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / 'new.exe'
            with patch.object(updater, '_open', return_value=Response(payload)):
                updater.download('https://github.com/x', target, hashlib.sha256(payload).hexdigest())
            self.assertEqual(target.read_bytes(), payload)
            with patch.object(updater, '_open', return_value=Response(payload + b'tampered')):
                with self.assertRaises(ValueError):
                    updater.download('https://github.com/x', target, hashlib.sha256(payload).hexdigest())
            self.assertFalse(target.exists())  # a bad download is not left behind

    def test_checksum_file_formats(self):
        digest = 'a' * 64
        for text in [digest, digest + '  iiko_connect.exe\n', digest.upper() + ' *iiko_connect.exe']:
            with patch.object(updater, '_open', return_value=Response(text.encode())):
                self.assertEqual(updater._expected_sha256('https://github.com/x'), digest)

    def test_swap_replaces_and_keeps_old_copy(self):
        with tempfile.TemporaryDirectory() as d:
            exe, new = Path(d) / 'iiko_connect.exe', Path(d) / 'iiko_connect.new.exe'
            exe.write_bytes(b'old'); new.write_bytes(b'new')
            updater.swap(exe, new)
            self.assertEqual(exe.read_bytes(), b'new')
            self.assertEqual((Path(d) / 'iiko_connect.old.exe').read_bytes(), b'old')
            self.assertFalse(new.exists())

    def test_swap_rolls_back(self):
        with tempfile.TemporaryDirectory() as d:
            exe = Path(d) / 'iiko_connect.exe'; exe.write_bytes(b'old')
            with self.assertRaises(OSError):
                updater.swap(exe, Path(d) / 'missing.exe')
            self.assertEqual(exe.read_bytes(), b'old')

    def test_apply_only_in_windows_exe(self):
        with patch.object(updater, 'can_apply', return_value=False):
            with self.assertRaises(ValueError):
                updater.apply()

    def test_restart_command_resets_pyinstaller_env(self):
        cmd, env = updater.restart_command()
        self.assertIn('--after-update', cmd)
        self.assertEqual(env['PYINSTALLER_RESET_ENVIRONMENT'], '1')


if __name__ == '__main__':
    unittest.main()
