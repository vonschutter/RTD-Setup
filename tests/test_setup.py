#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  test_setup.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Check Setup contention, selections, handoffs, templates and recovery without host
#::               changes.
#:: Value:        Catch regressions in component selection and recovery before deployment.
#:: Usage:        Run from the checkout as a normal user, without sudo.
#:: Examples:     python3 -B -m unittest discover -s tests -p test_setup.py
#:: Dependencies: Python 3 unittest and the local RTD checkout; Bash for shell fixtures.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Check Setup contention, selections, handoffs, templates and recovery without host changes.

Run python3 -B -m unittest discover -s tests from RTD-Setup with Bash and Git.
Private fixtures exercise interactive and unattended use without sudo or network.
"""
import fcntl
import os
import time
import shutil
from pathlib import Path
import subprocess
import tempfile
import unittest

INSTALLER = Path(__file__).resolve().parents[1] / "rtd-me.sh.cmd"


class InstallerTests(unittest.TestCase):
    def test_windows_auto_delegates_to_core_without_owning_seal(self):
        batch = INSTALLER.read_text().split("\n:CMDSCRIPT\n")[1]
        self.assertIn('"--auto" goto RTD_UNATTENDED', batch)
        worker = batch.split("\n:RTD_UNATTENDED\n")[1]
        self.assertIn("RTD-Core-Admin-Tools/main/core/rtd-oem-windows-setup.ps1", worker)
        self.assertIn("-NonInteractive", worker)
        self.assertIn("-Preset Minimal -SkipGuestTools -SkipSysprep", worker)
        self.assertNotIn("splash", worker)
        self.assertIn("exit /b %errorlevel%", worker)

    def setUp(self):
        # Create local component repositories and a disposable installation root.
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.sources = Path(temp.name)
        self.root = self.sources / "isolated root"
        self.env = dict(os.environ, RTD_BOOTSTRAP_NO_GUI="1")

    def setup(self, *args, answers="", status=0):
        # Run Setup against the local component fixtures.
        result = subprocess.run(["bash", INSTALLER, "--root", self.root, "--source-dir",
                                 self.sources, *args], env=self.env, input=answers,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, timeout=20)
        self.assertEqual(result.returncode, status, result.stdout)
        return result.stdout

    def test_suse_bootstrap_uses_native_providers(self):
        # Only the test Zypper function is visible, never the host package manager.
        source = INSTALLER.read_text()
        install = source[source.index("install_packages() {"):source.index("setup_window() {")]
        output = subprocess.check_output(["bash", "-c", install + """
PATH=/nonexistent
zypper() { echo "$*"; }
install_packages git python3 curl sudo ca-certificates
"""], text=True)
        self.assertEqual(output.strip(), "--non-interactive install -y git-core /usr/bin/python3 curl sudo ca-certificates")

    def test_progress_only_decorates_interactive_output(self):
        # Exercise the actual progress renderer without opening the picker or installing.
        source = INSTALLER.read_text()
        render = source[source.index("progress() {"):source.index("cleanup_install() {")]
        script = render + '\nsteps=(Check); viewer_pid=; progress 0; progress 1'
        plain = "[  0%] Step 1 of 1: Check\n[100%] Installation complete\n"
        env = dict(self.env, TERM="xterm", NO_COLOR="")
        captured = subprocess.check_output(["bash", "-c", script], env=env, text=True)
        self.assertEqual(captured, plain)

        for term, no_color in (("xterm", ""), ("xterm", "1"), ("dumb", "")):
            master, slave = os.openpty()
            try:
                subprocess.run(["bash", "-c", script], check=True, stdout=slave,
                               env=dict(env, TERM=term, NO_COLOR=no_color))
                output = os.read(master, 4096).decode().replace("\r\n", "\n")
            finally:
                os.close(master)
                os.close(slave)
            if no_color or term == "dumb":
                self.assertEqual(output, plain)
            else:
                self.assertIn("\033[1;36m▶ ", output)
                self.assertIn("\033[1;32m✓ ", output)
                self.assertEqual(output.count("\033[0m"), 2)

    def test_setup_artwork_is_verified_before_use(self):
        # Compare a known-good installer icon with a modified copy in a private directory.
        images = self.sources / "docs/images"
        images.mkdir(parents=True)
        icon = images / "rtd-setup.svg"
        shutil.copy(INSTALLER.parent / "docs/images" / icon.name, icon)
        shutil.copy(INSTALLER.parent / "docs/images/runtime-data.png", images)
        source = INSTALLER.read_text()
        functions = source[source.index("setup_artwork() {"):source.index("stop_splash() {")]

        for valid in (True, False):
            if not valid:
                icon.write_text("changed")
            dest = self.sources / str(valid)
            dest.mkdir()
            # Exercise the real asset lookup without starting a GUI or using the network.
            subprocess.run(["bash", "-c", functions + """
