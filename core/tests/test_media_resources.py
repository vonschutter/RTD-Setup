"""Ventoy resource ownership and atomic download regressions, without real mounts/network."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from test_oem_themes import library_function

ROOT = Path(__file__).resolve().parents[2]


class MediaResourceTests(unittest.TestCase):
    def run_shell(self, source, root, **env):
        return subprocess.run(['bash', '--noprofile', '--norc', '-c', source], text=True,
                              capture_output=True, timeout=5,
                              env={**os.environ, 'TMPDIR': str(root), 'EVENTS': str(root / 'events'), **env})

    def test_ventoy_modes_and_owned_mount_cleanup_on_every_failure(self):
        function = library_function('oem::ventoy::setup_usb')
        for mode in ('--recreate', '--update', '--sync-isos'):
            stages = ('', 'mount', 'brand', 'sync', 'unmount')
            stages += ('bios',) if mode != '--sync-isos' else ()
            stages += ('prepare', 'copy') if mode != '--update' else ()
            for failed in stages:
                with self.subTest(mode=mode, failed=failed), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    source = r'''
set -e
write_error() { echo "$*" >&2; }
write_status() { :; }
system::log_item() { :; }
dependency::command_exists() { :; }
security::ensure_admin() { :; }
media::validate_disk() { echo "$1"; }
oem::ventoy::download() { echo download >> "$EVENTS"; echo "$TMPDIR/ventoy"; }
oem::ventoy::create_usb() { echo "create:$*" >> "$EVENTS"; }
oem::ventoy::detect_data_partition() { echo /dev/testdisk1; }
lsblk() { printf '%s' "${BORROWED:-}"; }
step() { echo "$1" >> "$EVENTS"; [[ "$1" != "$FAIL_STAGE" ]]; }
mount() { step mount; }
umount() { step unmount; }
sync() { step sync; }
oem::ventoy::prepare_folders() { step prepare; }
oem::ventoy::copy_isos() { step copy; }
oem::ventoy::brand_media() { step brand; }
oem::ventoy::install_legacy_bios_fallback() { step bios; }
''' + function + f'\noem::ventoy::setup_usb --device /dev/testdisk {mode}\n'
                    result = self.run_shell(source, root, FAIL_STAGE=failed)
                    self.assertEqual(result.returncode == 0, not bool(failed), result.stderr)
                    events = (root / 'events').read_text().splitlines()
                    self.assertEqual('download' in events, mode != '--sync-isos')
                    if failed != 'mount':
                        self.assertEqual(events.count('unmount'), 1, events)
                    self.assertEqual(bool(list(root.glob('rtd-ventoy-mount.*'))), failed == 'unmount')
                    if not failed:
                        self.assertEqual('copy' in events, mode != '--update')
                        self.assertEqual('bios' in events, mode != '--sync-isos')
                        if mode == '--update':
                            self.assertTrue(any('--update' in e for e in events if e.startswith('create:')))
                        elif mode == '--recreate':
                            self.assertTrue(any('--force' in e for e in events if e.startswith('create:')))

    def test_borrowed_mount_and_caller_traps_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            borrowed = root / 'borrowed mount'
            borrowed.mkdir()
            source = r'''
trap 'echo caller-exit >> "$EVENTS"' EXIT
before=$(trap -p EXIT)
write_error() { :; }
write_status() { :; }
system::log_item() { :; }
dependency::command_exists() { :; }
security::ensure_admin() { :; }
media::validate_disk() { echo "$1"; }
oem::ventoy::detect_data_partition() { echo /dev/testdisk1; }
lsblk() { echo "$BORROWED"; }
oem::ventoy::prepare_folders() { :; }
oem::ventoy::copy_isos() { return 17; }
umount() { echo UNEXPECTED >> "$EVENTS"; }
''' + library_function('oem::ventoy::setup_usb') + r'''
if oem::ventoy::setup_usb --device /dev/testdisk --sync-isos; then exit 99; fi
[[ "$before" == "$(trap -p EXIT)" ]] || exit 98
'''
            result = self.run_shell(source, root, BORROWED=str(borrowed))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(borrowed.is_dir())
            self.assertEqual((root / 'events').read_text().splitlines(), ['caller-exit'])

    def test_value_parsers_reject_missing_values_and_unknown_options_promptly(self):
        options = {
            'oem::ventoy::setup_usb': ('--device', '--version', '--dest', '--reserve-mib', '--source'),
            'oem::ventoy::create_usb': ('--device', '--ventoy-dir', '--reserve-mib'),
            'oem::ventoy::download': ('--version', '--dest'),
            'oem::ventoy::copy_isos': ('--mount', '--source'),
            'oem::ventoy::install_legacy_bios_fallback': ('--mount', '--ventoy-dir'),
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for helper, flags in options.items():
                for args in ('--unknown', *(arg for flag in flags for arg in (flag, flag + ' --other'))):
                    with self.subTest(helper=helper, args=args):
                        result = self.run_shell('write_error() { :; }\n' + library_function(helper) + f'\n{helper} {args}', root)
                        self.assertEqual(result.returncode, 2, result.stderr)

    def test_download_atomic_publication_failure_cleanup_cache_and_backend_fallback(self):
        function = library_function('oem::task::iso::download_url')
        for backend in ('curl', 'wget'):
            for mode in ('success', 'failure', 'empty', 'cached'):
                with self.subTest(backend=backend, mode=mode), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    dest = root / 'image with spaces.iso'
                    old_partial = Path(str(dest) + '.part')
                    old_partial.write_text('old partial')
                    if mode == 'cached':
                        dest.write_text('cached image')
                    source = r'''
set -e
write_error() { :; }
write_status() { :; }
write_information() { :; }
command() {
    if [[ "$1" == -v && ( "$2" == curl || "$2" == wget ) ]]; then [[ "$2" == "$BACKEND" ]];
    else builtin command "$@"; fi
}
transfer() {
    local output=''
    while (( $# )); do
        case "$1" in --output|-O) output="$2"; shift 2 ;; *) shift ;; esac
    done
    printf '%s\n' "$output" >> "$EVENTS"
    [[ "$MODE" == empty ]] || printf 'complete image' > "$output"
    [[ "$MODE" != failure ]] || return 23
}
curl() { transfer "$@"; }
wget() { transfer "$@"; }
trap 'echo caller-exit >> "$EVENTS"' EXIT
''' + function + '\noem::task::iso::download_url https://example.invalid/image "$DEST"\n'
                    result = self.run_shell(source, root, MODE=mode, BACKEND=backend, DEST=str(dest))
                    self.assertEqual(result.returncode == 0, mode in ('success', 'cached'), result.stderr)
                    self.assertEqual(old_partial.read_text(), 'old partial')
                    self.assertEqual(list(root.glob('*.part.*')), [])
                    if mode in ('success', 'cached'):
                        self.assertEqual(dest.read_text(), 'cached image' if mode == 'cached' else 'complete image')
                    else:
                        self.assertFalse(dest.exists())
                    self.assertEqual((root / 'events').read_text().splitlines()[-1], 'caller-exit')

    def test_raw_entrypoint_forwards_supplied_iso(self):
        script = (ROOT / 'modules/oem-system-admin.mod/rtd-make-bootable-usb-drive').read_text()
        tail = script[script.rindex('\nrtd::bootstrap_library '):]
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_shell('''
set -- 'one image.iso'
rtd::bootstrap_library() { :; }
create_physical_media_from_iso() { printf '<%s>' "$@"; return 0; }
''' + tail, Path(directory))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, '<one image.iso>')

    def test_copy_helper_preserves_old_file_on_copy_ui_or_flush_failure(self):
        helper = library_function('dialog::copy_with_progress')
        for backend in ('cp', 'pv', 'gauge'):
            for failed in ('', 'copy', 'gauge', 'flush'):
                if failed == 'gauge' and backend != 'gauge':
                    continue
                with self.subTest(backend=backend, failed=failed), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    source_iso = root / 'source image.iso'
                    source_iso.write_text('complete image')
                    dest = root / 'copied image.iso'
                    dest.write_text('old image')
                    source = r'''
set -e
umask 022
write_error() { :; }
write_information() { :; }
write_warning() { :; }
type() { [[ "$BACKEND" == gauge ]]; }
hash() { [[ "$BACKEND" != cp ]]; }
cp() { builtin command cp "$@"; [[ "$FAIL_STAGE" != copy ]] || return 23; }
pv() { cat -- "${!#}"; [[ "$BACKEND" != gauge ]] || echo 100 >&2; [[ "$FAIL_STAGE" != copy ]] || return 23; }
dialog() { cat >/dev/null; [[ "$FAIL_STAGE" != gauge ]] || return 7; }
sync() { [[ "$FAIL_STAGE" != flush ]] || return 9; }
''' + helper + '\ndialog::copy_with_progress "$ISO" "$DEST" "$TMPDIR"'
                    result = self.run_shell(source, root, BACKEND=backend, FAIL_STAGE=failed,
                                            ISO=str(source_iso), DEST=str(dest))
                    self.assertEqual(result.returncode == 0, not bool(failed), result.stderr)
                    self.assertEqual(dest.read_text(), 'old image' if failed else 'complete image')
                    self.assertEqual(list(root.glob('*.part.*')), [])
                    self.assertEqual(list(root.glob('rtd-copy.*')), [])
                    if not failed:
                        self.assertEqual(dest.stat().st_mode & 0o777, 0o644)

    def test_existing_ventoy_copy_failure_returns_and_cleans_owned_mount(self):
        helper = library_function('util::add_iso_to_ventoy')
        for borrowed in (False, True):
            for failed in ('', 'copy', 'flush'):
                with self.subTest(borrowed=borrowed, failed=failed), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    (root / 'source.iso').write_text('fixture')
                    existing = root / 'existing'
                    existing.mkdir()
                    source = r'''
set -e
write_status() { :; }
write_warning() { :; }
write_information() { :; }
write_error() { :; }
system::log_item() { :; }
security::ensure_admin() { :; }
media::validate_disk() { :; }
dialog::display_error() { :; }
lsblk() {
    case "$*" in
        '-d -o NAME,SIZE,MODEL,TRAN') echo 'testdisk 1G model usb' ;;
        '-ln -o NAME /dev/testdisk') echo testdisk1 ;;
        '-no LABEL /dev/testdisk1') echo Ventoy ;;
        '-dn -o PKNAME /dev/testdisk1') echo testdisk ;;
        '-n -o MOUNTPOINT /dev/testdisk1') printf '%s' "$BORROWED" ;;
        *) return 99 ;;
    esac
}
dialog() { [[ "$*" != *--menu* ]] || echo /dev/testdisk1 >&2; }
mount() { echo mount >> "$EVENTS"; }
umount() { echo unmount >> "$EVENTS"; rm -rf -- "${!#}/OEMImages"; }
dialog::copy_with_progress() { [[ "$FAIL_STAGE" != copy ]]; }
sync() { [[ "$FAIL_STAGE" != flush ]]; }
''' + helper + r'''
if util::add_iso_to_ventoy "$TMPDIR/source.iso"; then rc=0; else rc=$?; fi
echo continued
exit "$rc"
'''
                    result = self.run_shell(source, root, FAIL_STAGE=failed,
                                            BORROWED=str(existing) if borrowed else '')
                    self.assertEqual(result.returncode == 0, not bool(failed), result.stderr)
                    self.assertIn('continued', result.stdout)
                    events = (root / 'events').read_text().splitlines() if (root / 'events').exists() else []
                    self.assertEqual(events, [] if borrowed else ['mount', 'unmount'])
                    self.assertEqual(list(root.glob('rtd-ventoy-mount.*')), [])
                    self.assertTrue(existing.is_dir())

    def test_create_usb_recreate_update_confirmation_and_failure_routes(self):
        helper = library_function('oem::ventoy::create_usb')
        for mode in ('--force --gpt --reserve-mib 08', '--update'):
            for failed in ('', 'payload', 'confirmation', 'installer', 'refresh'):
                with self.subTest(mode=mode, failed=failed), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    installer = root / 'Ventoy2Disk.sh'
                    installer.write_text('#!/bin/bash\ncat >/dev/null\necho "install:$*" >> "$EVENTS"\n[[ "$FAIL_STAGE" != installer ]]\n')
                    installer.chmod(0o755)
                    source = r'''
set -e
write_error() { :; }
write_status() { :; }
write_information() { :; }
system::log_item() { :; }
dependency::command_exists() { :; }
security::ensure_admin() { :; }
media::validate_disk() { echo "$1"; }
media::exclude_source_disk() { [[ "$FAIL_STAGE" != payload ]]; }
oem::ventoy::wipe_device() { echo wipe >> "$EVENTS"; }
oem::ventoy::unmount_device_partitions() { echo unmount >> "$EVENTS"; }
oem::ventoy::refresh_device_partitions() { echo refresh >> "$EVENTS"; [[ "$FAIL_STAGE" != refresh ]]; }
type() { :; }
dialog() { [[ "$FAIL_STAGE" != confirmation ]]; }
''' + helper + f'\noem::ventoy::create_usb --device /dev/testdisk --ventoy-dir "$TMPDIR" {mode}'
                    result = self.run_shell(source, root, FAIL_STAGE=failed, _LOGFILE=str(root / 'log'),
                                            RTD_VENTOY_CONFIRMED='0' if failed == 'confirmation' else '1')
                    self.assertEqual(result.returncode == 0, not bool(failed), result.stderr)
                    events = (root / 'events').read_text().splitlines() if (root / 'events').exists() else []
                    if failed in ('payload', 'confirmation'):
                        self.assertEqual(events, [])
                    else:
                        self.assertEqual(events[0], 'unmount' if mode == '--update' else 'wipe')
                        self.assertIn('install:-u /dev/testdisk' if mode == '--update' else 'install:-I -g -r 8 /dev/testdisk', events)

    def test_copy_catalog_detects_same_size_corruption_and_reports_copy_failures(self):
        helper = library_function('oem::ventoy::copy_isos')
        for mode in ('identical', 'corrupt', 'failure'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source_dir = root / 'source'
                source_dir.mkdir()
                (source_dir / 'image.iso').write_text('good')
                mounted = root / 'mount'
                dest_dir = mounted / 'Images/OSS'
                dest_dir.mkdir(parents=True)
                dest = dest_dir / 'image.iso'
                dest.write_text('good' if mode == 'identical' else 'evil')
                source = r'''
set -e
write_status() { :; }
write_information() { :; }
write_warning() { :; }
write_error() { :; }
system::log_item() { :; }
dependency::command_exists() { :; }
oem::ventoy::classify_iso() { echo Images/OSS; }
dialog::copy_with_progress() { echo copy >> "$EVENTS"; [[ "$MODE" != failure ]] || return 23; cp -- "$1" "$2"; }
sync() { :; }
''' + helper + '\noem::ventoy::copy_isos --mount "$MOUNT" --source "$SOURCE"'
                result = self.run_shell(source, root, MODE=mode, SOURCE=str(source_dir), MOUNT=str(mounted))
                self.assertEqual(result.returncode == 0, mode != 'failure', result.stderr)
                self.assertEqual((root / 'events').exists(), mode != 'identical')
                self.assertEqual(dest.read_text(), 'evil' if mode == 'failure' else 'good')


if __name__ == '__main__':
    unittest.main()
