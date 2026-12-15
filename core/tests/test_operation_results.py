"""Operation results survive reporting; all package/media commands are stubbed."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_oem_themes import library_function
from test_workflow_routes import shell_function, ROOT


class OperationResultTests(unittest.TestCase):
    def run_shell(self, source, *, env=None, cwd=None):
        return subprocess.run(['bash', '--noprofile', '--norc', '-c', source],
                              capture_output=True, text=True, timeout=8, cwd=cwd,
                              env={**os.environ, **(env or {})})

    def test_compression_results_and_exact_item_arguments(self):
        for helper in ('tool::compress_provided_items', 'tool::compress_all_items_here'):
            for encrypted in (False, True):
                for worker_status in (0, 23):
                    for report_status in (0, 7):
                        with self.subTest(helper=helper, encrypted=encrypted,
                                          worker=worker_status, report=report_status), tempfile.TemporaryDirectory() as directory:
                            root = Path(directory)
                            (root / 'file with spaces').touch()
                            (root / 'folder').mkdir()
                            (root / '.hidden').touch()
                            (root / 'existing.7z').touch()
                            source = '''
set -e
write_information() { :; }
write_error() { echo "$*" >&2; }
dependency::command_exists() { :; }
dialog() { printf '%s' 'secret phrase'; }
clear() { :; }
dialog::display_result() { printf '%s' "$result"; return "$REPORT_STATUS"; }
tool::_format_elapsed_time() { echo 0s; }
tool::_compress_7z_items() {
    printf '%s\\0' "$@" > "$ARGUMENTS"
    RTD_COMPRESS_CREATED_ARCHIVES=('file with spaces.7z')
    RTD_COMPRESS_FAILED_ITEMS=()
    (( WORKER_STATUS == 0 )) || RTD_COMPRESS_FAILED_ITEMS=('folder')
    return "$WORKER_STATUS"
}
''' + library_function('tool::_compress_selected_items') + library_function(helper)
                            args = ' --encrypt' if encrypted else ''
                            # Provided-items has no confirmation, so test its result dialog too.
                            args += ' "file with spaces" folder' if helper.endswith('provided_items') else ' --noprompt'
                            source += f'\nif {helper}{args}; then rc=0; else rc=$?; fi\necho RETURN:$rc\n'
                            env = {'ARGUMENTS': str(root / 'args.bin'), 'WORKER_STATUS': str(worker_status),
                                   'REPORT_STATUS': str(report_status)}
                            result = self.run_shell(source, env=env, cwd=directory)
                            self.assertEqual(result.returncode, 0, result.stderr)
                            expected = worker_status or (report_status if helper.endswith('provided_items') else 0)
                            self.assertIn(f'RETURN:{expected}', result.stdout)
                            passed = (root / 'args.bin').read_bytes().split(b'\0')[:-1]
                            self.assertEqual(passed[0], b'secret phrase' if encrypted else b'')
                            self.assertCountEqual(passed[1:], [b'file with spaces', b'folder'])
                            if worker_status:
                                self.assertIn('Failed to create archives for:', result.stdout)

    def test_encryption_cancel_returns_without_exiting_caller(self):
        for helper in ('tool::compress_provided_items', 'tool::compress_all_items_here'):
            for code in (1, 255):
                with self.subTest(helper=helper, code=code), tempfile.TemporaryDirectory() as directory:
                    Path(directory, 'file').touch()
                    result = self.run_shell('''
set -e
dependency::command_exists() { :; }
clear() { :; }
dialog() { return "$CANCEL"; }
tool::_compress_7z_items() { echo UNEXPECTED; }
''' + library_function('tool::_compress_selected_items') + library_function(helper) + f'''
if {helper} --encrypt --noprompt file; then rc=0; else rc=$?; fi
echo CONTINUED:$rc
''', env={'CANCEL': str(code)}, cwd=directory)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(f'CONTINUED:{code}', result.stdout)
                    self.assertNotIn('UNEXPECTED', result.stdout)

    def test_task_wrapper_keeps_arguments_and_failure_status(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_shell(library_function('software::add_software_task') + '''
task() { printf '<%s>\\n' "$@"; return 37; }
if software::add_software_task task 'two words' '*.txt' ''; then rc=0; else rc=$?; fi
echo RETURN:$rc
''', env={'_LOGFILE': str(Path(directory, 'log'))})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('RETURN:37', result.stdout)
            self.assertIn('FAILED', result.stdout)
            self.assertEqual(Path(directory, 'log').read_text(), '<two words>\n<*.txt>\n<>\n')

    def test_legacy_package_adapter_contract_and_verification(self):
        for package, expected in (('present', 1), ('new', 0), ('broken', 1), ('absent', 1)):
            with self.subTest(package=package), tempfile.TemporaryDirectory() as directory:
                result = self.run_shell('''
software::set_install_command() { :; }
software::is_native_package_installed() { [[ "$1" == present ]]; }
software::is_native_package_available() { [[ "$1" != absent ]]; }
software::check_native_package_dependency() { echo "verified:$1"; [[ "$1" == new ]]; }
software::add_native_package() { echo UNEXPECTED; }
''' + library_function('InstallSoftwareFromRepo') + f'''
if InstallSoftwareFromRepo {package}; then rc=0; else rc=$?; fi
echo RETURN:$rc
''', env={'_LOGFILE': str(Path(directory, 'log'))})
                self.assertIn(f'RETURN:{expected}', result.stdout)
                log = Path(directory, 'log').read_text()
                self.assertNotIn('UNEXPECTED', log)
                self.assertEqual('verified:' in log, package in ('new', 'broken'))

    def test_steam_fallback_only_after_failed_native_install_and_never_on_remove(self):
        recipe = shell_function(ROOT / 'core/_rtd_recipies.info', 'recipe:_Top_Curated_Games_for_Linux')
        for mode, native, vendor, installed, expected in (
                ('', 0, 0, 'yes', 0), ('', 1, 0, 'no', 0), ('', 1, 17, 'no', 17),
                ('--remove', 1, 0, 'yes', 0), ('--remove', 1, 0, 'no', 0)):
            with self.subTest(mode=mode, native=native, vendor=vendor, installed=installed):
                result = self.run_shell('''
software::from_flathub.org() { :; }
software::check_native_package_dependency() { echo native; return "$NATIVE"; }
software::vendor_download_and_install() { echo "vendor:$*"; return "$VENDOR"; }
software::is_native_package_installed() { [[ "$INSTALLED" == yes ]]; }
software::remove_native_software_package() { echo "remove:$*"; }
write_error() { echo "$*" >&2; }
command() { [[ "$*" == '-v apt' ]]; }
''' + recipe + f'\nrecipe:_Top_Curated_Games_for_Linux {mode}',
                    env={'NATIVE': str(native), 'VENDOR': str(vendor), 'INSTALLED': installed})
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertEqual('vendor:' in result.stdout, mode != '--remove' and native != 0)
                self.assertEqual('remove:' in result.stdout, mode == '--remove' and installed == 'yes')
                if mode == '--remove':
                    self.assertNotIn('native', result.stdout)

    def test_real_compression_worker_partial_failure_reaches_public_wrappers(self):
        for helper in ('tool::compress_provided_items', 'tool::compress_all_items_here'):
            with self.subTest(helper=helper), tempfile.TemporaryDirectory() as directory:
                for name in ('good file', 'bad file'):
                    Path(directory, name).touch()
                source = '''
set -e
write_information() { :; }
dependency::command_exists() { :; }
nproc() { echo 2; }
7z() { [[ "${!#}" != 'bad file' ]]; }
''' + ''.join(library_function(name) for name in (
                    'tool::_compress_7z_item_should_store', 'tool::_compress_7z_items',
                    'tool::_format_elapsed_time', 'tool::_compress_selected_items', helper))
                args = ' "good file" "bad file"' if helper.endswith('provided_items') else ''
                result = self.run_shell(source + f'\n{helper} --noprompt{args}', cwd=directory)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn('good file.7z', result.stdout)
                self.assertIn('Failed to create archives for:', result.stdout)
                self.assertIn('bad file', result.stdout)

    def test_compression_rejects_empty_passphrase(self):
        for helper in ('tool::compress_provided_items', 'tool::compress_all_items_here'):
            with self.subTest(helper=helper), tempfile.TemporaryDirectory() as directory:
                Path(directory, 'file').touch()
                result = self.run_shell('''
dependency::command_exists() { :; }
clear() { :; }
dialog() { return 0; }
write_error() { echo "$*" >&2; }
tool::_compress_7z_items() { echo UNEXPECTED; }
''' + library_function('tool::_compress_selected_items') + library_function(helper) + f'\n{helper} --encrypt --noprompt file', cwd=directory)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertNotIn('UNEXPECTED', result.stdout)

    def test_compress_all_does_not_hide_directory_listing_failure(self):
        result = self.run_shell('''
set -e
dependency::command_exists() { :; }
find() { return 17; }
write_information() { echo UNEXPECTED; }
''' + library_function('tool::compress_all_items_here') + '\ntool::compress_all_items_here --noprompt')
        self.assertEqual(result.returncode, 17, result.stderr)
        self.assertNotIn('UNEXPECTED', result.stdout)

    def test_all_four_compression_entrypoints_propagate_worker_results(self):
        directory = ROOT / 'modules/oem-system-admin.mod'
        for name in ('rtd-7z-this', 'rtd-7z-encrypt-this', 'rtd-7z-all-files-here', 'rtd-7z-encrypt-all-files-here'):
            for worker_status in (0, 1):
                with self.subTest(script=name, worker=worker_status), tempfile.TemporaryDirectory() as workdir:
                    Path(workdir, 'file').touch()
                    script = (directory / name).read_text()
                    tail = script[script.rindex('\nrtd::bootstrap_library '):]
                    source = '''
set -- --noprompt file
rtd::bootstrap_library() { :; }
dependency::command_exists() { :; }
clear() { :; }
dialog() { echo secret; }
write_information() { :; }
write_error() { echo "$*" >&2; }
tool::_format_elapsed_time() { echo 0s; }
tool::_compress_7z_items() {
    RTD_COMPRESS_CREATED_ARCHIVES=()
    RTD_COMPRESS_FAILED_ITEMS=()
    return "$WORKER_STATUS"
}
''' + library_function('tool::_compress_selected_items') + library_function('tool::compress_all_items_here') + library_function('tool::compress_provided_items') + tail
                    result = self.run_shell(source, env={'WORKER_STATUS': str(worker_status)}, cwd=workdir)
                    self.assertEqual(result.returncode, worker_status, result.stderr)


if __name__ == '__main__':
    unittest.main()