script=$1/rtd-me.sh.cmd
artdir=$2
mktemp() { echo "$artdir"; }
prepare_theme gtk-3.0
""", "test", self.sources, dest], check=True, capture_output=True)
            self.assertEqual((dest / icon.name).is_file(), valid)

    @unittest.skipIf(os.geteuid() == 0, "exercises the user-side sudo handoff")
    def test_no_arguments_choose_before_elevation(self):
        # Cancel without running sudo, then verify the exact selection handed to the elevated worker.
        sudo = self.sources / "sudo"
        sudo.write_text('#!/bin/bash\nprintf "handoff: %s\\n" "$*"\nexit 45\n')
        sudo.chmod(0o755)
        env = dict(self.env, PATH=str(self.sources) + os.pathsep + os.environ["PATH"])

        for answer, status in (("q", 0), ("3", 45)):
            result = subprocess.run(["bash", INSTALLER], input=answer + "\n", env=env,
                                    capture_output=True, text=True, timeout=5)
            self.assertIn("Choose what to install", result.stdout)
            self.assertEqual(result.returncode, status, result.stderr)
            if answer == "q":
                self.assertNotIn("handoff:", result.stdout)
            else:
                self.assertIn("--interactive --components core,themes", result.stdout)

    @unittest.skipIf(os.geteuid() == 0, "exercises the user-side sudo handoff")
    def test_relaunch_uses_installer_not_shell_name_in_working_directory(self):
        # Put a misleading executable in the working directory to catch incorrect relaunch paths.
        home = self.sources / "user home"
        home.mkdir()
        (home / "bash").write_text("exit 99\n")
        # Inspect the exact path passed to the administrator handoff. Do not
        # execute sudo. The path must exist for the entire worker lifetime.
        sudo = self.sources / "sudo"
        sudo.write_text("""#!/bin/bash
