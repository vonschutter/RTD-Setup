"""Media workflows with synthetic device inspection and no real device writes."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from test_oem_themes import library_function

MEDIA = '\n'.join(library_function(n) for n in (
    'media::_block_ancestry', 'media::_path_ancestry', 'media::validate_disk',
    'media::exclude_source_disk', 'media::validate_iso_target', 'media::write_iso', 'create_physical_media_from_iso',
    'oem::ventoy::unmount_device_partitions'))
STUBS = r'''
set -e
write_error() { echo "error:$*" >&2; }
write_status() { :; }
write_information() { :; }
security::ensure_admin() { return "${ADMIN_STATUS:-0}"; }
dependency::command_exists() { :; }
system::log_item() { :; }
test() {
    if [[ "$1" == -b ]]; then
        [[ "$2" == /dev/testdisk || "$2" == /dev/testswap ]]
    else builtin test "$@"; fi
}
findmnt() {
    local path="${!#}"
    if [[ "$*" == *'-o FSTYPE'* ]]; then echo "${FS_TYPE:-tmpfs}"; return; fi
    if [[ "$*" == *'-o UUID'* ]]; then echo filesystem-id; return; fi
    case "$path" in
        /run) echo 0:7 ;;
        /) echo "${ROOT_ID:-8:1}" ;;
        /boot) echo "${BOOT_ID:-8:1}" ;;
        "$ISO") echo "${SOURCE_ID:-8:1}" ;;
        "$BACKING") echo "${BACKING_ID:-8:1}" ;;
        *) echo 8:1 ;;
    esac
}
lsblk() {
    local path="${!#}" args="$*"
    [[ "$args" != "${FAIL_INSPECTION:-}" ]] || return 17
    case "$args" in
        '-nr -o MAJ:MIN,UUID') printf '%s filesystem-id\n' "${BTRFS_MEMBER:-8:1}" ;;
        '-s -nr -o MAJ:MIN /dev/block/8:17') printf '8:17\n8:16\n' ;;
        '-s -nr -o MAJ:MIN /dev/block/7:0') echo 7:0 ;;
        '-s -nr -o MAJ:MIN /dev/block/'*) printf '8:1\n8:0\n' ;;
        '-dn -o TYPE /dev/block/7:0') echo loop ;;
        '-dn -o TYPE /dev/block/'*) echo disk ;;
        '-dn -o TYPE /dev/testdisk') echo "${KIND:-disk}" ;;
        '-dn -o RO /dev/testdisk') echo "${READONLY:-0}" ;;
        '-dn -o TRAN /dev/testdisk') echo "${TRANSPORT:-usb}" ;;
        '-dn -o RM /dev/testdisk') echo "${REMOVABLE:-1}" ;;
        '-dn -o HOTPLUG /dev/testdisk') echo "${HOTPLUG:-1}" ;;
        '-dn -o MAJ:MIN /dev/testdisk') echo 8:16 ;;
        '-dn -o MAJ:MIN /dev/testswap') echo 8:17 ;;
        '-dn -b -o SIZE /dev/testdisk') echo "${CAPACITY:-1024}" ;;
        '-dn -b -o MAJ:MIN,SIZE,SERIAL,WWN /dev/testdisk')
            if [[ -f "$CHANGED" ]]; then echo '8:16 1024 replacement serial'; else echo '8:16 1024 original serial'; fi ;;
        '-nrpo PATH,MOUNTPOINTS /dev/testdisk')
            if [[ "${MOUNTED:-0}" == 1 && ! -f "$UNMOUNTED" ]]; then printf '/dev/testdisk\n/dev/testdisk1 /media/test\n'; else echo /dev/testdisk; fi ;;
        '-nrpo MOUNTPOINTS /dev/testdisk')
            if [[ "${MOUNTED:-0}" == 1 && ! -f "$UNMOUNTED" ]]; then echo /media/test; fi ;;
        *) echo "Unexpected device inspection: $*" >&2; return 99 ;;
    esac
}
losetup() { echo "$BACKING"; }
swapon() { printf '%s' "${SWAP:-}"; }
umount() { echo "unmount:$*" >> "$EVENTS"; [[ "${UNMOUNT_STATUS:-0}" == 0 ]] || return "$UNMOUNT_STATUS"; touch "$UNMOUNTED"; }
dd() { printf '%s\0' "$@" > "$DD_ARGS"; echo write >> "$EVENTS"; return "${WRITE_STATUS:-0}"; }
sync() { echo flush >> "$EVENTS"; return "${SYNC_STATUS:-0}"; }
dialog() {
    case " $* " in
        *' --programbox '*) cat >/dev/null; return "${PROGRESS_STATUS:-0}" ;;
        *' --yesno '*) echo confirm >> "$EVENTS"; [[ "${CHANGE_AFTER_CONFIRM:-0}" == 0 ]] || touch "$CHANGED"; return "${CONFIRM_STATUS:-0}" ;;
        *' --fselect '*) printf '%s' "$ISO"; return "${FILE_STATUS:-0}" ;;
        *) echo 'Unexpected dialog' >&2; return 99 ;;
    esac
}
oem::ventoy::select_usb_device() { echo /dev/testdisk; }
'''


class MediaSafetyTests(unittest.TestCase):
    def run_media(self, request, **overrides):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            iso = root / 'source image.iso'
            iso.write_bytes(b'iso data')
            backing = root / 'live image.iso'
            backing.touch()
            env = {**os.environ, 'ISO': str(iso), 'BACKING': str(backing),
                   'EVENTS': str(root / 'events'), 'DD_ARGS': str(root / 'dd'),
                   'CHANGED': str(root / 'changed'), 'UNMOUNTED': str(root / 'unmounted'), **overrides}
            result = subprocess.run(['bash', '--noprofile', '--norc', '-c', STUBS + MEDIA + '\n' + request],
                                    text=True, capture_output=True, timeout=5, env=env)
            events = (root / 'events').read_text().splitlines() if (root / 'events').exists() else []
            args = (root / 'dd').read_bytes().split(b'\0')[:-1] if (root / 'dd').exists() else []
            return result, events, args

    def test_disk_eligibility_and_protected_ancestry(self):
        for env, success in (({}, True), ({'KIND': 'part'}, False), ({'READONLY': '1'}, False),
                             ({'TRANSPORT': 'sata', 'REMOVABLE': '0', 'HOTPLUG': '0'}, False),
                             ({'ROOT_ID': '8:17'}, False), ({'BOOT_ID': '8:17'}, False),
                             ({'SWAP': '/dev/testswap'}, False),
                             ({'ROOT_ID': '7:0', 'BACKING_ID': '8:17'}, False),
                             ({'ROOT_ID': '7:0'}, True), ({'ROOT_ID': '0:1'}, False),
                             ({'ROOT_ID': '0:1', 'FS_TYPE': 'btrfs'}, True),
                             ({'ROOT_ID': '0:1', 'FS_TYPE': 'btrfs', 'BTRFS_MEMBER': '8:17'}, False),
                             ({'FAIL_INSPECTION': '-s -nr -o MAJ:MIN /dev/block/8:1'}, False)):
            with self.subTest(env=env):
                result, events, _ = self.run_media('media::validate_disk /dev/testdisk', **env)
                self.assertEqual(result.returncode == 0, success, result.stderr)
                self.assertEqual(events, [])

    def test_source_capacity_and_source_device_exclusion(self):
        for env, success in (({}, True), ({'CAPACITY': '1'}, False), ({'SOURCE_ID': '8:17'}, False)):
            result, events, _ = self.run_media('media::validate_iso_target "$ISO" /dev/testdisk', **env)
            self.assertEqual(result.returncode == 0, success, result.stderr)
            self.assertEqual(events, [])
        for request in ('rm "$ISO"', ': > "$ISO"', 'ISO="$ISO/missing"'):
            result, events, _ = self.run_media(request + '\nmedia::validate_iso_target "$ISO" /dev/testdisk')
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(events, [])

    def test_raw_write_arguments_unmount_flush_and_status(self):
        for env, expected in (({}, 0), ({'WRITE_STATUS': '23'}, 23),
                              ({'PROGRESS_STATUS': '7'}, 7), ({'SYNC_STATUS': '9'}, 9),
                              ({'UNMOUNT_STATUS': '17'}, 1)):
            result, events, args = self.run_media('create_physical_media_from_iso "$ISO"', MOUNTED='1', **env)
            self.assertEqual(result.returncode, expected, result.stderr)
            self.assertEqual(events[:2], ['confirm', 'unmount:-- /dev/testdisk1'])
            if 'UNMOUNT_STATUS' not in env:
                self.assertTrue(args[0].startswith(b'if=') and args[0].endswith(b'source image.iso'))
                self.assertIn(b'of=/dev/testdisk', args)
                self.assertIn(b'conv=fsync', args)
            else:
                self.assertNotIn('write', events)
            self.assertEqual('flush' in events, not bool({'WRITE_STATUS', 'PROGRESS_STATUS', 'UNMOUNT_STATUS'} & env.keys()))

    def test_cancellation_and_changed_target_prevent_write(self):
        for env, status in (({'CONFIRM_STATUS': '1'}, 1), ({'CONFIRM_STATUS': '255'}, 255),
                            ({'CHANGE_AFTER_CONFIRM': '1'}, 1), ({'ADMIN_STATUS': '8'}, 1),
                            ({'FILE_STATUS': '255'}, 255)):
            result, events, args = self.run_media('create_physical_media_from_iso', **env)
            self.assertEqual(result.returncode, status, result.stderr)
            self.assertNotIn('write', events)
            self.assertEqual(args, [])


if __name__ == '__main__':
    unittest.main()
