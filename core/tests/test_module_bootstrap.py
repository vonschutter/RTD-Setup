"""One maintained bootstrap, exercised through real sources in isolated layouts."""
import os
from pathlib import Path
import runpy
import shutil
import unittest
from test_library_loading import CORE, LibraryFixture


class ModuleBootstrapTests(LibraryFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.module = self.root / 'standalone with spaces'
        self.module.mkdir()
        self.loader = self.module / 'loader'
        # Isolate installed-library lookup; never source the user's /opt installation.
        self.loader.write_text((CORE / 'rtd-bootstrap-library.sh').read_text().replace(
            '"/opt/', '"${FIXTURE_INSTALL_ROOT}/'))
        self.env.update({'BOOTSTRAP': str(self.loader), 'FIXTURE_INSTALL_ROOT': str(self.root / 'opt'),
                         'SCRIPT_DIR': '', '_script_dir': ''})

    def load(self, script='', **env):
        return self.run_shell('source "$BOOTSTRAP"\n' + script, env=env)

    def test_initialized_fast_path_does_not_reload_or_resolve_paths(self):
        result = self.load('''
source "$LIBRARY" "" || exit $?
readlink() { echo UNEXPECTED >&2; return 99; }
rtd::bootstrap_library _rtd_library --check software::list_bundles
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('UNEXPECTED', result.stderr)
        self.assertFalse((self.root / 'events').exists())

    def test_local_and_installed_layouts_and_stale_exports_require_real_readiness(self):
        for layout in ('nearby', 'installed'):
            with self.subTest(layout=layout):
                target = self.module if layout == 'nearby' else self.root / 'opt/rtd/core'
                target.mkdir(parents=True, exist_ok=True)
                for name in ('_rtd_library', '_branding.info', '_locations.info', '_rtd_recipies.info'):
                    shutil.copyfile(self.core / name, target / name)
                result = self.load('''
rtd::bootstrap_library _rtd_library --version 2.63 --check recipe:_Fixture || exit $?
library::is_ready || exit 98
''', RTDFUNCTIONS=self.version, RTD_VERSION=self.version, _RTD_LIBRARY_READY='1')
                self.assertEqual(result.returncode, 0, result.stderr)
                for name in ('_rtd_library', '_branding.info', '_locations.info', '_rtd_recipies.info'):
                    (target / name).unlink()
        self.assertFalse((self.root / 'events').exists())

    def test_first_local_failure_is_not_masked_by_download_or_stale_functions(self):
        local = self.module / '_rtd_library'
        for text, expected in (
                ('system::log_item() { :; }\nreturn 37\n', 37),
                ('echo BAD > "$EVENTS"\nif\n', 2),
                ('RTD_VERSION=99; RTDFUNCTIONS=99\nsystem::log_item() { :; }\n', 1)):
            with self.subTest(text=text):
                local.write_text(text)
                result = self.load('rtd::bootstrap_library _rtd_library')
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertFalse((self.root / 'events').exists())

    def test_downloaded_full_library_readiness_and_help_survive_temp_cleanup(self):
        for name in ('_branding.info', '_locations.info', '_rtd_recipies.info'):
            shutil.copyfile(self.core / name, self.root / name)
        for backend in ('curl', 'wget'):
            with self.subTest(backend=backend):
                result = self.load('''
command() {
    if [[ "$1" == -v && ( "$2" == curl || "$2" == wget ) ]]; then [[ "$2" == "$BACKEND" ]];
    else builtin command "$@"; fi
}
curl() { cp -- "$LIBRARY" "${!#}"; }
wget() { cp -- "$LIBRARY" "$2"; }
rtd::bootstrap_library _rtd_library 2.63 --check recipe:_Fixture || exit $?
library::is_ready 2.63 || exit 98
[[ ! -e "$_RTD_LIBRARY_SOURCE" ]] || exit 99
library::function_documentation system::find_vm_bridge
''', BACKEND=backend)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('Locate a usable network', result.stdout)
                self.assertEqual(list(self.root.glob('_rtd_library.*')), [])

    def test_download_transfer_source_and_capability_errors_clean_temporary_files(self):
        for mode, expected in (('transfer', 23), ('source', 37), ('syntax', 2), ('capability', 1)):
            with self.subTest(mode=mode):
                result = self.load('''
curl() {
    case "$MODE" in
        transfer) echo 'echo BAD > "$EVENTS"' > "${!#}"; return 23 ;;
        source) echo 'return 37' > "${!#}" ;;
        syntax) printf 'echo BAD > "$EVENTS"\nif\n' > "${!#}" ;;
        capability) echo ':' > "${!#}" ;;
    esac
}
rtd::bootstrap_library _rtd_library
''', MODE=mode)
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertEqual(list(self.root.glob('_rtd_library.*')), [])
                self.assertFalse((self.root / 'events').exists())

    def test_temp_creation_failure_does_not_use_predictable_fallback_or_download(self):
        result = self.load('''
