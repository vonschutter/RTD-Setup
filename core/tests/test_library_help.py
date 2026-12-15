"""Exercise documentation lookup, cache invalidation, and every list format."""

from __future__ import annotations

import os
import shutil
import subprocess
import unittest

from test_library_loading import LibraryFixture


class LibraryHelpTests(LibraryFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        text = self.library.read_text().replace(
            'global:\n', 'global:\n990 help_fixture::table_only ; Catalog fallback: with colon\n', 1,
        )
        fixtures = '''
help_fixture::inline() {
    # Description: Inline colon: backslash \\ and words
    :
}
help_fixture::multiline() {
    # Description:
    #   A continued summary.
    # Arguments: none
    :
}
help_fixture::table_only() {
    :
}
help_fixture::dash_description() {
    # Description: - A list value beginning with a dash.
    :
}
'''
        text = text.replace('# Load base color scheme for use in the library...',
                            fixtures + '\n# Load base color scheme for use in the library...', 1)
        self.library.write_text(text)

    def help_shell(self, script):
        return self.run_shell('source "$LIBRARY" "" || exit $?\n' + script)

    def test_literal_namespaced_lookup_uses_inline_then_catalog_fallback(self):
        result = self.help_shell('''
library::__get_function_description help_fixture::inline
library::__get_function_description help_fixture::multiline
library::__get_function_description help_fixture::table_only
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Inline colon: backslash \\ and words', result.stdout)
        self.assertIn('A continued summary.', result.stdout)
        self.assertIn('Catalog fallback: with colon', result.stdout)
        self.assertNotIn('<no description found>', result.stdout)

    def test_cold_and_warm_lists_match_without_accumulating_array_entries(self):
        result = self.help_shell('''
for mode in --zformat --hformat --make-doc ''; do
    library::list_loaded_internal_functions ${mode:+"$mode"} > "$TMPDIR/first" || exit $?
    library::list_loaded_internal_functions ${mode:+"$mode"} > "$TMPDIR/second" || exit $?
    cmp "$TMPDIR/first" "$TMPDIR/second" || exit 98
done
library::list_loaded_internal_functions --yformat || exit $?
first=$(declare -p functions_list)
library::list_loaded_internal_functions --yformat || exit $?
[[ "$first" == "$(declare -p functions_list)" && ${#functions_list[@]} -gt 3 ]]
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('bad substitution', result.stderr)

    def test_list_formats_contain_the_same_logical_records(self):
        result = self.help_shell('''
library::list_loaded_internal_functions --yformat || exit $?
for ((i=0; i<${#functions_list[@]}; i+=3)); do
    [[ "${functions_list[i]}" == "$((i/3+1))" ]] || exit 98
done
library::list_loaded_internal_functions --zformat > "$TMPDIR/zformat" || exit $?
printf '%s\n' "${functions_list[@]}" > "$TMPDIR/yformat"
cmp "$TMPDIR/zformat" "$TMPDIR/yformat"
''')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_descriptions_are_parsed_and_saved_once_per_source(self):
        result = self.help_shell('''
awk() {
    [[ "$*" != *'function trim(value)'* ]] || echo parse >> "$EVENTS"
    command awk "$@"
}
library::list_loaded_internal_functions --make-doc > /dev/null || exit $?
library::list_loaded_internal_functions --zformat > /dev/null || exit $?
library::list_loaded_internal_functions --yformat || exit $?
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / 'events').read_text().splitlines(), ['parse'])
        files = list((self.root / 'cache/rtd').glob('*'))
        self.assertEqual(len(files), 1)
        self.assertTrue(files[0].name.endswith('.cache'))
        self.assertIn(b'help_fixture::table_only\0Catalog fallback: with colon\0',
                      files[0].read_bytes())

    def test_fresh_process_reuses_disk_descriptions_without_parsing_source(self):
        first = self.help_shell('awk() { command awk "$@"; }\nlibrary::list_loaded_internal_functions --make-doc')
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.help_shell('''
awk() {
    if [[ "$*" == *'function trim(value)'* ]]; then echo UNEXPECTED-PARSE >&2; return 98; fi
    command awk "$@"
}
library::list_loaded_internal_functions --make-doc
''')
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(second.stderr, '')
        self.assertEqual(first.stdout, second.stdout)

    def test_cache_invalidates_when_content_changes_with_same_size_and_mtime(self):
        first = self.help_shell('library::__get_function_description help_fixture::multiline')
        self.assertEqual(first.returncode, 0, first.stderr)
        stat = self.library.stat()
        text = self.library.read_text().replace('A continued summary.', 'A different summary.')
        self.assertEqual(len(text.encode()), stat.st_size)
        self.library.write_text(text)
        os.utime(self.library, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        second = self.help_shell('library::__get_function_description help_fixture::multiline')
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn('A different summary.', second.stdout)

    def test_truncated_or_old_cache_is_rebuilt_without_executing_contents(self):
        initial = self.help_shell('library::list_loaded_internal_functions --make-doc')
        self.assertEqual(initial.returncode, 0, initial.stderr)
        cache = next((self.root / 'cache/rtd').glob('*.cache'))
        valid = cache.read_bytes()
        for malformed in (b'#mtime:9999999999\necho EXECUTED\n', valid[:-4]):
            with self.subTest(malformed=malformed[:20]):
                cache.write_bytes(malformed)
                result = self.help_shell('library::list_loaded_internal_functions --make-doc')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(initial.stdout, result.stdout)
                self.assertTrue(cache.read_bytes().endswith(b'END\0'))
                self.assertFalse((self.root / 'events').exists())

    def test_live_function_addition_and_removal_are_reflected_in_same_shell(self):
        result = self.help_shell('''
library::list_loaded_internal_functions --yformat || exit $?
first_count=${#functions_list[@]}
runtime_added() { :; }
library::list_loaded_internal_functions --yformat || exit $?
[[ ${#functions_list[@]} == $((first_count+3)) && " ${functions_list[*]} " == *' runtime_added '* ]] || exit 98
unset -f runtime_added
library::list_loaded_internal_functions --yformat || exit $?
[[ ${#functions_list[@]} == "$first_count" && " ${functions_list[*]} " != *' runtime_added '* ]]
''')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unwritable_cache_does_not_prevent_help(self):
        result = self.help_shell('''
library::__cache_dir() { echo /proc/rtd-unwritable-cache; }
library::__get_function_description help_fixture::multiline
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('A continued summary.', result.stdout)

    def test_function_documentation_uses_exact_name_and_library_source(self):
        result = self.help_shell('library::function_documentation help_fixture::multiline')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('A continued summary.', result.stdout)
        self.assertIn('Arguments: none', result.stdout)
        self.assertNotIn('End of documentation', result.stdout)
        result = self.help_shell('library::function_documentation "help_fixture::.*"')
        self.assertNotEqual(result.returncode, 0)

    def test_removed_temporary_library_still_has_documentation(self):
        temporary_library = self.library.with_name('_rtd_library.download-test')
        temporary_library.write_bytes(self.library.read_bytes())
        self.env['LIBRARY'] = str(temporary_library)
        result = self.help_shell('''
rm -- "$LIBRARY"
library::__get_function_description help_fixture::multiline || exit $?
library::function_documentation help_fixture::multiline
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count('A continued summary.'), 2)

    def test_documentation_does_not_change_callers_pipefail_setting(self):
        result = self.help_shell('''
set +o pipefail
library::__get_function_description help_fixture::multiline || exit $?
[[ "$(set -o | awk '$1 == "pipefail" {print $2}')" == off ]]
''')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_terminal_and_zenity_viewers_display_selected_documentation(self):
        for backend in ('dialog', 'zenity'):
            with self.subTest(backend=backend):
                for path in (self.root / 'picked', self.root / 'displayed'):
                    path.unlink(missing_ok=True)
                result = self.help_shell('''
_help_fixture_ui() {
    case " $* " in
        *' --list '* | *' --menu '*)
            printf '%s\n' "$@" > "$TMPDIR/picker-args"
            [[ ! -f "$TMPDIR/picked" ]] || return 1
            touch "$TMPDIR/picked"
            echo help_fixture::multiline
            ;;
        *' --text-info '*) cat > "$TMPDIR/displayed" ;;
        *)
            while [[ $# -gt 0 ]]; do
                if [[ "$1" == --msgbox ]]; then printf '%s\n' "$2" > "$TMPDIR/displayed"; return 0; fi
                shift
            done
            return 98
            ;;
    esac
}
dialog() { _help_fixture_ui "$@"; }
zenity() { _help_fixture_ui "$@"; }
library::show_devhelp "$BACKEND"
'''.replace('"$BACKEND"', f'"{backend}"'))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('A continued summary.', (self.root / 'displayed').read_text())
                args = (self.root / 'picker-args').read_text().splitlines()
                if backend == 'zenity':
                    self.assertIn('--title=RTD Library Function Documentation Viewer', args)
                    cells = args[10:]
                    self.assertEqual(len(cells) % 3, 0)
                    for index in range(0, len(cells), 3):
                        self.assertEqual(cells[index], str(index // 3 + 1))
                        self.assertNotEqual(cells[index + 1], '--')
                        self.assertTrue(cells[index + 2])
                    self.assertIn('help_fixture::multiline', cells[1::3])
                else:
                    self.assertIn('help_fixture::multiline', args)

    @unittest.skipUnless(shutil.which('zenity'), 'Zenity is not installed')
    def test_real_zenity_accepts_dash_prefixed_list_data_before_opening_display(self):
        result = self.help_shell('''
zenity() {
    printf '%s\\0' "$@" > "$TMPDIR/zenity-args"
    return 1
}
library::main --devhelp-gtk
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        args = [item.decode() for item in
                (self.root / 'zenity-args').read_bytes().split(b'\0')[:-1]]
        self.assertIn(' - A list value beginning with a dash.', args)
        # A nonexistent display prevents opening a window. An option error happens
        # earlier, so reaching GTK display initialization proves parsing succeeded.
        actual = subprocess.run(
            [shutil.which('zenity'), *args], capture_output=True, text=True, timeout=5,
            env={**os.environ, 'DISPLAY': '', 'WAYLAND_DISPLAY': '', 'LC_ALL': 'C'},
        )
        self.assertNotIn('This option is not available', actual.stderr)
        self.assertRegex(actual.stderr.lower(), r'(failed to open display|cannot open display)')
        self.assertNotIn('--', args)
        self.assertNotIn('- A list value beginning with a dash.', args)

    def test_viewer_cancellation_and_unexpected_failures_preserve_results(self):
        for backend in ('dialog', 'zenity'):
            for status in (1, 252, 255, 37):
                with self.subTest(backend=backend, status=status):
                    result = self.help_shell(f'''
dialog() {{ return {status}; }}
zenity() {{ return {status}; }}
library::show_devhelp {backend}
''')
                    self.assertEqual(result.returncode, 37 if status == 37 else 0, result.stderr)

    def test_yad_viewer_refresh_and_cleanup_only_stop_owned_processes(self):
        result = self.help_shell('''
pkill() { echo UNEXPECTED-PKILL >&2; return 99; }
yad() {
    case "$1" in
        --paned)
            count=0
            [[ ! -f "$TMPDIR/panes" ]] || read -r count < "$TMPDIR/panes"
            count=$((count+1)); echo "$count" > "$TMPDIR/panes"
            for ((i=0; i<100; i++)); do
                [[ ! -f "$TMPDIR/documentation-ready" ]] || break
                sleep .02
            done
            [[ -f "$TMPDIR/documentation-ready" ]] || return 98
            ((count > 1)) && return 1 || return 0
            ;;
        --text-info)
            for arg in "$@"; do
                [[ "$arg" != --filename=* ]] || file="${arg#--filename=}"
            done
            echo "$file" >> "$TMPDIR/viewer-files"
            for ((i=0; i<100; i++)); do
                [[ ! -s "$file" ]] || break
                sleep .02
            done
            cp "$file" "$TMPDIR/displayed"
            touch "$TMPDIR/documentation-ready"
            echo "$BASHPID" >> "$TMPDIR/children"
            exec sleep 30
            ;;
        --list)
            echo 'help_fixture::multiline|'
            echo "$BASHPID" >> "$TMPDIR/children"
            exec sleep 30
            ;;
        *) return 99 ;;
    esac
}
sleep 30 & unrelated=$!
library::show_devhelp_yad
rc=$?
kill -0 "$unrelated" || exit 98
kill "$unrelated"
wait "$unrelated" 2>/dev/null || true
exit "$rc"
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('A continued summary.', (self.root / 'displayed').read_text())
        self.assertEqual((self.root / 'panes').read_text().strip(), '2')
        self.assertFalse(list(self.root.glob('rtd-devhelp.*')))
        for pid in (self.root / 'children').read_text().splitlines():
            with self.subTest(child=pid), self.assertRaises(ProcessLookupError):
                os.kill(int(pid), 0)

    def test_yad_viewer_error_removes_private_files(self):
        result = self.help_shell('''
yad() { [[ "$1" != --paned ]] || return 37; exec sleep 30; }
library::show_devhelp_yad
''')
        self.assertEqual(result.returncode, 37, result.stderr)
        self.assertFalse(list(self.root.glob('rtd-devhelp.*')))


if __name__ == '__main__':
    unittest.main()
