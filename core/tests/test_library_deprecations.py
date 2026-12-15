"""Deprecation visibility, quiet compatibility adapters, and migrated callers."""
import unittest
from test_library_loading import CORE, LibraryFixture
from test_oem_themes import library_function
from test_workflow_routes import shell_function


class LibraryDeprecationTests(LibraryFixture, unittest.TestCase):
    def test_registry_lists_callable_names_and_real_replacements_with_inline_guidance(self):
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
library::list_deprecated_functions
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        records = [line.split('\t') for line in result.stdout.splitlines()
                   if '\t2.69\t' in line]
        self.assertEqual(len(records), 13)
        self.assertEqual(len({r[0] for r in records}), len(records))
        for name, replacement, since, mode in records:
            with self.subTest(name=name):
                self.assertIn(f'`{name}`', (CORE.parent / 'docs/RTD_LIBRARY_COMPATIBILITY.md').read_text())
                self.assertEqual(since, '2.69')
                self.assertIn(mode, ('adapter', 'manual', 'legacy-helper'))
                result = self.run_shell('''
source "$LIBRARY" "" || exit $?
declare -F -- "$NAME" >/dev/null || exit 98
[[ "$REPLACEMENT" == - ]] || declare -F -- "$REPLACEMENT" >/dev/null || exit 99
library::function_documentation "$NAME"
''', env={'NAME': name, 'REPLACEMENT': replacement})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('Deprecated: since 2.69; retained through 2.x.', result.stdout)

    def test_cli_deprecation_filter_help_and_invalid_arguments(self):
        result = self.run_shell('''
source "$LIBRARY" "" || exit $?
clear() { :; }
library::main --help
library::main --deprecated InstallSoftwareFromRepo
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('--deprecated [function]', result.stdout)
        self.assertIn('InstallSoftwareFromRepo\tsoftware::check_native_package_dependency\t2.69\tmanual', result.stdout)
        result = self.run_shell('''
export -f hostnamectl curl wget
bash "$LIBRARY" --deprecated system::find_vm_bridge_gemini
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('system::find_vm_bridge_gemini\tsystem::find_vm_bridge\t2.69\tadapter', result.stdout)
        for args, status in (('missing::name', 1), ('--unknown', 2), ('one two', 2)):
            result = self.run_shell('source "$LIBRARY" "" || exit $?\nlibrary::main --deprecated ' + args)
            self.assertEqual(result.returncode, status, result.stderr)

    def test_forwarding_adapters_preserve_arguments_output_and_failure_without_warnings(self):
        adapters = (
            ('system::find_vm_bridge_gemini', 'system::find_vm_bridge'),
            ('system::download_and_manipulate_iso_debian', 'oem::task::auto_install_iso_debian'),
            ('rtd_oem_ubuntu_auto_install_iso_builder', 'oem::task::auto_install_iso_ubuntu'),
        )
        for name, target in adapters:
            for status in (0, 37):
                with self.subTest(name=name, status=status):
                    result = self.run_shell(f'''
write_warning() {{ echo UNEXPECTED-WARNING; }}
{target}() {{ printf '<%s>\\n' "$@"; return "$ALIAS_STATUS"; }}
''' + library_function(name) + f'\n{name} "one item" "*" ""', env={'ALIAS_STATUS': str(status)})
                    self.assertEqual(result.returncode, status, result.stderr)
                    self.assertEqual(result.stdout, '<one item>\n<*>\n<>\n')

    def test_source_has_no_automatic_deprecation_notices(self):
        result = self.run_shell('source "$LIBRARY" "" || exit $?\nlibrary::is_ready')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('Deprecated:', result.stdout + result.stderr)
        self.assertNotIn('DEPRECATED', result.stdout + result.stderr)

    def test_live_callers_use_existing_strict_api_without_legacy_install_name(self):
        for name in ('rtd_server_setup_choices_services', 'rtd_server_setup_choices_productivity'):
            self.assertNotIn('InstallSoftwareFromRepo', library_function(name))
            self.assertIn('software::check_native_package_dependency', library_function(name))
        for path in (CORE / '_rtd_recipies.info', CORE.parent / 'modules/simple-support-tool.mod/rtd-simple-support-tool'):
            code = '\n'.join(line for line in path.read_text().splitlines() if not line.lstrip().startswith('#'))
            self.assertNotIn('InstallSoftwareFromRepo', code)
        # The legacy helper chain still exists, and the active legacy bundle manager stays registered/shipped.
        for name in ('display_software_installation_choices_gtk', 'software::add_software_task',
                     'software::display_bundle_install_choices_gtk', 'software::display_bundle_removal_choices_gtk'):
            self.assertTrue(library_function(name))
        self.assertTrue((CORE.parent / 'modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy').is_file())

    def test_migrated_dropbox_recipe_is_idempotent_and_reports_vendor_or_required_package_failure(self):
        recipe = shell_function(CORE / '_rtd_recipies.info', 'recipe:_CLOUD:_Dropbox_Cloud_Storage')
        checker = library_function('software::check_native_package_dependency')
        for manager, vendor, state, install, expected in (
                ('apt', 0, 'present', 'success', 0), ('dnf', 0, 'missing', 'success', 0),
                ('apt', 23, 'present', 'success', 23), ('dnf', 0, 'missing', 'failure', 1),
                ('apt', 0, 'missing', 'ignored', 1), ('zypper', 0, 'present', 'success', 1),
                ('none', 0, 'present', 'success', 1)):
            with self.subTest(manager=manager, vendor=vendor, state=state, install=install):
                result = self.run_shell('''
set -e
hash() { [[ "$1" == "$MANAGER" ]]; }
write_status() { :; }
write_warning() { :; }
write_information() { :; }
write_error() { :; }
software::vendor_download_and_install() { echo vendor; return "$VENDOR_STATUS"; }
software::is_native_package_installed() { [[ "$PACKAGE_STATE" == present ]]; }
software::is_native_package_available() { return 0; }
software::add_native_package() {
    echo install
    case "$INSTALL_STATUS" in success) PACKAGE_STATE=present ;; failure) return 23 ;; ignored) : ;; esac
}
''' + checker + recipe + '\nrecipe:_CLOUD:_Dropbox_Cloud_Storage', env={
                    'MANAGER': manager, 'VENDOR_STATUS': str(vendor), 'PACKAGE_STATE': state,
                    'INSTALL_STATUS': install, 'TERMUITXT': 'nocolor'})
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertEqual('install' in result.stdout, manager in ('apt', 'dnf') and vendor == 0 and state == 'missing')

    def test_virtualbox_migration_preserves_distro_requests_and_qt_selection(self):
        text = (CORE / '_rtd_recipies.info').read_text()
        start = text.index('recipe:_Virtualization:_VirtualBox () {')
        recipe = text[start:text.index('\n}\n', start) + 3]
        for manager in ('apt', 'dnf', 'zypper'):
            for desktop in ('gnome', 'plasma'):
                with self.subTest(manager=manager, desktop=desktop):
                    repo = self.root / 'virtualbox.repo'
                    source = r'''
set -e
check_dependencies() { :; }
virt-what() { return 1; }
hash() { [[ "$1" == "$MANAGER" ]]; }
write_status() { :; }
write_warning() { :; }
write_information() { :; }
write_error() { :; }
software::is_native_package_installed() { echo "native:$1" >> "$EVENTS"; return 0; }
software::is_native_package_available() { echo UNEXPECTED >> "$EVENTS"; return 99; }
software::add_native_package() { echo UNEXPECTED >> "$EVENTS"; return 99; }
id() { echo vboxusers; }
usermod() { echo UNEXPECTED >> "$EVENTS"; return 99; }
test_debconf() { cat >/dev/null; }
wget() { echo fixture-key; }
rpm() { cat >/dev/null; }
dnf() { echo "dnf:$*" >> "$EVENTS"; }
''' + library_function('software::check_native_package_dependency')
                    source += recipe.replace('/usr/bin/debconf-set-selections', 'test_debconf').replace('/etc/yum.repos.d/virtualbox.repo', str(repo))
                    source += '\nrecipe:_Virtualization:_VirtualBox'
                    self.root.joinpath('events').unlink(missing_ok=True)
                    result = self.run_shell(source, env={'MANAGER': manager, 'DESKTOP_SESSION': desktop,
                                                       'SUDO_USER': 'alice', 'TERMUITXT': 'nocolor'})
                    self.assertEqual(result.returncode, 0, result.stderr)
                    events = (self.root / 'events').read_text().splitlines()
                    self.assertNotIn('UNEXPECTED', events)
                    expected = ['native:VirtualBox'] if manager == 'dnf' else [
                        'native:' + name for name in ('virtualbox', 'virtualbox-dkms', 'virtualbox-ext-pack', 'virtualbox-guest-additions-iso')]
                    if manager != 'dnf' and desktop != 'plasma':
                        expected.append('native:virtualbox-qt')
                    self.assertEqual([e for e in events if e.startswith('native:')], expected)
                    if manager == 'dnf':
                        self.assertEqual(sum(e.startswith('dnf:') for e in events), 2)

    def test_productivity_menus_use_idempotent_calls_for_existing_packages(self):
        support = CORE.parent / 'modules/simple-support-tool.mod/rtd-simple-support-tool'
        functions = (library_function('rtd_server_setup_choices_productivity'),
                     shell_function(support, 'rtd_setup_choices_cli_workstation'))
        for function in functions:
            name = function.split('(', 1)[0].strip()
            with self.subTest(menu=name):
                self.root.joinpath('events').unlink(missing_ok=True)
                source = r'''
set -e
clear() { :; }
dialog() { printf '%s\n' 2 3 4 5 6 7 8 9 10 11 12 14 15 16 17 >&2; }
write_status() { :; }
write_warning() { :; }
write_information() { :; }
write_error() { :; }
software::is_native_package_installed() { echo "$1" >> "$EVENTS"; return 0; }
software::add_native_package() { echo UNEXPECTED >> "$EVENTS"; return 99; }
''' + library_function('software::check_native_package_dependency')
                source += function.replace('>/dev/tty', '>/dev/null') + f'\n{name}'
                result = self.run_shell(source, env={'TERMUITXT': 'nocolor', 'RTD_GUI': 'dialog'})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual((self.root / 'events').read_text().splitlines(), [
                    'alpine', 'vim', 'finch', 'wordgrinder', 'sc', 'tpp', 'mc', 'cmus',
                    'byobu', 'w3m', 'lynx', 'rtorrent', 'openvpn', 'freesweep', 'bastet'])


if __name__ == '__main__':
    unittest.main()
