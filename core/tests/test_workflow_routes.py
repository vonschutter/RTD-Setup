"""Exercise repaired menu/recipe routes without changing the host system."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from test_oem_themes import library_function


ROOT = Path(__file__).resolve().parents[2]


def shell_function(path: Path, name: str) -> str:
    source = path.read_text()
    match = re.search(r"^" + re.escape(name) + r"\s*\(\s*\)\s*\{", source, re.M)
    if match is None:
        raise AssertionError(f"Missing function {name} in {path}")
    return source[match.start():source.index("\n}\n", match.end()) + 3]


class WorkflowRouteTests(unittest.TestCase):
    def run_shell(self, source, *, env=None, args=()):
        return subprocess.run(
            ['bash', '--noprofile', '--norc', '-c', source, 'route-test', *args],
            text=True, capture_output=True, timeout=5,
            env={**os.environ, **(env or {})},
        )

    def test_hardening_menu_dispatches_each_existing_action(self):
        actions = [
            'security::enable_firewall', 'security::configure_clamav',
            'security::configure_rkhunter', 'security::configure_auditd',
            'security::sysctl_hardening', 'security::secure_password_policy',
            'security::configure_fail2ban',
        ]
        for selected in ([i] for i in range(1, 8)):
            with self.subTest(selected=selected):
                stubs = '\n'.join(f'{name}() {{ echo {name}; }}' for name in actions)
                result = self.run_shell('''
security::ensure_admin() { return 0; }
write_information() { :; }
dialog() { printf '%s\n' "$SELECTION"; }
''' + stubs + '\n' + library_function('security::harden_ubuntu') +
                    '\nsecurity::harden_ubuntu', env={'SELECTION': ' '.join(map(str, selected))})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), [actions[i - 1] for i in selected])
                self.assertEqual(result.stderr, '')

    def test_hardening_records_failure_and_continues_remaining_actions(self):
        result = self.run_shell('''
security::ensure_admin() { return 0; }
write_information() { :; }
dialog() { echo '"2" "3"'; }
security::configure_clamav() { echo clamav; return 23; }
security::configure_rkhunter() { echo rkhunter; }
''' + library_function('security::harden_ubuntu') + '\nsecurity::harden_ubuntu')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(), ['clamav', 'rkhunter'])
        self.assertIn('security::configure_clamav failed', result.stderr)

    def test_hardening_cancel_and_denied_privileges_do_not_run_actions(self):
        for admin, dialog in ((1, 0), (0, 1), (0, 255)):
            with self.subTest(admin=admin, dialog=dialog):
                result = self.run_shell(f'''
security::ensure_admin() {{ return {admin}; }}
write_information() {{ :; }}
dialog() {{ echo 2; return {dialog}; }}
security::configure_clamav() {{ echo UNEXPECTED; }}
''' + library_function('security::harden_ubuntu') + '\nsecurity::harden_ubuntu')
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn('UNEXPECTED', result.stdout)

    def test_plex_recipe_preserves_install_remove_arguments_and_failure(self):
        recipe = shell_function(ROOT / 'core/_rtd_recipies.info',
                                'recipe:_Media:_Streaming_Servers')
        for args in ((), ('--remove',)):
            for status in (0, 23):
                with self.subTest(args=args, status=status):
                    result = self.run_shell('''
software::from_snapcraft.io() { printf '<%s>\n' "$@"; return "$SNAP_STATUS"; }
''' + recipe + '\nrecipe:_Media:_Streaming_Servers "$@"',
                        env={'SNAP_STATUS': str(status)}, args=args)
                    self.assertEqual(result.returncode, status, result.stderr)
                    self.assertEqual(result.stdout.splitlines(),
                                     ['<plexmediaserver>', *[f'<{a}>' for a in args]])

    def test_breach_check_displays_counts_only_for_valid_responses(self):
        source = library_function('security::check_if_password_pOwned') + r'''
RTD_GUI=dialog
dialog() { echo fixture >&2; }
sha1sum() { printf '12345%035d  -\n' 1; }
curl() { printf '%b' "$RESPONSE"; return "$STATUS"; }
write_status() { :; }
dialog::display_result() { echo "$result"; }
dialog::display_error() { echo "$1"; }
security::check_if_password_pOwned
'''
        other = f'{2:035d}:8\r\n'
        for response, status, expected in (
            (other, 0, '0 times'),
            (other + f'{1:035d}:1\r\n', 0, '1 time'),
            (f'{1:035d}:42\r\n' + other, 0, '42 times'),
            ('', 0, None), ('unavailable', 0, None), (other, 22, None),
        ):
            with self.subTest(response=response, status=status):
                result = self.run_shell(source, env={'RESPONSE': response, 'STATUS': str(status)})
                if expected:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.strip(), f'This password appeared {expected} in Pwned Passwords.')
                else:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('try again', result.stdout)

    def test_support_service_browser_filters_and_keeps_full_unit(self):
        support = ROOT / 'modules/simple-support-tool.mod/rtd-simple-support-tool'
        functions = '\n'.join(shell_function(support, 'rtd_admin_' + name)
                              for name in ('select', 'rows', 'browse', 'actions', 'services'))
        result = self.run_shell(functions + r'''
RTD_GUI=widget
unit=long-service-name-that-does-not-fit-in-a-narrow-terminal@demo.service
stty() { echo '18 64'; }
systemctl() {
    case " $* " in
        *" list-units "*) echo "$unit loaded active running Example" ;;
        *" list-unit-files "*) echo "$unit enabled disabled"; echo "other.service disabled disabled" ;;
        *) echo "Unexpected command: $*" >&2; return 1 ;;
    esac
}
widget() {
    printf '%s\n' "$*" >&2
    read -r answer || return 1
    printf '%s' "$answer" >&3
}
rtd_admin_run() { shift; printf '%s\n' "$@"; }
rtd_admin_services <<EOF
/filter
DEMO
$unit
restart
EOF
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        unit = 'long-service-name-that-does-not-fit-in-a-narrow-terminal@demo.service'
        self.assertEqual(result.stdout.splitlines(), ['systemctl', 'restart', '--', unit])
        menus = [line for line in result.stderr.splitlines() if 'System services (' in line]
        self.assertIn('other.service', menus[0])
        self.assertIn('active  enabled', menus[0])
        self.assertIn('System services (1)', menus[1])
        self.assertNotIn('other.service', menus[1])
        self.assertIn('--default-item ' + unit, menus[-1])

    def test_support_cancel_never_modifies_selected_account(self):
        support = ROOT / 'modules/simple-support-tool.mod/rtd-simple-support-tool'
        functions = '\n'.join(shell_function(support, 'rtd_admin_' + name)
                              for name in ('select', 'actions', 'run'))
        result = self.run_shell(functions + r'''
RTD_GUI=widget
widget() {
    if [[ " $* " == *" --yesno "* ]]; then echo "$*" >&2; return 1; fi
    echo delete >&3
}
userdel() { echo "unexpected user deletion"; }
groupdel() { echo "unexpected group deletion"; }
rtd_admin_actions users sample-user
rtd_admin_actions groups sample-group
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertIn('sample-user', result.stderr)
        self.assertIn('sample-group', result.stderr)

    def test_support_ppa_report_reaches_checker_then_returns_to_menu(self):
        support = ROOT / 'modules/simple-support-tool.mod/rtd-simple-support-tool'
        menu = '\n'.join(shell_function(support, name) for name in (
            'rtd_support_catalog', 'rtd_support_dialog_menu', 'rtd_support_dispatch',
            'rtd_support_ppa', 'rtd_admin_select',
        ))
        for distro in ('Ubuntu', 'Pop!_OS', 'Fedora'):
            with self.subTest(distro=distro):
                result = self.run_shell(menu + r'''
RTD_GUI=menu_dialog
menu_dialog() {
    read -r tag || return 1
    for arg in "$@"; do
        if [[ $arg == "$tag" ]]; then echo "$tag" >&3; return 0; fi
    done
    echo "Missing menu entry: $tag" >&2
    return 1
}
hostnamectl() { echo "$DISTRO"; }
software::rtd_ppa_checker() { echo PPA-REPORT; }
dialog::display_result() { printf '%s\n' "$result"; }
rtd_support_catalog
choice=$(rtd_support_dialog_menu "" <<< $'@software\nppa') || exit 1
rtd_support_dispatch "$choice"
next=$(rtd_support_dialog_menu "$choice" <<< packages) || exit 1
[[ $next == packages ]]
''', env={'DISTRO': distro})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('Personal Package Archives' if distro == 'Fedora' else 'PPA-REPORT',
                              result.stdout)
                self.assertEqual('PPA-REPORT' in result.stdout, distro != 'Fedora')
                self.assertEqual(result.stderr, '')

    def test_preseed_automatically_confirms_disk_writes(self):
        renderer = library_function('template::preseed_cfg::auto_disk_layout')
        for encryption, method in [('no', 'regular'), ('YES', 'crypto')]:
            with self.subTest(method=method):
                result = self.run_shell(
                    renderer + '\ntemplate::preseed_cfg::auto_disk_layout /dev/stdout',
                    env={'Preference_DiskEncryption': encryption, 'Preference_Disk_Password': 'test'},
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                lines = result.stdout.splitlines()
                self.assertIn(f'd-i partman-auto/method string {method}', lines)
                self.assertIn('d-i partman/choose_partition select finish', lines)
                for key in (
                    'partman-lvm/confirm', 'partman-lvm/confirm_nooverwrite',
                    'partman-md/confirm', 'partman-partitioning/confirm_write_new_label',
                    'partman/confirm', 'partman/confirm_nooverwrite',
                ):
                    self.assertIn(f'd-i {key} boolean true', lines)
                self.assertEqual('d-i partman-crypto/confirm boolean true' in lines, method == 'crypto')

    def test_preseed_prompt_success_fallback_and_cancellation(self):
        for preference_status, confirmation_status in (
            (0, 0), (0, 1), (1, 0), (255, 0), (1, 1), (1, 255), (23, 23),
        ):
            for existing in (False, True):
                with self.subTest(preferences=preference_status, confirm=confirmation_status,
                                  existing=existing), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory) / 'preseed output'
                    root.mkdir()
                    output = root / 'preseed.cfg'
                    if existing:
                        output.write_text('existing configuration\n')
                    result = self.run_shell('''
kvm::util::read_common_options() { :; }
kvm::util::read_distro_options() { :; }
system::log_item() { :; }
write_error() { echo "$*" >&2; }
kvm::get_vm_config_preferences() { echo preferences >> "$EVENTS"; return "$PREF_STATUS"; }
dialog::prompt_yes_no() { echo confirmation >> "$EVENTS"; return "$CONFIRM_STATUS"; }
template::preseed_cfg::early_command() { echo "early:$#:$1" >> "$EVENTS"; }
template::preseed_cfg::main() { echo "main:$#:$1" >> "$EVENTS"; }
template::preseed_cfg::auto_disk_layout() { echo "layout:$#:$1" >> "$EVENTS"; }
template::preseed_cfg::late_command() { echo "late:$#:$1" >> "$EVENTS"; }
system::preseed_to_ubuntu_ks_cfg() { echo convert >> "$EVENTS"; }
''' + library_function('system::make_preseed_cfg') + '\nsystem::make_preseed_cfg',
                    env={'_role': 'server', '_ask': 'YES', '_saveto': str(root),
                         '_distribution': 'debian', 'Preference_CopySSHKey': 'no',
                         'PREF_STATUS': str(preference_status),
                         'CONFIRM_STATUS': str(confirmation_status),
                         'EVENTS': str(root / 'events')})
                    accepted = preference_status == 0 or confirmation_status == 0
                    self.assertEqual(result.returncode == 0, accepted, result.stderr)
                    events = (root / 'events').read_text().splitlines()
                    expected = ['preferences']
                    if preference_status:
                        expected.append('confirmation')
                    if accepted:
                        expected += [f'{phase}:1:{output}' for phase in
                                     ('early', 'main', 'layout', 'late')] + ['convert']
                    self.assertEqual(events, expected)
                    self.assertEqual(output.exists(), accepted or existing)
                    if existing:
                        self.assertEqual(output.read_text(), 'existing configuration\n')

    def test_preseed_renderer_failure_stops_later_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_shell('''
kvm::util::read_common_options() { :; }
kvm::util::read_distro_options() { :; }
kvm::get_vm_config_preferences() { :; }
system::log_item() { :; }
template::preseed_cfg::early_command() { return 23; }
template::preseed_cfg::main() { echo UNEXPECTED; }
template::preseed_cfg::auto_disk_layout() { echo UNEXPECTED; }
template::preseed_cfg::late_command() { echo UNEXPECTED; }
system::preseed_to_ubuntu_ks_cfg() { echo UNEXPECTED; }
''' + library_function('system::make_preseed_cfg') + '\nsystem::make_preseed_cfg',
            env={'_role': 'server', '_ask': 'NO', '_saveto': directory,
                 '_distribution': 'debian', 'Preference_CopySSHKey': 'no'})
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('UNEXPECTED', result.stdout)

    def run_whonix(self, root, *, env=None):
        return self.run_shell('''
whonix::init_context() { :; }
write_warning() { echo "$*" >&2; }
write_status() { :; }
whonix::add_extra_workstation() { echo "extra:$1" >> "$EVENTS"; }
virsh() {
    shift 2
    case "$1" in
        list) [[ "$EXISTING" == 1 ]] && printf '%s\n' Whonix-Gateway Whonix-Workstation; return 0 ;;
        dumpxml) echo "<domain><devices><disk><source file='installed-$WHONIX_VERSION.qcow2'/></disk></devices></domain>" ;;
        define)
            echo "define:$2" >> "$EVENTS"
            return "$DEFINE_STATUS"
            ;;
        *) echo "Unexpected virsh command: $*" >&2; return 99 ;;
    esac
}
''' + library_function('whonix::define_vms') + '\nwhonix::define_vms',
        env={'WORK_DIR': str(root / 'work'), 'IMAGE_DIR': str(root / 'images with spaces'),
             'WHONIX_VERSION': '17', 'REFRESH': '0', 'ADD_WORKSTATION': '0',
             'EVENTS': str(root / 'events'), 'EXISTING': '0', 'DEFINE_STATUS': '0',
             **(env or {})})

    def whonix_assets(self, root):
        (root / 'work').mkdir()
        (root / 'images with spaces').mkdir()
        for name in ('Whonix-Gateway', 'Whonix-Workstation'):
            (root / 'work' / f'{name}.xml').write_text(
                "<domain><devices><disk><source file='old.qcow2'/></disk>"
                "<graphics type='spice' listen='none'><listen type='none'/>"
                "</graphics></devices></domain>"
            )

    def test_whonix_discovers_staged_or_workdir_images_with_spaces(self):
        for staged in (False, True):
            with self.subTest(staged=staged), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.whonix_assets(root)
                for name in ('Whonix-Gateway', 'Whonix-Workstation'):
                    (root / 'work' / f'{name}-fallback.qcow2').touch()
                    if staged:
                        (root / 'images with spaces' / f'{name}-staged.qcow2').touch()
                result = self.run_whonix(root)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, '')
                self.assertEqual(len((root / 'events').read_text().splitlines()), 2)
                for name in ('Whonix-Gateway', 'Whonix-Workstation'):
                    xml = ET.parse(root / 'work' / f'{name}-fixed.xml')
                    suffix = 'staged' if staged else 'fallback'
                    folder = 'images with spaces' if staged else 'work'
                    self.assertEqual(xml.find('.//source').get('file'),
                                     str(root / folder / f'{name}-{suffix}.qcow2'))
                    self.assertEqual(xml.find('.//graphics').get('listen'), '127.0.0.1')

    def test_whonix_missing_image_and_define_failure_stop_the_workflow(self):
        for missing in (False, True):
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.whonix_assets(root)
                if not missing:
                    for name in ('Whonix-Gateway', 'Whonix-Workstation'):
                        (root / 'work' / f'{name}.qcow2').touch()
                result = self.run_whonix(root, env={'DEFINE_STATUS': '23'})
                self.assertNotEqual(result.returncode, 0)
                events = root / 'events'
                self.assertEqual(len(events.read_text().splitlines()) if events.exists() else 0,
                                 0 if missing else 1)
                self.assertNotIn('command not found', result.stderr)

    def test_whonix_keeps_existing_version_unless_refresh_is_requested(self):
        for refresh in ('0', '1'):
            with self.subTest(refresh=refresh), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.whonix_assets(root)
                for name in ('Whonix-Gateway', 'Whonix-Workstation'):
                    (root / 'work' / f'{name}.qcow2').touch()
                result = self.run_whonix(root, env={
                    'EXISTING': '1', 'REFRESH': refresh, 'ADD_WORKSTATION': '1',
                })
                self.assertEqual(result.returncode, 0, result.stderr)
                events = (root / 'events').read_text().splitlines()
                if refresh == '0':
                    self.assertEqual(events, [f'extra:{root}/work/Whonix-Workstation.qcow2'])
                else:
                    self.assertEqual(len(events), 2)
                    self.assertTrue(all(event.startswith('define:') for event in events))

    def test_minecraft_generator_copies_current_standalone_module_idempotently(self):
        module = ROOT / 'modules/minecraft-server-manager.mod/rtd-minecraft-server'
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'minecraft launcher'
            result = self.run_shell(
                library_function('template::minecraft_server_launcher') + '''
template::minecraft_server_launcher --write "$1" || exit 1
template::minecraft_server_launcher --write "$1"
''', args=(str(output),), env={'_MODS_DIR': str(ROOT / 'modules')})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_bytes(), module.read_bytes())
            syntax = subprocess.run(['bash', '-n', str(output)], capture_output=True, text=True)
            self.assertEqual(syntax.returncode, 0, syntax.stderr)
            help_result = subprocess.run(['bash', str(output), '--help'],
                                         capture_output=True, text=True, timeout=5)
            self.assertEqual(help_result.returncode, 0, help_result.stderr)
            self.assertIn('Usage:', help_result.stdout)

    def test_minecraft_generator_rejects_missing_module_and_invalid_arguments(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'core').mkdir()
            library = root / 'core/library'
            library.write_text(library_function('template::minecraft_server_launcher'))
            target = root / 'launcher'
            target.write_text('keep existing launcher\n')
            for args in (('--write', str(target)), (), ('--write',),
                         ('--write', ''), ('--unknown', str(target)),
                         ('--write', str(target), 'extra')):
                with self.subTest(args=args):
                    result = self.run_shell('''
write_error() { echo "$*" >&2; }
source "$GENERATOR"
template::minecraft_server_launcher "$@"
''', args=args, env={'GENERATOR': str(library), '_MODS_DIR': str(root / 'missing')})
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(target.read_text(), 'keep existing launcher\n')

    def test_minecraft_generator_propagates_copy_failure(self):
        result = self.run_shell('''
cp() { return 23; }
''' + library_function('template::minecraft_server_launcher') +
            '\ntemplate::minecraft_server_launcher --write unused-output',
            env={'_MODS_DIR': str(ROOT / 'modules')})
        self.assertEqual(result.returncode, 23, result.stderr)

    def minecraft_assets(self, root, *, legacy_startup=False):
        home = root / 'account home'
        home.mkdir()
        (home / '.bashrc').write_text('# preserve user settings\n' +
                                    ('~/minecraft-server\n' if legacy_startup else ''))
        module = root / 'modules/minecraft-server-manager.mod/rtd-minecraft-server'
        module.parent.mkdir(parents=True)
        module.write_text('#!/bin/bash\n'
                          'printf "launched:%s:%s\\n" "$USER" "$HOME" >> "$EVENTS"\n'
                          'exit "${LAUNCH_STATUS:-0}"\n')
        return home, module

    def run_minecraft_setup(self, root, *, env=None, repeat=1):
        source = '''
write_status() { :; }
write_information() { :; }
write_error() { echo "$*" >&2; }
clear() { :; }
security::ensure_admin() { return "$ADMIN_STATUS"; }
getent() {
    [[ "$2" == "$EXPECTED_USER" ]] || return 1
    printf '%s:x:%s:1000::%s:/bin/bash\n' "$2" "$ACCOUNT_UID" "$ACCOUNT_HOME"
}
java() { return "$JAVA_STATUS"; }
software::check_native_package_dependency() {
    if [[ "$1" == default-jre ]]; then
        echo "dependency:$*" >> "$EVENTS"
        return "$DEPENDENCY_STATUS"
    fi
    echo "package:$*" >> "$EVENTS"
}
dialog() {
    case "$*" in
        *--checklist*) echo "$MENU_SELECTION"; return "$MENU_STATUS" ;;
        *--yesno*) echo confirmation >> "$EVENTS"; return "$CONFIRM_STATUS" ;;
        *) echo 'Unexpected dialog' >&2; return 99 ;;
    esac
}
sudo() {
    [[ "$1" == -H && "$2" == -u && "$3" == "$EXPECTED_USER" ]] || return 98
    local account="$3" phase
    shift 3
    if [[ "$2" != -c ]]; then
        phase=launch
    elif [[ "$3" == cat* ]]; then
        phase=install
    else
        phase=startup
    fi
    echo "sudo:$account:$phase" >> "$EVENTS"
    [[ "$SUDO_FAIL_PHASE" != "$phase" ]] || return 23
    HOME="$ACCOUNT_HOME" USER="$account" "$@"
}
system::toggle_oem_auto_login() { echo "autologin:$_OEM_USER:$*" >> "$EVENTS"; return "$AUTOLOGIN_STATUS"; }
'''
        source += library_function('template::minecraft_server_launcher')
        source += '\n' + library_function('rtd_server_setup_choices_services')
        source += f'\nfor ((i=0; i<{repeat}; i++)); do\n'
        source += 'rtd_server_setup_choices_services || exit $?\ndone\n'
        return self.run_shell(source, env={
            'ACCOUNT_HOME': str(root / 'account home'), 'EXPECTED_USER': 'alice',
            'ACCOUNT_UID': '1000', 'SUDO_USER': 'alice', '_OEM_USER': '',
            '_MODS_DIR': str(root / 'modules'), 'TMPDIR': str(root),
            'EVENTS': str(root / 'events'), 'ADMIN_STATUS': '0',
            'JAVA_STATUS': '0', 'DEPENDENCY_STATUS': '0', 'AUTOLOGIN_STATUS': '0',
            'SUDO_FAIL_PHASE': '', 'CONFIRM_STATUS': '1', 'MENU_SELECTION': '1',
            'MENU_STATUS': '0', **(env or {}),
        })

    def test_minecraft_setup_uses_account_home_and_does_not_duplicate_startup(self):
        for legacy_startup in (False, True):
            with self.subTest(legacy=legacy_startup), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                home, module = self.minecraft_assets(root, legacy_startup=legacy_startup)
                result = self.run_minecraft_setup(root, repeat=2)
                self.assertEqual(result.returncode, 0, result.stderr)
                launcher = home / 'minecraft-server'
                self.assertEqual(launcher.read_bytes(), module.read_bytes())
                self.assertEqual(launcher.stat().st_mode & 0o777, 0o755)
                startup = (home / '.bashrc').read_text()
                self.assertEqual(startup.count('minecraft-server'), 1)
                self.assertTrue(startup.startswith('# preserve user settings\n'))
                events = (root / 'events').read_text().splitlines()
                self.assertEqual(events.count('autologin:alice:--enable'), 2)
                self.assertFalse(any(event.startswith('launched:') for event in events))
                self.assertFalse(any(path.name.startswith('tmp.') for path in root.iterdir()))

    def test_minecraft_startup_is_interactive_only_and_launch_uses_selected_user(self):
        for confirm in ('0', '255'):
            with self.subTest(confirm=confirm), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                home, _ = self.minecraft_assets(root)
                result = self.run_minecraft_setup(root, env={
                    '_OEM_USER': 'builder', 'EXPECTED_USER': 'builder',
                    'CONFIRM_STATUS': confirm,
                })
                self.assertEqual(result.returncode, 0, result.stderr)
                events = (root / 'events').read_text().splitlines()
                self.assertEqual(sum(event.startswith('launched:builder:') for event in events),
                                 1 if confirm == '0' else 0)
                # Sourcing .bashrc in a noninteractive shell must not start a server.
                check = self.run_shell('set -e; source "$1"; echo SOURCED', args=(str(home / '.bashrc'),),
                                       env={'EVENTS': str(root / 'events')})
                self.assertEqual(check.returncode, 0, check.stderr)
                self.assertIn('SOURCED', check.stdout)
                self.assertEqual((root / 'events').read_text().splitlines(), events)
                # Execute the registered command in an interactive shell with a controlled HOME.
                check = subprocess.run(
                    ['bash', '--noprofile', '--norc', '-i', '-c', 'source "$1"',
                     'startup-test', str(home / '.bashrc')], capture_output=True,
                    text=True, timeout=5, env={**os.environ, 'HOME': str(home),
                                              'USER': 'builder', 'EVENTS': str(root / 'events')},
                )
                self.assertEqual(check.returncode, 0, check.stderr)
                self.assertEqual((root / 'events').read_text().splitlines()[-1],
                                 f'launched:builder:{home}')

    def test_minecraft_failures_stop_setup_before_following_actions(self):
        cases = [
            ({'ADMIN_STATUS': '1'}, False, False),
            ({'SUDO_USER': 'root'}, False, False),
            ({'ACCOUNT_UID': '0'}, False, False),
            ({'JAVA_STATUS': '1', 'DEPENDENCY_STATUS': '1'}, False, False),
            ({'_MODS_DIR': '/nonexistent/rtd-test-modules'}, False, False),
            ({'SUDO_FAIL_PHASE': 'install'}, False, False),
            ({'SUDO_FAIL_PHASE': 'startup'}, True, False),
            ({'AUTOLOGIN_STATUS': '1'}, True, True),
            ({'CONFIRM_STATUS': '0', 'LAUNCH_STATUS': '23'}, True, True),
        ]
        for env, launcher_exists, autologin_attempted in cases:
            with self.subTest(env=env), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                home, _ = self.minecraft_assets(root)
                result = self.run_minecraft_setup(root, env=env)
                self.assertNotEqual(result.returncode, 0, result.stderr)
                self.assertEqual((home / 'minecraft-server').exists(), launcher_exists)
                events = (root / 'events').read_text() if (root / 'events').exists() else ''
                self.assertEqual('autologin:' in events, autologin_attempted)
                if env.get('AUTOLOGIN_STATUS') == '1':
                    self.assertNotIn('confirmation', events)
                self.assertFalse(any(path.name.startswith('tmp.') for path in root.iterdir()))

    def test_server_menu_cancellation_and_lamp_selection_keep_their_routes(self):
        for selection, status in (('1', '1'), ('1', '255'), ('2', '0')):
            with self.subTest(selection=selection, status=status), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                result = self.run_minecraft_setup(root, env={
                    'MENU_SELECTION': selection, 'MENU_STATUS': status,
                })
                self.assertEqual(result.returncode, 0, result.stderr)
                if status == '0':
                    self.assertEqual((root / 'events').read_text().splitlines(), [
                        f'package:{package}' for package in (
                            'apache2', 'mysql-server', 'php', 'libapache2-mod-php',
                            'php-mcrypt', 'php-mysql', 'phpmyadmin', 'nodejs',
                        )
                    ])
                else:
                    self.assertFalse((root / 'events').exists())

    def test_server_menu_unexpected_dialog_failure_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.run_minecraft_setup(root, env={'MENU_STATUS': '127'})
            self.assertEqual(result.returncode, 127)
            self.assertFalse((root / 'events').exists())


if __name__ == '__main__':
    unittest.main()
