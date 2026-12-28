"""Run with python3 -B -m unittest discover -s tests. No network or sudo."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

INSTALLER = Path(__file__).resolve().parents[1] / "rtd-me.sh.cmd"


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.sources = Path(temp.name)
        self.root = self.sources / "isolated root"
        self.env = dict(os.environ, RTD_BOOTSTRAP_NO_GUI="1")

    def setup(self, *args, answers="", status=0):
        result = subprocess.run(["bash", INSTALLER, "--root", self.root, "--source-dir",
                                 self.sources, *args], env=self.env, input=answers,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, timeout=20)
        self.assertEqual(result.returncode, status, result.stdout)
        return result.stdout

    @unittest.skipIf(os.geteuid() == 0, "exercises the user-side sudo handoff")
    def test_no_arguments_choose_before_elevation(self):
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

    def test_interactive_selection_and_cancellation(self):
        for choice, components in (("1", ("Core",)), ("2", ("Core", "Desktop")),
                                   ("3", ("Core", "Themes")), ("4", ("Virtualization",)),
                                   ("1,3,4", ("Core", "Themes", "Virtualization")),
                                   ("all", ("Core", "Desktop", "Themes", "Virtualization"))):
            output = self.setup("--interactive", "--plan", answers="invalid\n" + choice + "\n")
            self.assertIn("Please select", output)
            self.assertEqual(tuple(line.split("-")[1].split()[0] for line in output.splitlines()
                                   if line.startswith("RTD-")), components)
        self.assertIn("cancelled", self.setup("--interactive", answers="q\n"))
        self.assertIn("No selection", self.setup("--interactive", status=2))
        self.assertFalse(self.root.exists())

    def test_auto_and_legacy_profiles(self):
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

    def workstation(self, branch="main"):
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

    def test_retry_does_not_repeat_download_or_install_core(self):
        self.workstation()
        output = self.setup("--interactive", answers="4\nr\n")
        self.assertEqual(output.count("Fetching RTD-Virtualization-Workstation"), 1)
        self.assertEqual(output.count("Retry this step?"), 1)
        self.assertIn("[100%] Installation complete", output)
        self.assertTrue((self.root / "opt/rtd-virtualization-workstation/.rtd-files").is_file())
        self.assertFalse((self.root / "opt/rtd").exists())
        self.assertFalse(list((self.root / "opt").glob(".rtd-fetch.*")))

    def test_auto_does_not_prompt_or_retry_side_effects(self):
        self.workstation("master")
        output = self.setup("--auto", "--components", "workstation", status=16)
        self.assertNotIn("Retry this step?", output)
        self.assertNotIn("Installation complete", output)
        self.assertIn("Failed: Install and verify Workstation", output)

    def test_auto_retries_missing_source_but_stops(self):
        output = self.setup("--auto", status=1)
        self.assertEqual(output.count("Fetching RTD-Core-Admin-Tools"), 3)
        self.assertNotIn("Retry this step?", output)
        self.assertNotIn("Installation complete", output)
        self.assertFalse((self.root / "opt/rtd").exists())


if __name__ == "__main__":
    unittest.main()