set -e
while (( $# )) && [[ ${1##*/} != bash ]]; do shift; done
shift
test -f "$1"
cp -- "$1" captured
printf '%s\\n' "$@"
exit 45
""")
        sudo.chmod(0o755)
        env = dict(self.env, HOME=str(home), TMPDIR=str(self.sources),
                   PATH=str(self.sources) + os.pathsep + os.environ["PATH"])
        text = INSTALLER.read_text()
        commands = (
            (["bash", INSTALLER, "--auto"], ""),
            (["bash", "-c", 'source "$1" --auto', "bash", INSTALLER], ""),
            (["bash", "-c", text.rstrip("\n"), "bash", "--auto"], ""),
            (["bash", "-s", "--", "--auto"], text),
            (["bash", "-c", 'bash <(cat "$1") --auto', "bash", INSTALLER], ""),
        )

        for command, data in commands:
            with self.subTest(launch=str(command[1])):
                result = subprocess.run(command, input=data, text=True, env=env, cwd=home,
                                        capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 45, result.stdout + result.stderr)
                self.assertIn("--auto", result.stdout)
                copy = (home / "captured").read_text()
                self.assertIn("GOTO :CMDSCRIPT", copy)
                self.assertEqual(copy[copy.index("core_rev="):], text[text.index("core_rev="):])
                self.assertFalse(list(self.sources.glob("rtd-launch.*")))
                (home / "captured").unlink()

    @unittest.skipIf(os.geteuid() == 0, "tests the unprivileged desktop supervisor")
    def test_refresh_after_success_uses_restored_profile_and_is_nonfatal(self):
        # Use the restored profile for registration and preserve success if the desktop refresh fails.
        # Redirect only the supervisor's installed-tree lookup. The fake sudo
        # never starts a privileged process or writes to the real installation.
        live = self.root / "opt/rtd"
        (live / "core").mkdir(parents=True)
        launcher = self.sources / INSTALLER.name
        launcher.write_text(INSTALLER.read_text().replace("live=$root/opt/rtd", 'live="$FIXTURE"'))
        sudo = self.sources / "sudo"
        sudo.write_text("""#!/bin/bash
[[ $OUTCOME == failed ]] && exit 45
echo "$RESTORED" > "$FIXTURE/.rtd-profile"
""")
        sudo.chmod(0o755)
        (live / "core/_rtd_library").write_text("""case $1 in
--refresh-desktop) echo refresh >> "$FIXTURE/events"; exit 1 ;;
*) exit 42 ;;
esac
""")

        for mode, old, new, result, refresh in (
                ("--update", "desktop", "desktop", "ok", True),
                ("--repair", "vdi", "vdi", "ok", True),
                ("--rollback", "headless", "desktop", "ok", True),
                ("--rollback", "desktop", "headless", "ok", False),
                ("--update", "desktop", "desktop", "failed", False),
                ("--update", "desktop", "desktop", "ssh", False),
                ("--update", "desktop", "desktop", "no-display", False),
                ("--plan", "desktop", "desktop", "ok", False)):
            with self.subTest(mode=mode, result=result, profile=new):
                (live / ".rtd-profile").write_text(old)
                events = live / "events"
                events.write_text("")
                env = dict(self.env, FIXTURE=str(live), RESTORED=new, OUTCOME=result,
                           PATH=str(self.sources) + ":" + os.environ["PATH"], DISPLAY="",
                           WAYLAND_DISPLAY="" if result == "no-display" else "test-display",
                           SSH_CONNECTION="remote" if result == "ssh" else "", SSH_TTY="",
                           XDG_CURRENT_DESKTOP="GNOME", RTD_SETUP_STREAM="0")
                run = subprocess.run(["bash", launcher, mode], env=env, text=True, capture_output=True)
                self.assertEqual(run.returncode, 45 if result == "failed" else 0, run.stderr)
                self.assertEqual(events.read_text(), "refresh\n" if refresh else "")
                self.assertEqual("next login" in run.stderr, refresh)

    def test_truncated_stream_never_starts_installation(self):
        # Feed Setup an incomplete stream and verify it never reaches the installation worker.
        partial = INSTALLER.read_text().split("\n:CMDSCRIPT\n")[0]
        result = subprocess.run(["bash", "-s", "--", "--root", self.root, "--plan"],
                                input=partial, text=True, env=self.env, cwd=self.sources,
                                capture_output=True, timeout=5)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Incomplete RTD Setup download", result.stderr)
        self.assertNotIn("RTD install:", result.stdout)
        self.assertFalse(self.root.exists())

    def test_interactive_selection_and_cancellation(self):
        # Compare the selected component plan with the result of cancelling the picker.

        for choice, components in (("1", ("Core",)), ("2", ("Core", "Desktop")),
                                   ("3", ("Core", "Themes")), ("4", ("Virtualization",)),
                                   ("1,3,4", ("Core", "Themes", "Virtualization")),
                                   ("5", ("Core", "Tempate")),
                                   ("all", ("Core", "Desktop", "Themes", "Tempate", "Virtualization"))):
            output = self.setup("--interactive", "--plan", answers="invalid\n" + choice + "\n")
            self.assertIn("Please select", output)
            self.assertEqual(tuple(line.split("-")[1].split()[0] for line in output.splitlines()
                                   if line.startswith("RTD-")), components)

        self.assertIn("cancelled", self.setup("--interactive", answers="q\n"))
        self.assertIn("No selection", self.setup("--interactive", status=2))
        self.assertFalse(self.root.exists())

    def test_unattended_guest_selections(self):
        # Resolve the guest choices without a display or an input prompt.

        for profile in ("headless", "desktop", "vdi"):
            server = profile == "headless"
            handoff = "oem" if server else "template"
            parts = "core" if server else "core,desktop,themes"
            plan = self.setup("--auto", "--components", parts, "--profile", profile, "--handoff", handoff, "--plan")
            self.assertIn(f"({profile}, {handoff})", plan)
            self.assertIn("RTD-Core-Admin-Tools main", plan)
            self.assertEqual("RTD-Themes main" in plan, not server)
            self.assertEqual("RTD-Desktop-Admin-Tools main" in plan, not server)
            self.assertNotIn("Workstation", plan)

        self.setup("--auto", "--components", "core", "--handoff", "template", "--plan", status=2)
        for handoff in ("template", "workstation", "oem"):
            plan = self.setup("--auto", "--components", "core,desktop", "--profile", "vdi",
                              "--handoff", handoff, "--plan")
            self.assertIn("RTD-Desktop-Admin-Tools main", plan)
            self.assertNotIn("RTD-Themes main", plan)
        self.setup("--auto", "--components", "core", "--handoff", "oem", status=2)
        self.assertFalse(self.root.exists())

    def test_template_policies_are_distinct_from_regular_installs(self):
        desk = ("--auto", "--components", "core,desktop", "--profile", "vdi", "--handoff", "template")
        server = ("--auto", "--components", "core", "--profile", "headless")
        self.assertIn("deferred seal: 1", self.setup(*desk, "--guest-user", "alice", "--defer-seal", "--plan"))
        self.assertIn("deferred seal: 0", self.setup(*desk, "--guest-user", "alice", "--plan"))
        plan = self.setup(*server, "--handoff", "server-template", "--plan")
        self.assertIn("server-template", plan)
        self.assertNotIn("OEM delivery", plan)
        for args in ((*desk, "--defer-seal"), (*desk, "--guest-user", "root"),
                     (*desk, "--guest-user", "alice", "--first-login", "gnome"),
                     (*server, "--handoff", "oem", "--defer-seal"),
                     ("--components", "desktop", "--handoff", "server-template")):
            self.setup(*args, "--plan", status=2)
        self.assertFalse(self.root.exists())

    def test_guest_login_requires_explicit_account_and_safe_handoff(self):
        desk = ("--auto", "--components", "core,desktop", "--profile", "vdi", "--handoff", "workstation")
        server = ("--auto", "--components", "core", "--profile", "headless", "--handoff", "oem")
        account = ("--guest-user", "alice", "--guest-group", "lab")
        session = ("--first-login", "ubuntu-gnome")
        plan = self.setup(*desk, *account, *session, "--on-clone", "--plan")
        self.assertIn("Guest account: alice (group: lab, create if missing: 0)", plan)
        self.assertIn("One graphical login: ubuntu-gnome (wait for clone: 1)", plan)
        plan = self.setup(*server, *account, "--create-user", "--plan")
        self.assertIn("create if missing: 1", plan)
        self.assertNotIn("graphical login", plan)
        for args in ((*desk, *session), (*desk, *account, "--on-clone"),
                     (*server, *account, *session), (*desk, "--guest-user", "root"),
                     (*desk, "--guest-user", "x;id"), (*desk, *account, "--first-login", "../bad"),
                     (*desk, "--create-user"), (*desk, *account, "--guest-group", "root"),
                     ("--components", "desktop", *account, *session, "--plan")):
            self.setup(*args, "--plan", status=2)
        self.assertFalse(self.root.exists())

    def test_installed_guest_actions_do_not_install_twice_or_reseal_workstation(self):
        # Run against a tiny isolated library. Never grant privileges or install software.
        script = self.sources / INSTALLER.name
        script.write_text(INSTALLER.read_text().replace("(( EUID == 0 )) || return 1", ":"))
        core = self.sources / "core"
        core.mkdir()
        (core / "_rtd_library").write_text('''
_LOG_DIR=$BASE_DIR/log
library::is_ready() { :; }
oem::minimum_software() { echo minimum; }
software::ensure_capability() { echo "ensure $*"; }
rtd_oem_enable::run() { echo "prepare $*"; }
oem::guest_software() { echo "guest $RTD_FIRST_LOGIN"; }
rtd_login::stage_guest() { echo "stage $*"; }
rtd_login::guest_session() { echo "session $*"; }
rtd_login::guest_boot() { echo "boot $*"; }
rtd_login::guest_cleanup() { echo "cleanup $*"; }
''')
        photos = self.sources / "wallpaper"
        photos.mkdir()
        for name in ("Wayland.jpg", "Wayland-dark.jpg"):
            (photos / name).touch()
        manager = self.sources / "modules/oem-bundle-manager.mod/rtd-oem-bundle-manager"
        manager.parent.mkdir(parents=True)
        manager.write_text('echo picker')
        for profile, mode in (("headless", "oem"), ("desktop", "workstation"), ("vdi", "template")):
            output = subprocess.check_output(["bash", script, "--prepare-guest", profile, mode], text=True)
            self.assertEqual(output.count("minimum"), 1)
            self.assertEqual("gtk3-python" in output, profile != "headless")
            self.assertIn(f"prepare {profile} {mode}", output)
            self.assertNotIn("stage ", output)
        output = subprocess.check_output(["bash", script, "--prepare-guest", "vdi", "workstation",
                                          "alice", "lab", "0", "ubuntu-gnome", "1"], text=True)
        self.assertIn("stage alice lab 0 ubuntu-gnome 1", output)
        for action in ("boot", "session", "cleanup"):
            output = subprocess.check_output(["bash", script, "--guest-" + action, "alice"], text=True)
            self.assertEqual(output.strip(), action + " alice")
        output = subprocess.check_output(["bash", script, "--first-login-workstation"], text=True)
        self.assertEqual(output.splitlines(), ["guest 1", "picker"])

    def test_auto_and_legacy_profiles(self):
        # Compare legacy profile flags with their automatic component selections.
        output = self.setup("--auto", "--plan")
        self.assertIn("RTD-Core-Admin-Tools main", output)
        self.assertNotIn("RTD-Desktop", output)
        session = self.root / "usr/share/wayland-sessions/example.desktop"
        session.parent.mkdir(parents=True)
        session.touch()
        output = self.setup("--auto", "--plan")
        self.assertIn("RTD-Desktop-Admin-Tools main", output)
        self.assertIn("RTD-Themes main", output)
        self.assertNotIn("Workstation", output)
        self.assertNotIn("Choose", output)
        self.assertEqual(output, self.setup("--noninteractive", "--profile", "desktop", "--plan"))
        self.assertIn("vdi", self.setup("--profile", "vdi", "--plan"))

        for args in (("--auto", "--interactive"), ("--components", "unknown"),
                     ("--profile", "headless", "--components", "desktop"),
                     ("--components", "themes", "--rollback")):
            self.setup(*args, "--plan", status=2)

    def test_oem_preferences_require_explicit_selection(self):
        # Do not change desktop preferences just because desktop tools were selected.

        for options in (("--profile", "desktop"), ("--components", "all")):
            self.assertNotIn("OEM usability:", self.setup("--auto", *options, "--plan"))

        for options, answer in ((("--interactive",), "6\n"), (("--components", "tweaks"), ""),
                                (("--auto", "--oem-tweaks", "--templates"), "")):
            output = self.setup(*options, "--plan", answers=answer)
            self.assertIn("OEM usability:", output)
            self.assertIn("RTD-Desktop-Admin-Tools main", output)

        self.setup("--profile", "headless", "--oem-tweaks", "--plan", status=2)
        self.setup("--rollback", "--oem-tweaks", "--plan", status=2)

    def test_templates_are_opt_in_and_additive(self):
        # Add shared templates without replacing the other selected components.
        self.assertNotIn("RTD-Tempate-Repository", self.setup("--auto", "--plan"))
        explicit = self.setup("--components", "desktop", "--templates", "--plan")
        self.assertIn("RTD-Desktop-Admin-Tools main", explicit)
        self.assertIn("RTD-Tempate-Repository main", explicit)
        self.assertNotIn("RTD-Themes", explicit)
        choice = self.setup("--interactive", "--templates", "--plan", answers="1\n")
        self.assertNotIn("RTD-Tempate-Repository", choice)

        for profile in ("headless", "desktop", "vdi"):
            plan = self.setup("--profile", profile, "--templates", "--plan")
            self.assertIn("RTD-Tempate-Repository main", plan)
            self.assertEqual("RTD-Themes" in plan, profile != "headless")

        live = self.root / "opt/rtd"
        live.mkdir(parents=True)

        for profile, selection in (("headless", "core"), ("desktop", "core,desktop"),
                                   ("vdi", "core,themes"), ("desktop", "core,desktop,themes")):
            (live / ".rtd-profile").write_text(profile)
            (live / ".rtd-components").write_text(selection)
            added = self.setup("--auto", "--templates", "--plan")
            self.assertIn("RTD-Tempate-Repository main", added)
            self.assertEqual("RTD-Desktop-Admin-Tools" in added, "desktop" in selection)
            self.assertEqual("RTD-Themes" in added, "themes" in selection)
            (live / ".rtd-components").write_text(selection + ",templates")
            self.assertEqual(added, self.setup("--auto", "--plan"))

        self.setup("--templates", "--rollback", status=2)

    @unittest.skipIf(os.geteuid() == 0, "tests the unprivileged setup supervisor")
    def test_templates_sync_after_success_even_without_a_display(self):
        # Check the post-install template handoff in a headless session.
        live = self.root / "opt/rtd"
        (live / "core").mkdir(parents=True)
        (live / ".rtd-profile").write_text("headless")
        (live / "core/_rtd_library").write_text("""case $1 in
