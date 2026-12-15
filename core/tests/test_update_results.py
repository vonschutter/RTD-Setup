"""Exercise update matrices and failure paths without invoking a package manager."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_oem_themes import library_function
from test_workflow_routes import shell_function, ROOT

HELPERS = '\n'.join(library_function(name) for name in (
    'software::_update_apt_packages', 'software::_update_native_packages',
    'software::_update_channel', 'software::_update_progress',
    'software::update_system_txt', 'software::update_system', 'software::update_all_ui'))
STUBS = r'''
set -e
hash() { [[ " ${MANAGERS:-} " == *" $1 "* ]]; }
write_status() { :; }
write_host() { :; }
write_information() { echo "info:$*"; }
write_warning() { echo "warning:$*"; }
write_error() { echo "error:$*"; }
security::ensure_admin() { return "${ADMIN_STATUS:-0}"; }
software::enable_extra_repos() { echo repos >> "$EVENTS"; return "${REPO_STATUS:-0}"; }
command_stub() {
    echo "$*" >> "$EVENTS"
    if [[ "$*" == 'apt-get upgrade -s' ]]; then
        printf '%s\n' "${SIMULATION:-2 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.}"
    fi
    [[ "$*" != "${FAIL_COMMAND:-}" ]] || return 23
}
dnf() { command_stub dnf "$@"; }
zypper() { command_stub zypper "$@"; }
apt-get() { command_stub apt-get "$@"; }
dpkg() { command_stub dpkg "$@"; }
pkcon() { command_stub pkcon "$@"; }
snap() { command_stub snap "$@"; }
software::update_flatpaks() { command_stub flatpak "$@"; }
term::task_exec_list_output() { "$@"; }
software::report_updates_installed_today() { echo history >> "$EVENTS"; return "${HISTORY_STATUS:-0}"; }
software::offer_reboot_if_required() { echo "reboot-check:$*" >> "$EVENTS"; return "${REBOOT_STATUS:-0}"; }
dialog() {
    case " $* " in
    *' --checklist '*)
        n=0
        [[ ! -f "$MENU_COUNT" ]] || read -r n < "$MENU_COUNT"
        echo "$((n + 1))" > "$MENU_COUNT"
        (( n == 0 )) || return "${QUIT_STATUS:-1}"
        [[ -z "${MENU_STATUS:-}" ]] || return "$MENU_STATUS"
        printf '%s' "${SELECTION:-}" >&2
        ;;
    *' --progressbox '*) cat; return "${PROGRESS_STATUS:-0}" ;;
    *' --msgbox '*) printf '%s\n' "$*" >> "$SUMMARY"; return "${SUMMARY_STATUS:-0}" ;;
    *) echo "Unexpected dialog: $*" >&2; return 99 ;;
    esac
}
'''


class UpdateResultTests(unittest.TestCase):
    def run_update(self, request, **overrides):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = {**os.environ, 'MANAGERS': 'apt snap flatpak', 'EVENTS': str(root / 'events'),
                   'MENU_COUNT': str(root / 'menus'), 'SUMMARY': str(root / 'summary'),
                   '_LOGFILE': str(root / 'log'), 'RTD_GUI': 'dialog', **overrides}
            result = subprocess.run(['bash', '--noprofile', '--norc', '-c', STUBS + HELPERS + '\n' + request],
                                    env=env, text=True, capture_output=True, timeout=8)
            def read(name):
                file = root / name
                return file.read_text() if file.exists() else ''
            return result, read('events').splitlines(), read('summary')

    def test_native_managers_and_modes_complete_expected_steps_once(self):
        apt = ['apt-get update', 'apt-get upgrade -s', 'dpkg --configure -a',
               'apt-get upgrade -y', 'apt-get full-upgrade -y',
               'apt-get --purge autoremove -y', 'apt-get clean']
        for mode in ('text', 'ui', 'compact'):
            for manager in ('dnf', 'zypper', 'apt', 'pkcon'):
                expected = {'dnf': ['dnf -y upgrade'], 'apt': apt,
                            'zypper': ['zypper up -y'] + (['zypper dup -y --auto-agree-with-licenses --allow-vendor-change'] if mode == 'text' else []),
                            'pkcon': ['pkcon -y refresh'] + (['pkcon get-updates'] if mode != 'text' else []) + ['pkcon -y update --autoremove']}[manager]
                if mode != 'compact':
                    expected = ['repos'] + expected
                with self.subTest(mode=mode, manager=manager):
                    result, events, _ = self.run_update(f'software::_update_native_packages {mode}', MANAGERS=manager)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(events, expected)
                    # Each failed prerequisite must stop the native transaction, even under set -e's disabled contexts.
                    for index, step in enumerate(expected):
                        if step == 'repos':
                            continue
                        result, events, _ = self.run_update(
                            f'if software::_update_native_packages {mode}; then rc=0; else rc=$?; fi; exit "$rc"',
                            MANAGERS=manager, FAIL_COMMAND=step)
                        self.assertEqual(result.returncode, 23, (step, result.stderr))
                        self.assertEqual(events, expected[:index + 1])

    def test_manager_preference_is_preserved(self):
        for mode, manager in (('text', 'dnf'), ('compact', 'dnf'), ('ui', 'zypper')):
            result, events, _ = self.run_update(f'software::_update_native_packages {mode}', MANAGERS='apt dnf zypper pkcon')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(any(event.startswith(manager + ' ') for event in events), events)

    def test_apt_zero_pending_and_unparseable_simulation(self):
        for simulation, success in (('0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.', True),
                                    ('APT returned unexpected text', False)):
            result, events, _ = self.run_update('software::_update_native_packages text',
                                               MANAGERS='apt', SIMULATION=simulation)
            self.assertEqual(result.returncode == 0, success, result.stderr)
            self.assertEqual(events, ['repos', 'apt-get update', 'apt-get upgrade -s'])

    def test_channels_continue_and_aggregate_failures_in_both_terminal_interfaces(self):
        for helper in ('software::update_system_txt', 'software::update_system'):
            for failed in ('apt-get update', 'snap refresh', 'flatpak --noninteractive -y', ''):
                with self.subTest(helper=helper, failed=failed):
                    result, events, _ = self.run_update(helper, FAIL_COMMAND=failed)
                    self.assertEqual(result.returncode == 0, not bool(failed), result.stderr)
                    self.assertIn('snap refresh', events)
                    self.assertIn('flatpak --noninteractive -y', events)
                    if failed and helper.endswith('_txt'):
                        self.assertIn('finished with errors', result.stdout)
                        self.assertNotIn('channels completed successfully', result.stdout)

    def test_absent_optional_stores_and_unsupported_native_manager(self):
        for helper in ('software::update_system_txt', 'software::update_system'):
            for managers, success in (('dnf', True), ('', False)):
                result, events, _ = self.run_update(helper, MANAGERS=managers)
                self.assertEqual(result.returncode == 0, success, result.stderr)
                self.assertNotIn('snap refresh', events)
                self.assertNotIn('flatpak --noninteractive -y', events)

    def test_admin_failure_prevents_all_operations(self):
        for helper in ('software::update_system_txt', 'software::update_system', 'software::update_all_ui'):
            result, events, _ = self.run_update(helper, ADMIN_STATUS='9')
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(events, [])

    def test_history_log_and_reboot_failure_are_not_swallowed(self):
        for env in ({'HISTORY_STATUS': '6'}, {'REBOOT_STATUS': '8'}, {'_LOGFILE': '/dev/null/missing'}):
            result, _, _ = self.run_update('software::update_system_txt', **env)
            self.assertNotEqual(result.returncode, 0)

    def test_ui_keeps_worker_log_and_dialog_failures_until_quit(self):
        selection = 'Native_Software_Packages\nSnap_Apps\nFlatpak_Apps'
        for env in ({}, {'FAIL_COMMAND': 'apt-get update'}, {'FAIL_COMMAND': 'snap refresh'},
                    {'FAIL_COMMAND': 'flatpak --noninteractive -y'}, {'PROGRESS_STATUS': '7'},
                    {'_LOGFILE': '/dev/null/missing'}, {'SUMMARY_STATUS': '8'},
                    {'HISTORY_STATUS': '9'}, {'REBOOT_STATUS': '3'}):
            with self.subTest(env=env):
                result, events, summary = self.run_update('software::update_all_ui', SELECTION=selection, **env)
                self.assertEqual(result.returncode == 0, not bool(env), result.stderr)
                self.assertIn('snap refresh', events)
                self.assertIn('flatpak --noninteractive -y', events)
                self.assertIn('reboot-check:--dialog', events)
                if not env:
                    self.assertIn('channels completed successfully', summary)
                elif 'SUMMARY_STATUS' not in env and 'REBOOT_STATUS' not in env:
                    self.assertIn('finished with errors', summary)

    def test_ui_cancel_empty_unknown_and_backend_error(self):
        for env, success in (({'MENU_STATUS': '1'}, True), ({'MENU_STATUS': '255'}, True),
                             ({'SELECTION': ''}, True), ({'SELECTION': 'touch /tmp/UNEXPECTED'}, False),
                             ({'MENU_STATUS': '42'}, False)):
            with self.subTest(env=env):
                result, events, summary = self.run_update('software::update_all_ui; code=$?; echo CONTINUED; exit "$code"', **env)
                self.assertEqual(result.returncode == 0, success, result.stderr)
                if success:
                    self.assertEqual(events, [])
                    self.assertIn('CONTINUED', result.stdout)
                self.assertNotIn('apt-get update', events)

    def test_progress_pipeline_status_with_and_without_pipefail(self):
        for pipefail in ('set +o pipefail', 'set -o pipefail'):
            for status in ('0', '17'):
                result, _, _ = self.run_update(pipefail + '''
software::_update_channel() { echo output; return "$WORKER_STATUS"; }
local_test() { local -a dialog_command=(dialog); software::_update_progress native title; }
local_test
''', WORKER_STATUS=status)
                self.assertEqual(result.returncode, int(status), result.stderr)

    def test_updater_entrypoint_retains_update_status_through_cleanup(self):
        main = shell_function(ROOT / 'modules/oem-system-update.mod/rtd-update-system', 'main')
        for args, distro, update, cleanup, expected in (
                ('', 'debian', 23, 0, 23), ('', 'fedora', 23, 0, 23),
                ('', 'debian', 0, 17, 17), ('', 'fedora', 0, 0, 0),
                ('--noui', 'fedora', 23, 0, 23)):
            with self.subTest(args=args, distro=distro, update=update, cleanup=cleanup):
                result, events, _ = self.run_update('''
rtd::bootstrap_library() { :; }
script::initialize_runtime() { :; }
script::show_banner() { :; }
system::distribution_type() { echo "$DISTRO"; }
software::update_system_txt() { echo text >> "$EVENTS"; return "$UPDATE"; }
software::update_all_ui() { echo ui >> "$EVENTS"; return "$UPDATE"; }
script::offer_remove_abandoned_flatpaks() { echo cleanup >> "$EVENTS"; return "$CLEANUP"; }
''' + main + f'\nmain {args}', DISTRO=distro, UPDATE=str(update), CLEANUP=str(cleanup))
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertEqual(events[0], 'text' if distro == 'debian' or args == '--noui' else 'ui')
                self.assertEqual('cleanup' in events, args != '--noui')

    def test_finalizer_records_update_warning_and_continues(self):
        function = shell_function(ROOT / 'core/rtd-vm-template-finalize-linux.sh',
                                  'rtd_template_finalize::full_software_update')
        result, events, _ = self.run_update('''
rtd_template_finalize::write_status() { echo "$1:$2" >> "$EVENTS"; }
software::update_system_txt() { return 23; }
''' + function + '''
rtd_template_finalize::full_software_update
echo continued >> "$EVENTS"
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(events, ['system-update:running', 'system-update:warning', 'continued'])

    def test_updater_initialization_failure_cannot_continue_after_pause(self):
        main = shell_function(ROOT / 'modules/oem-system-update.mod/rtd-update-system', 'main')
        for phase in ('load', 'admin', 'runtime'):
            with self.subTest(phase=phase):
                result, events, _ = self.run_update('''
rtd::bootstrap_library() { [[ "$FAIL_PHASE" != load ]]; }
security::ensure_admin() { [[ "$FAIL_PHASE" != admin ]]; }
script::initialize_runtime() { [[ "$FAIL_PHASE" != runtime ]]; }
pause::for_input() { echo pause >> "$EVENTS"; return 0; }
script::show_banner() { echo UNEXPECTED >> "$EVENTS"; }
software::update_system_txt() { echo UNEXPECTED >> "$EVENTS"; }
''' + main + '\nmain --noui', FAIL_PHASE=phase)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(events, ['pause'])


if __name__ == '__main__':
    unittest.main()