mktemp() { return 9; }
rtd::bootstrap_library _rtd_library
''')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'events').exists())
        self.assertEqual(list(self.root.glob('_rtd_library.*')), [])

    def test_bad_arguments_are_rejected_before_io(self):
        for args in ('--unknown', '--check', '--check --version', '--version', '../bad', '_rtd_library --version wrong'):
            with self.subTest(args=args):
                result = self.load('mktemp() { echo BAD >> "$EVENTS"; return 9; }\nrtd::bootstrap_library ' + args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertFalse((self.root / 'events').exists())

    def test_loaded_version_and_requested_capabilities_are_enforced(self):
        result = self.load('''
source "$LIBRARY" "" || exit $?
rtd::bootstrap_library _rtd_library 999.0
''', SCRIPT_DIR=str(self.core))
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'events').exists())
        result = self.load('''
source "$LIBRARY" "" || exit $?
rtd::bootstrap_library _rtd_library --check missing::function
''', SCRIPT_DIR=str(self.core))
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / 'events').exists())

    def test_generated_copies_match_and_regeneration_only_changes_loader(self):
        generator = runpy.run_path(str(CORE / 'sync-module-bootstraps.py'))
        synchronize = generator['synchronize']
        self.assertEqual(synchronize(CORE.parent, check=True), [])
        fixture = self.root / 'generator'
        (fixture / 'core').mkdir(parents=True)
        (fixture / 'modules/sample').mkdir(parents=True)
        shutil.copyfile(CORE / 'rtd-bootstrap-library.sh', fixture / 'core/rtd-bootstrap-library.sh')
        script = fixture / 'modules/sample/rtd-sample'
        script.write_text('#!/bin/bash\n# before\nrtd::bootstrap_library() {\n :\n}\n# after\nmain "$@"\n')
        script.chmod(0o755)
        self.assertEqual(synchronize(fixture, check=True), [script])
        self.assertEqual(synchronize(fixture), [script])
        self.assertEqual(synchronize(fixture, check=True), [])
        self.assertTrue(script.read_text().endswith('# after\nmain "$@"\n'))
        self.assertEqual(script.stat().st_mode & 0o777, 0o755)

    def test_four_compression_commands_run_with_real_embedded_loader_and_library(self):
        binaries = self.root / 'bin'
        binaries.mkdir()
        for name, body in {
            'curl': 'echo unexpected-network >> "$EVENTS"; exit 97',
            'wget': 'echo unexpected-network >> "$EVENTS"; exit 97',
            'hostnamectl': 'exit 0', 'clear': 'exit 0',
            'dialog': 'printf "%s" "fixture phrase"',
            '7z': 'printf "%s\\0" "$@" > "$COMMAND_ARGS"; exit "$WORKER_EXIT"',
        }.items():
            file = binaries / name
            file.write_text('#!/bin/bash\n' + body + '\n')
            file.chmod(0o755)
        work = self.root / 'work'
        work.mkdir()
        (work / 'one item.txt').write_text('fixture')
        target = self.core.parent / 'modules/oem-system-admin.mod'
        target.mkdir(parents=True)
        for name in ('rtd-7z-this', 'rtd-7z-all-files-here', 'rtd-7z-encrypt-this', 'rtd-7z-encrypt-all-files-here'):
            entrypoint = target / name
            shutil.copyfile(CORE.parent / 'modules/oem-system-admin.mod' / name, entrypoint)
            for status in (0, 23):
                with self.subTest(entrypoint=name, worker=status):
                    result = self.run_shell('bash "$ENTRYPOINT" --noprompt "one item.txt"', cwd=work, env={
                        'ENTRYPOINT': str(entrypoint), 'PATH': str(binaries) + os.pathsep + os.environ['PATH'],
                        'COMMAND_ARGS': str(self.root / 'command-args'), 'WORKER_EXIT': str(status),
                    })
                    self.assertEqual(result.returncode, 1 if status else 0, result.stderr)
                    argv = (self.root / 'command-args').read_bytes().split(b'\0')[:-1]
                    self.assertEqual(argv[-1], b'one item.txt')
                    self.assertEqual(b'-pfixture phrase' in argv, 'encrypt' in name)
                    self.assertFalse((self.root / 'events').exists())


if __name__ == '__main__':
    unittest.main()