--sync-templates) echo "sync $EUID" ;;
*) exit 42 ;;
esac
""")
        launcher = self.sources / INSTALLER.name
        launcher.write_text(INSTALLER.read_text().replace("live=$root/opt/rtd", 'live="$FIXTURE"'))
        sudo = self.sources / "sudo"
        sudo.write_text('#!/bin/bash\nexit "$OUTCOME"\n')
        sudo.chmod(0o755)

        for outcome in (0, 45):
            env = dict(self.env, FIXTURE=str(live), OUTCOME=str(outcome), SSH_CONNECTION="remote",
                       DISPLAY="", WAYLAND_DISPLAY="", PATH=str(self.sources) + ":" + os.environ["PATH"])
            result = subprocess.run(["bash", launcher, "--auto", "--templates"], env=env,
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, outcome, result.stderr)
            self.assertEqual(result.stdout.count(f"sync {os.geteuid()}"), int(outcome == 0))

    def workstation(self, branch="main"):
        # Simulate the Workstation installer handoff.
        repo = self.sources / "RTD-Virtualization-Workstation"
        repo.mkdir()

        for name in ("packaging/prerequisites.sh", "packaging/progress.sh", "rtd_vw/__main__.py"):
            path = repo / name
            path.parent.mkdir(exist_ok=True)
            path.touch()

        (repo / "install.sh").write_text("""#!/bin/bash
