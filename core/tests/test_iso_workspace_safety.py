"""ISO workspaces/extraction only remove resources owned by their operation."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from test_oem_themes import library_function

HELPERS = '\n'.join(library_function(n) for n in (
    'oem::task::iso::create_workspace', 'oem::task::iso::cleanup_workspace',
    'system::prepare_environment_for_iso_creation'))


class IsoWorkspaceSafetyTests(unittest.TestCase):
    def run_shell(self, source, root, **env):
        return subprocess.run(['bash', '--noprofile', '--norc', '-c',
                               'write_error() { echo "$*" >&2; }\nsystem::log_item() { :; }\n' + source],
                              capture_output=True, text=True, timeout=5,
                              env={**os.environ, 'TMPDIR': str(root), **env})

    def test_cleanup_uses_registered_root_and_preserves_unrelated_global_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            keep = root / 'keep'
            keep.mkdir()
            (keep / 'important').write_text('keep')
            stale = root / 'rtd-iso.previous'
            stale.mkdir()
            result = self.run_shell(HELPERS + r'''
set -e
oem::task::iso::create_workspace "$TMPDIR"
owned="$_RTD_ISO_WORK_ROOT"
_OLD_TMPDIR="$TMPDIR"
TMPDIR="$owned"
tmp_work_root="$KEEP"
tmp_download_dir="$KEEP"
tmp_disc_dir="$KEEP"
tmp_initrd_dir="$KEEP"
script_dir="$KEEP"
system::prepare_environment_for_iso_creation --cleanup
[[ ! -e "$owned" && "$TMPDIR" == "$_OLD_TEST_TMPDIR" ]]
system::prepare_environment_for_iso_creation --cleanup
''', root, KEEP=str(keep), _OLD_TEST_TMPDIR=directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((keep / 'important').read_text(), 'keep')
            self.assertTrue(stale.is_dir())

    def test_cleanup_refuses_tampered_marker_and_unregistered_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.run_shell(HELPERS + r'''
set -e
oem::task::iso::create_workspace "$TMPDIR"
echo tampered > "$_RTD_ISO_WORK_ROOT/.rtd-owner"
if oem::task::iso::cleanup_workspace; then exit 99; fi
[[ -d "$_RTD_ISO_WORK_ROOT" ]]
_RTD_ISO_WORK_ROOT="$TMPDIR"
if oem::task::iso::cleanup_workspace; then exit 98; fi
''', root)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_extraction_stages_and_cleans_up_without_clearing_existing_files(self):
        wrapper = library_function('oem::task::iso::extract_iso')
        for mode in ('new', 'empty', 'nonempty', 'failure', 'symlink'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                iso = root / 'source image.iso'
                iso.write_text('fixture')
                dest = root / 'extracted'
                if mode in ('empty', 'nonempty', 'symlink'):
                    dest.mkdir()
                if mode == 'nonempty':
                    (dest / '.keep').write_text('important')
                if mode == 'symlink':
                    dest.rmdir()
                    dest.symlink_to(root, target_is_directory=True)
                source = r'''
set -e
oem::task::iso::_extract_iso_into_owned_directory() {
    echo "$2" > "$TMPDIR/stage"
    echo extracted > "$2/result"
    [[ "$MODE" != failure ]] || return 23
}
''' + wrapper + '\noem::task::iso::extract_iso "$ISO" "$DEST"\n'
                result = self.run_shell(source, root, ISO=str(iso), DEST=str(dest), MODE=mode)
                self.assertEqual(result.returncode == 0, mode in ('new', 'empty'), result.stderr)
                self.assertEqual(list(root.glob('extracted.extract.*')), [])
                if mode in ('new', 'empty'):
                    self.assertEqual((dest / 'result').read_text(), 'extracted\n')
                elif mode == 'nonempty':
                    self.assertEqual((dest / '.keep').read_text(), 'important')
                    self.assertFalse((root / 'stage').exists())
                elif mode == 'symlink':
                    self.assertTrue(dest.is_symlink())
                    self.assertFalse((root / 'stage').exists())
                else:
                    self.assertEqual(result.returncode, 23)
                    self.assertFalse(dest.exists())

    def test_prepare_and_cleanup_own_workspace_and_unwind_setup_failures(self):
        for failed in ('', 'child-directory', 'output-directory'):
            with self.subTest(failed=failed), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                stale = root / 'rtd-iso.previous'
                stale.mkdir()
                source = r'''
set -e
cat() { if [[ "${1:-}" == /etc/os-release ]]; then echo ID=debian; else builtin command cat "$@"; fi; }
write_warning() { :; }
write_information() { :; }
software::check_native_package_dependency() { :; }
hash() { :; }
locate() { echo "$RTD_TMPDIR/isohdpfx.bin"; }
chown() { :; }
mktemp() {
    local n=0
    [[ ! -f "$RTD_TMPDIR/count" ]] || read -r n < "$RTD_TMPDIR/count"
    echo "$((n + 1))" > "$RTD_TMPDIR/count"
    [[ "$FAIL_STAGE" != child-directory || "$n" != 1 ]] || return 23
    builtin command mktemp "$@"
}
mkdir() {
    [[ "$FAIL_STAGE" != output-directory || "$*" != *bad-output* ]] || return 17
    builtin command mkdir "$@"
}
''' + HELPERS + r'''
if system::prepare_environment_for_iso_creation; then rc=0; else rc=$?; fi
if (( rc == 0 )); then
    [[ -d "$tmp_disc_dir" && -d "$tmp_initrd_dir" && -d "$tmp_download_dir" ]]
    [[ "$TMPDIR" == "$_RTD_ISO_WORK_ROOT" ]]
    system::prepare_environment_for_iso_creation --cleanup
fi
[[ "$TMPDIR" == "$RTD_TMPDIR" ]] || exit 98
exit "$rc"
'''
                result = self.run_shell(source, root, RTD_TMPDIR=directory, FAIL_STAGE=failed,
                                        put_iso_file_here_when_done=str(root / 'bad-output'),
                                        put_qcow_file_here_when_done=str(root / 'vm output'),
                                        permanent_download_dir=str(root / 'cache output'),
                                        ssh_public_key_file=str(root / 'key'), SUDO_USER='',
                                        bin_7z='/bin/true', bin_xorriso='/bin/true', bin_cpio='/bin/true',
                                        bin_qemu_img='/bin/true', bin_kvm='/bin/true', bin_qemu_system_x86_64='/bin/true')
                self.assertEqual(result.returncode == 0, not bool(failed), result.stderr)
                self.assertEqual(list(root.glob('rtd-iso.*')), [stale])


if __name__ == '__main__':
    unittest.main()
