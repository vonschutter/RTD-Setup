"""Exercise the real terminal update selector without running package commands."""
import fcntl
import os
import pty
import select
import shutil
import struct
import subprocess
import tempfile
import termios
import time
import unittest
from pathlib import Path

from test_oem_themes import library_function


@unittest.skipUnless(shutil.which('dialog'), 'The dialog terminal UI is required')
class NativeUpdateDialogTests(unittest.TestCase):
    def test_selected_channels_and_failure_survive_real_dialog_and_quit(self):
        with tempfile.TemporaryDirectory(prefix='rtd-dialog-check-') as directory:
            root = Path(directory)
            code = '''
security::ensure_admin() { :; }
write_warning() { :; }
write_error() { :; }
software::_update_channel() {
    echo "$1" >> "$EVENTS"
    echo updating
    [[ "$1" != native ]]
}
software::report_updates_installed_today() { echo 'History fixture'; }
software::offer_reboot_if_required() { :; }
''' + library_function('software::_update_progress') + library_function('software::update_all_ui') + '''
if software::update_all_ui; then rc=0; else rc=$?; fi
printf '%s' "$rc" > "$RESULT"
exit "$rc"
'''
            master, slave = pty.openpty()
            try:
                fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 45, 140, 0, 0))
                env = {**os.environ, 'TERM': 'xterm', 'DIALOGRC': '/dev/null', 'DIALOGOPTS': '',
                       'RTD_GUI': shutil.which('dialog') + ' --erase-on-exit --colors',
                       '_LOGFILE': str(root / 'log'), 'EVENTS': str(root / 'events'),
                       'RESULT': str(root / 'result')}
                child = subprocess.Popen(['bash', '--noprofile', '--norc', '-c', code],
                                         stdin=slave, stdout=slave, stderr=slave, env=env)
            finally:
                os.close(slave)
            captured = b''
            stage = 0
            deadline = time.monotonic() + 10
            try:
                while child.poll() is None and time.monotonic() < deadline:
                    if not select.select([master], [], [], .1)[0]:
                        continue
                    try:
                        chunk = os.read(master, 65536)
                    except OSError:
                        break
                    captured += chunk
                    if stage == 0 and b'Select what to update:' in captured:
                        os.write(master, b'\r')
                        stage, captured = 1, b''
                    elif stage == 1 and b'History fixture' in captured:
                        self.assertIn(b'finished with errors', captured)
                        os.write(master, b'\r')
                        stage, captured = 2, b''
                    elif stage == 2 and b'Select what to update:' in captured:
                        os.write(master, b'\x1b\x1b')
                        stage = 3
                child.wait(timeout=2)
                self.assertEqual(stage, 3, captured[-3000:])
                self.assertEqual(child.returncode, 1, captured[-3000:])
                self.assertEqual((root / 'events').read_text().splitlines(), ['native', 'snap', 'flatpak'])
                self.assertEqual((root / 'result').read_text(), '1')
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=2)
                os.close(master)


if __name__ == '__main__':
    unittest.main()