set -eu
test -n "$DESTDIR"
if [[ ! -e $DESTDIR/attempt ]]; then touch "$DESTDIR/attempt"; exit 16; fi
app=$DESTDIR/opt/rtd-virtualization-workstation
menu=$DESTDIR/usr/local/share/applications
mkdir -p "$app" "$menu"
echo rtd-workstation > "$app/.rtd-files"
echo test > "$app/rtd-workstation"
chmod +x "$app/rtd-workstation"
echo test > "$menu/rtd-vw.desktop"
""")

        for args in (("init", "-q", "-b", branch), ("add", "."),
                     ("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                      "commit", "-qm", "fixture")):
            subprocess.run(["git", "-C", repo, *args], check=True)

    def test_busy_installer_or_legacy_deployment_stops_before_checkout(self):
        # Simulate both lock owners and reject a competing run before fetching sources.
        state = self.root / "var/lib/rtd"
        state.mkdir(parents=True)

        for name in ("setup.lock", "deploy.lock"):
            with self.subTest(lock=name), (state / name).open("a") as holder:
                fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)

                for mode in ("--update", "--rollback", "--repair"):
                    output = self.setup(mode, status=75)
                    self.assertIn("already running", output)
                    self.assertIn("Let the other run finish", output)
                    self.assertNotIn("Fetching ", output)
                    self.assertNotIn("Errno 11", output)

                self.assertIn("RTD-Core-Admin-Tools", self.setup("--update", "--plan"))
                self.assertFalse((self.root / "opt").exists())
                with (state / name).open() as probe, self.assertRaises(BlockingIOError):
                    fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)

        # A leftover lock file is not evidence that an installation is running.
        self.workstation()
        self.setup("--components", "workstation", status=16)
        self.assertIn("Installation complete", self.setup("--components", "workstation"))

    def test_simultaneous_updates_keep_one_download_and_release_on_exit(self):
        # Hold one checkout open, reject the competing update, then retry after cleanup.
        # Hold the first real Setup at the start of its local Git checkout.
        git = self.sources / "git"
        git.write_text("""#!/bin/bash
