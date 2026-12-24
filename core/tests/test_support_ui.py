"""Exercise the actual support frontends on a private terminal, without sudo."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest


SUPPORT = Path(__file__).resolve().parents[2] / "modules/simple-support-tool.mod/rtd-simple-support-tool"


@unittest.skipUnless(shutil.which("tmux"), "requires tmux for a private terminal")
class SupportUI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.socket = str(self.directory / "tmux")
        self.addCleanup(self.tmux, "kill-server", check=False)

    def tmux(self, *args, check=True):
        return subprocess.run(
            ["tmux", "-S", self.socket, "-f", "/dev/null", *args],
            text=True, capture_output=True, check=check, timeout=5,
        ).stdout

    def start(self, body):
        script = self.directory / "start"
        script.write_text('source "$1"\n' + body + '\necho "TEST FINISHED"\nread -r\n')
        self.tmux("new-session", "-d", "-x", "80", "-y", "24", "bash", str(script), str(SUPPORT))

    def screen(self, expected, *keys):
        if keys:
            self.tmux("send-keys", *keys)
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            view = self.tmux("capture-pane", "-p")
            if expected in view:
                return view
            time.sleep(0.03)
        self.fail(f"Missing {expected!r} in:\n{view}")

    def test_curses_menu_form_and_confirmation_share_bash_worker(self):
        self.start(r'''
rtd_support_select_ui ""
useradd() { echo "TEST USERADD: $*"; }
show_main_menu
''')
        self.screen("CATEGORIES")
        self.screen("New local user name", "Down", "Right", "Down", "Down", "Enter")
        self.screen("Create local user sample", "sample", "Enter")
        self.screen("CATEGORIES", "Enter")  # default No
        self.screen("New local user name", "Enter")
        self.screen("Create local user sample", "sample", "Enter")
        self.screen("TEST USERADD: -m -- sample", "Right", "Enter")
        self.screen("CATEGORIES", "Enter")
        self.screen("TEST FINISHED", "q")

    def test_streams_and_native_tty_preserve_status_and_echo(self):
        self.start(r'''
rtd_support_select_ui ""
printf 'XXX\n50\nMidpoint\nXXX\n' | $RTD_GUI --gauge "Progress" 0 0
rtd_support_console "Native tool" bash -c 'read -rs -p "Private input: " answer; echo; echo "Size: ${#answer}"; exit 7'
echo "STATUS $?"
''')
        self.screen("Private input:")
        view = self.screen("Exit 7", "example", "Enter")
        self.assertIn("Size: 7", view)
        self.assertNotIn("example", view)
        self.screen("STATUS 7", "Enter")

    def test_curses_checklist_and_cancel(self):
        self.start(r'''
rtd_support_select_ui ""
choices=$($RTD_GUI --separate-output --checklist "Pick tools" 0 0 0 one Alpha on two Beta off 3>&1 1>&2 2>&3)
value=$(rtd_admin_select --inputbox "Type here" 0 0)
echo "cancel=$? value=$value choices=${choices//$'\n'/,}"
''')
        self.screen("Pick tools")
        self.screen("Type here", "Down", "Space", "Enter")
        self.screen("cancel=1 value= choices=one,two", "Escape")

    def test_explicit_mode_survives_byobu_launch(self):
        self.start(r'''
unset TMUX STY BYOBU_BACKEND
byobu() { printf 'session: %s\n' "$*"; }
byobu-tmux() { byobu "$@"; }
rtd_support_main --dialog
''')
        view = self.screen("TEST FINISHED").replace("\n", "")
        self.assertIn("new-session -A", view)
        self.assertIn("--in-session --dialog", view)

    def test_compact_browser_keeps_selection_after_details(self):
        self.start(r'''
rtd_support_select_ui ""
rtd_admin_rows() { printf 'alice\tUID 1234\nbob\tUID 5678\n'; }
rtd_admin_details() { $RTD_GUI --msgbox "Selected $1: $2" 0 0; }
show_main_menu
''')
        self.screen("CATEGORIES")
        self.tmux("resize-window", "-x", "54", "-y", "16")
        self.screen("Browse local users", "Down", "Right")
        self.screen("Local users (2)", "Enter")
        self.screen("Name contains", "/")
        self.screen("Local users (1)", "BOB", "Enter")
        self.screen("Account details", "Enter")
        self.screen("Selected users: bob", "Enter")
        self.assertIn("bob", self.screen("Local users (1)", "Enter"))

    @unittest.skipUnless(shutil.which("dialog"), "requires dialog")
    def test_classic_menu_routes_to_same_worker_without_python(self):
        self.start(r'''
python3() { exit 99; }
rtd_support_select_ui --dialog
useradd() { echo "TEST USERADD: $*"; }
show_main_menu
''')
        self.screen("Users & groups")
        self.screen("Browse local users", "Down", "Enter")
        self.screen("New local user name", "Down", "Down", "Enter")
        self.screen("Create local user sample", "sample", "Enter")
        self.screen("TEST USERADD: -m -- sample", "Left", "Enter")

    @unittest.skipUnless(shutil.which("dialog"), "requires dialog")
    def test_dialog_skips_python_and_automatic_fallback(self):
        self.start(r'''
python3() { echo probe >> "$0.probes"; return 1; }
rtd_support_select_ui --dialog
echo "manual=$RTD_GUI"
[[ ! -e $0.probes ]] && echo "probe skipped"
rtd_support_select_ui ""
[[ -e $0.probes ]] && echo "fallback=$RTD_GUI"
''')
        view = self.screen("TEST FINISHED")
        self.assertIn("manual=dialog", view)
        self.assertIn("probe skipped", view)
        self.assertIn("fallback=dialog", view)
