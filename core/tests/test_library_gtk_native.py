"""Opt-in real GTK4/Zenity integration tests on a private Broadway display.

Run with RTD_NATIVE_GTK_TESTS=1 where local Unix sockets are permitted. These
tests inspect the real widgets and click their buttons; no desktop is needed.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
import unittest
from pathlib import Path

from test_library_loading import CORE, LibraryFixture


@unittest.skipUnless(os.environ.get('RTD_NATIVE_GTK_TESTS') == '1',
                     'Set RTD_NATIVE_GTK_TESTS=1 to run real GTK window tests')
class NativeGtkHelpTests(LibraryFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        tools = {name: shutil.which(name) for name in ('cc', 'gtk4-broadwayd', 'zenity')}
        if not all(tools.values()):
            self.skipTest('A C compiler, GTK4 Broadway, and Zenity are required')
        linked = subprocess.run(['ldd', tools['zenity']], text=True, capture_output=True, timeout=5)
        if 'libgtk-4' not in linked.stdout:
            self.skipTest('This native probe requires GTK4 Zenity')
        probe = self.root / 'gtk-probe.so'
        built = subprocess.run(
            [tools['cc'], '-shared', '-fPIC', '-Wall', '-Wextra', '-Werror', '-o',
             str(probe), str(CORE / 'tests/zenity_gtk_probe.c')],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(built.returncode, 0, built.stderr)
        runtime = self.root / 'runtime'
        runtime.mkdir(mode=0o700)
        self.probe_dir = self.root / 'probe'
        self.probe_dir.mkdir()
        self.env.update({
            'XDG_RUNTIME_DIR': str(runtime), 'GDK_BACKEND': 'broadway',
            'BROADWAY_DISPLAY': ':1', 'GTK_A11Y': 'none', 'GSETTINGS_BACKEND': 'memory',
            'GSK_RENDERER': 'cairo', 'RTD_GTK_PROBE_DIR': str(self.probe_dir),
            'RTD_GTK_PROBE': str(probe), 'RTD_NATIVE_ZENITY': tools['zenity'],
            'LC_ALL': 'C.UTF-8',
        })
        log = (self.root / 'broadway.log').open('w+')
        self.addCleanup(log.close)
        server = subprocess.Popen(
            [tools['gtk4-broadwayd'], '--unixsocket=' + str(runtime / 'http.socket'), ':1'],
            env=self.env, stdout=log, stderr=log,
        )
        self.addCleanup(self.stop_server, server)
        for _ in range(100):
            if server.poll() is not None:
                log.seek(0)
                self.fail('Private GTK display failed: ' + log.read())
            if (runtime / 'http.socket').exists():
                break
            time.sleep(.02)
        else:
            self.fail('Private GTK display did not become ready')
        wrapper_dir = self.root / 'native-bin'
        wrapper_dir.mkdir()
        wrapper = wrapper_dir / 'zenity'
        wrapper.write_text('#!/bin/sh\n'
                           'printf "%s\\0" "$@" > "$RTD_GTK_PROBE_DIR/args.$$.bin"\n'
                           'exec env LD_PRELOAD="$RTD_GTK_PROBE" "$RTD_NATIVE_ZENITY" "$@"\n')
        wrapper.chmod(0o755)
        self.env['PATH'] = str(wrapper_dir) + os.pathsep + os.environ['PATH']

    @staticmethod
    def stop_server(server):
        if server.poll() is None:
            server.terminate()
            try:
                server.wait(timeout=3)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait(timeout=3)

    def read_window(self, path):
        fields = path.read_bytes().decode().split('\0')
        self.assertEqual(fields.pop(), '')
        window = {'columns': {}, 'rows': {}, 'text': []}
        index = 0
        while index < len(fields):
            tag = fields[index]
            index += 1
            if tag == 'COLUMN':
                column, title = fields[index:index + 2]
                window['columns'][int(column)] = title
                index += 2
            elif tag == 'ROWS':
                window['count'] = int(fields[index])
                index += 1
            elif tag == 'MODEL':
                window['model_type'] = fields[index]
                index += 1
            elif tag == 'CELL':
                row, column, value = fields[index:index + 3]
                window['rows'].setdefault(int(row), {})[int(column)] = value
                index += 3
            elif tag == 'TEXT':
                window['text'].append(fields[index])
                index += 1
            else:
                self.fail(f'Unknown native widget record: {tag}')
        return window

    def exercise_public_gtk_help(self, custom_records=''):
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
''' + custom_records + '''
library::list_loaded_internal_functions --yformat || exit $?
printf '%s\\0' "${functions_list[@]}" > "$TMPDIR/expected-cells"
export RTD_GTK_PROBE_EXPECTED_ROWS=$(( ${#functions_list[@]} / 3 ))
library::function_documentation "${functions_list[1]}" > "$TMPDIR/expected-documentation" || exit $?
library::main --devhelp-gtk
''', timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        cells = (self.root / 'expected-cells').read_bytes().decode().split('\0')[:-1]
        expected = [cells[index:index + 3] for index in range(0, len(cells), 3)]
        for args_file in self.probe_dir.glob('args.*.bin'):
            args = args_file.read_bytes().decode().split('\0')[:-1]
            if '--list' not in args:
                continue
            self.assertNotIn('--', args)
            actual_cells = args[10:]
            self.assertEqual(len(actual_cells), len(cells))
            for index in range(0, len(cells), 3):
                self.assertEqual(actual_cells[index:index + 2], cells[index:index + 2])
                self.assertEqual(actual_cells[index + 2].strip(), cells[index + 2].strip())
        windows = [self.read_window(path) for path in self.probe_dir.glob('window-*.bin')]
        pickers = [window for window in windows if window['columns']]
        documents = [window for window in windows if window['text']]
        self.assertEqual(len(pickers), 2, windows)
        self.assertEqual(len(documents), 1, windows)
        self.assertEqual((self.probe_dir / 'picker-count').read_text().strip(), '2')
        for picker in pickers:
            self.assertEqual(picker['columns'], {0: 'Number', 1: 'Function', 2: 'Description'})
            self.assertEqual(picker['count'], len(expected), picker.get('model_type'))
            self.assertGreaterEqual(len(picker['rows']), min(2, len(expected)))
            for row, columns in picker['rows'].items():
                self.assertEqual([columns[0], columns[1]], expected[row][:2])
                self.assertEqual(columns[2].strip(), expected[row][2].strip())
        expected_doc = (self.root / 'expected-documentation').read_text().rstrip('\n')
        self.assertTrue(expected_doc)
        self.assertEqual('\n'.join(documents[0]['text']).rstrip('\n'), expected_doc)

    def test_full_catalog_columns_selection_documentation_and_return_to_picker(self):
        self.exercise_public_gtk_help()

    def test_dash_prefixed_and_unicode_cells_keep_their_columns(self):
        self.exercise_public_gtk_help('''
library::list_loaded_internal_functions() {
    functions_list=(
        1 system::log_item '- A leading dash is data.'
        2 software::from_flathub.org "--help is data; quotes and | pipes"
        3 dialog::prompt_yes_no 'Unicode café / 日本語 : <text> & symbols'
        4 gnome::set_basic_extensions_enabled '--'
    )
}
''')


if __name__ == '__main__':
    unittest.main()