if [[ $1 == clone ]]; then
    echo "$$" >> "$FIXTURES/attempts"
    test ! -e /proc/$$/fd/9 || exit 92
    echo ready
    read -r answer < "$FIXTURES/gate"
fi
exec "$REAL_GIT" "$@"
""")
        git.chmod(0o755)
        self.workstation()
        gate = self.sources / "gate"
        os.mkfifo(gate)
        env = dict(self.env, PATH=f"{self.sources}:" + os.environ["PATH"],
                   FIXTURES=str(self.sources), REAL_GIT=shutil.which("git"))
        command = ["bash", INSTALLER, "--root", self.root, "--source-dir", self.sources,
                   "--components", "workstation"]
        with open(self.sources / "output", "w") as log, subprocess.Popen(
                command, env=env, stdout=log, stderr=subprocess.STDOUT) as first:
            # Opening the FIFO read/write in the test avoids blocking if the worker fails.
            with os.fdopen(os.open(gate, os.O_RDWR), "wb", buffering=0) as release:
                try:

                    for _ in range(200):
                        if (self.sources / "attempts").exists() or first.poll() is not None:
                            break
                        time.sleep(.025)

                    self.assertIsNone(first.poll())
                    self.assertTrue((self.sources / "attempts").exists())
                    output = self.setup("--update", status=75)
                    self.assertIn("already running", output)
                    self.assertNotIn("Fetching", output)
                finally:
                    release.write(b"continue\n")
                    first.wait(timeout=10)
        self.assertEqual(first.returncode, 16, (self.sources / "output").read_text())
        self.assertEqual(len((self.sources / "attempts").read_text().splitlines()), 1)
        self.assertIn("Installation complete", self.setup("--components", "workstation"))

    def test_retry_does_not_repeat_download_or_install_core(self):
        # Retry the failed step without fetching completed sources or publishing Core again.
        self.workstation()
        output = self.setup("--interactive", answers="4\nr\n")
        self.assertEqual(output.count("Fetching RTD-Virtualization-Workstation"), 1)
        self.assertEqual(output.count("Retry this step?"), 1)
        self.assertIn("[100%] Installation complete", output)
        self.assertTrue((self.root / "opt/rtd-virtualization-workstation/.rtd-files").is_file())
        self.assertFalse((self.root / "opt/rtd").exists())
        self.assertFalse(list((self.root / "opt").glob(".rtd-fetch.*")))

    def test_auto_does_not_prompt_or_retry_side_effects(self):
        # Keep the unattended path free of interactive retries after a state change.
        self.workstation("master")
        output = self.setup("--auto", "--components", "workstation", status=16)
        self.assertNotIn("Retry this step?", output)
        self.assertNotIn("Installation complete", output)
        self.assertIn("Failed: Install and verify Workstation", output)

    def test_update_retries_public_download_without_git_prompts_or_publication(self):
        # Retry only the public fetch and leave publication to the verified installer.
        git = self.sources / "git"
        git.write_text("""#!/bin/bash
