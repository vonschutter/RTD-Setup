"""Logging cold/warm paths, caller labels and recovery without changing host logs."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from test_oem_themes import library_function

HELPERS = library_function('system::determine_logfile') + library_function('system::log_item')


class LibraryLoggingTests(unittest.TestCase):
    def run_shell(self, script, root, **env):
        return subprocess.run(['bash', '-c', HELPERS + '\n' + script], text=True, capture_output=True,
                              timeout=5, env={**os.environ, 'TMPDIR': str(root), **env})

    def test_existing_log_hot_path_uses_no_resolver_date_or_basename(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            log = root / 'log with spaces'
            log.touch()
            result = self.run_shell('''
set -e
system::determine_logfile() { echo UNEXPECTED >&2; return 99; }
date() { echo UNEXPECTED >&2; return 99; }
basename() { echo UNEXPECTED >&2; return 99; }
log_icon=caller-icon
log_ico=caller-ico
write_error() { system::log_item "$@"; }
write_status() { system::log_item "$@"; }
write_warning() { system::log_item "$@"; }
write_information() { system::log_item "$@"; }
write_host() { system::log_item "$@"; }
for writer in write_error write_warning write_information write_status write_host; do
    "$writer" 'literal % text with spaces'
done
[[ "$log_icon" == caller-icon && "$log_ico" == caller-ico ]]
''', root, _LOGFILE=str(log))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('UNEXPECTED', result.stderr)
            lines = log.read_text().splitlines()
            self.assertEqual(len(lines), 5)
            for line, kind in zip(lines, ('ERR!', 'WARN', 'INFO', 'STAT', 'HOST')):
                self.assertRegex(line, r'^\d{4}/\d\d/\d\d \d\d:\d\d  --- ')
                self.assertIn(f': {kind} : literal % text with spaces', line)
            self.assertIn('💥', lines[0])

    def test_cold_resolution_is_retained_and_subsequent_calls_do_not_reprobe(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.run_shell('''
set -e
unset _LOGFILE
system::determine_logfile() {
    echo resolved >> "$TMPDIR/events"
    touch "$TMPDIR/output"
    printf '%s' "$TMPDIR/output"
}
system::log_item first
system::log_item second
[[ "$_LOGFILE" == "$TMPDIR/output" ]]
''', root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((root / 'events').read_text().splitlines(), ['resolved'])
            self.assertEqual(len((root / 'output').read_text().splitlines()), 2)

    def test_real_resolver_handles_missing_or_unusable_cached_file_and_recovers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for target in (str(root / 'new.log'), '/dev/null/unwritable.log'):
                result = self.run_shell('''
set -e
system::log_item message
[[ -f "$_LOGFILE" ]]
printf '%s' "$_LOGFILE"
''', root, _LOGFILE=target)
                self.assertEqual(result.returncode, 0, result.stderr)
                output = Path(result.stdout)
                self.assertTrue(output.is_relative_to(root))
                self.assertIn('message', output.read_text())

    def test_append_failure_falls_back_and_complete_failure_is_nonzero(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.run_shell('''
set -e
system::determine_logfile() { echo /dev/full; }
system::log_item recover
[[ "$_LOGFILE" == "$TMPDIR/full" ]]
''', root, _LOGFILE='/dev/null/missing')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('recover', (root / 'full').read_text())
            result = self.run_shell('''
system::determine_logfile() { echo /dev/full; }
system::log_item cannot-write
''', root, _LOGFILE='/dev/null/missing', TMPDIR='/dev/null/no-directory')
            self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
