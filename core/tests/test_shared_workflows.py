"""Consolidated networking/compression contracts, using isolated host fixtures."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from test_oem_themes import library_function


class SharedWorkflowTests(unittest.TestCase):
    def run_bridge(self, *, bridges=(), active='', defined='', active_status=0, defined_status=0, alias=False):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            net = root / 'net'
            net.mkdir()
            for name, state, members in bridges:
                iface = net / name
                (iface / 'brif').mkdir(parents=True)
                (iface / 'operstate').write_text(state + '\n')
                for member in members:
                    (iface / 'brif' / member).touch()
            source = '''
set -e
system::log_item() { return 7; }
ip() { echo '1: br0 inet 192.0.2.1/24'; }
virsh() {
    echo "$*" >> "$EVENTS"
    if [[ "$*" == 'net-list --state-active --name' ]]; then
        printf '%s' "$ACTIVE"; return "$ACTIVE_STATUS"
    elif [[ "$*" == 'net-list --all --name' ]]; then
        printf '%s' "$DEFINED"; return "$DEFINED_STATUS"
    fi
    return 99
}
''' + library_function('system::find_vm_bridge').replace('/sys/class/net', str(net))
            source += library_function('system::find_vm_bridge_gemini')
            source += '\nsystem::find_vm_bridge' + ('_gemini' if alias else '')
            result = subprocess.run(['bash', '-c', source], text=True, capture_output=True, timeout=5,
                                    env={**os.environ, 'ACTIVE': active, 'DEFINED': defined,
                                         'ACTIVE_STATUS': str(active_status), 'DEFINED_STATUS': str(defined_status),
                                         'EVENTS': str(root / 'events')})
            events = (root / 'events').read_text().splitlines() if (root / 'events').exists() else []
            return result, events

    def test_network_preference_stdout_status_and_bounded_queries(self):
        cases = (
            ({'bridges': [('br0', 'up', ['enp1s0'])]}, 'bridge=br0', 0),
            ({'active': '\nother\ndefault\n', 'defined': 'defined'}, 'network=default', 1),
            ({'active': 'other\nsecond\n', 'defined': 'default'}, 'network=other', 1),
            ({'defined': 'other\ndefault\n'}, 'network=default', 2),
            ({'defined': 'other\nsecond\n'}, 'network=other', 2),
            ({}, 'NONE', 2),
            ({'active': 'partial\n', 'active_status': 17, 'defined': 'fallback'}, 'network=fallback', 2),
            ({'defined': 'partial', 'defined_status': 17}, 'NONE', 2),
        )
        for args, expected, queries in cases:
            for alias in (False, True):
                with self.subTest(args=args, alias=alias):
                    result, events = self.run_bridge(alias=alias, **args)
                    self.assertEqual(result.stdout.strip(), expected, result.stderr)
                    self.assertEqual(result.returncode, 1 if expected == 'NONE' else 0, result.stderr)
                    self.assertEqual(len(events), queries)

    def test_ineligible_bridge_members_and_states_fall_back_to_libvirt(self):
        for bridge in (('br-012345abcdef', 'up', ['eth0']), ('br0', 'down', ['eth0']),
                       ('br0', 'up', ['vnet0', 'tap0', 'veth123'])):
            result, events = self.run_bridge(bridges=[bridge], active='default')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), 'network=default')
            self.assertEqual(len(events), 1)

    def test_compression_reports_literal_backslashes_and_keeps_caller_result(self):
        source = '''
set -e
result=caller
write_information() { :; }
tool::_format_elapsed_time() { echo 0s; }
tool::_compress_7z_items() {
    RTD_COMPRESS_CREATED_ARCHIVES=('name\\nwith\\slashes.7z')
    RTD_COMPRESS_FAILED_ITEMS=()
}
''' + library_function('tool::_compress_selected_items') + '''
tool::_compress_selected_items provided 0 1 'name\\nwith\\slashes'
[[ "$result" == caller ]]
'''
        result = subprocess.run(['bash', '-c', source], text=True, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('name\\nwith\\slashes.7z', result.stdout)


if __name__ == '__main__':
    unittest.main()