[[ $GIT_TERMINAL_PROMPT == 0 && -v GIT_ASKPASS && -z $GIT_ASKPASS ]] || exit 91
[[ $1 == -c && $2 == credential.helper= && $3 == clone ]] || exit 92
echo attempted >> "$ATTEMPTS"
mkdir "${!#}" || exit 93
exit 128
""")
        git.chmod(0o755)
        attempts = self.sources / "attempts"
        result = subprocess.run(["bash", INSTALLER, "--root", self.root, "--update", "--components", "core"],
                                env=dict(self.env, PATH=f"{self.sources}:" + os.environ["PATH"],
                                         ATTEMPTS=str(attempts), GIT_ASKPASS="must-not-run"),
                                capture_output=True, text=True, timeout=15, stdin=subprocess.DEVNULL)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(attempts.read_text().splitlines(), ["attempted"] * 3)
        self.assertIn("No GitHub login is needed", result.stderr)
        self.assertFalse((self.root / "opt/rtd").exists())
        self.assertFalse(list((self.root / "opt").glob(".rtd-fetch.*")))

    def test_auto_retries_missing_source_but_stops(self):
        # Exhaust the bounded source retries without waiting for input.
        output = self.setup("--auto", status=1)
        self.assertEqual(output.count("Fetching RTD-Core-Admin-Tools"), 3)
        self.assertNotIn("Retry this step?", output)
        self.assertNotIn("Installation complete", output)
        self.assertFalse((self.root / "opt/rtd").exists())


if __name__ == "__main__":
    unittest.main()
