"""Check atomic exchange on the host filesystem, including a missing input."""
from pathlib import Path
import runpy
import tempfile
import unittest

exchange = runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/renew_sidecar.py'))['exchange']


class Renewal(unittest.TestCase):
    def test_whole_directory(self):
        with tempfile.TemporaryDirectory() as d:
            current, new = Path(d)/'current', Path(d)/'staged'
            for directory, marker in ((current, 'old'), (new, 'new')):
                directory.mkdir()
                for name in ('fullchain.pem', 'privkey.pem'):
                    (directory/name).write_text(marker)
            with self.assertRaises(OSError):
                exchange(Path(d)/'missing', current)
            self.assertEqual((current/'privkey.pem').read_text(), 'old')
            exchange(new, current)
            for name in ('fullchain.pem', 'privkey.pem'):
                self.assertEqual((current/name).read_text(), 'new')
                self.assertEqual((new/name).read_text(), 'old')
