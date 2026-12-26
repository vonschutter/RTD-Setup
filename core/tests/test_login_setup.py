"""Exercise login repairs using a disposable root and no live user files."""

import os
from pathlib import Path
import pty
import subprocess
import tempfile
import unittest

from test_oem_themes import library_function


CORE = Path(__file__).resolve().parents[1]
HELPER = CORE / "rtd-login-setup.sh"
QUOTES = "/opt/rtd/config/kens_quotes.txt"


class LoginSetupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = dict(os.environ, HOME=temp.name, PATH=f"{temp.name}:/usr/bin:/bin")
        self.env.pop("RTD_GREETING_SHOWN", None)
        self.env.pop("BASH_ENV", None)
        self.quotes = self.root / QUOTES[1:]
        self.quotes.parent.mkdir(parents=True)
        self.quotes.write_text("\nKen says: test\n\n")
        self.motd = self.root / "etc/motd.d"
        self.motd.mkdir(parents=True)

    def install(self, family):
        subprocess.run(["bash", "-c",
            'source "$1"; rtd_login::install_motd "$HOME" "$2" "$3"',
            "fixture", str(HELPER), QUOTES, family],
            env=self.env, check=True, capture_output=True, text=True)
        path = self.root / ("etc/update-motd.d/55-rtd-wisdom" if family == "debian"
                            else "etc/profile.d/55-rtd-wisdom.sh")
        subprocess.run(["sh", "-n", str(path)], check=True)
        return path.read_text().replace(QUOTES, str(self.quotes))

    def interactive(self, code):
        master, slave = pty.openpty()
        try:
            proc = subprocess.run(["bash", "--norc", "--noprofile", "-ic", code],
                                  env=self.env, stdout=slave, stderr=subprocess.PIPE,
                                  stdin=subprocess.DEVNULL, timeout=5)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            # A sentinel avoids blocking when a silent login is expected.
            os.write(slave, b"END\n")
            return os.read(master, 8192).decode().replace("\r", "").split("END")[0]
        finally:
            os.close(slave)
            os.close(master)

    def test_fedora_migrates_generated_files_only_and_is_quiet_for_commands(self):
        old = self.motd / "55-rtd-wisdom"
        old.write_text('#!/bin/bash\n# Displays a random quote from the specified file.\n\n'
                       f'readonly QuoteFile="{QUOTES}"\n')
        fetch = self.motd / "50-rtd-neofetch"
        fetch.write_text("#!/bin/bash\nneofetch\n")
        banner = self.motd / "10-admin"
        banner.write_text("Welcome\n")
        (self.root / "etc/update-motd.d").mkdir()
        body = self.install("fedora")
        self.assertEqual(body, self.install("fedora"))
        self.assertFalse(old.exists())
        self.assertFalse(fetch.exists())
        self.assertEqual(banner.read_text(), "Welcome\n")
        self.assertFalse((self.root / "etc/motd").exists())
        self.assertEqual(self.interactive(body + body).count("Ken says: test"), 1)
        quiet = subprocess.run(["bash", "-c", body], capture_output=True, env=self.env)
        self.assertEqual((quiet.stdout, quiet.stderr), (b"", b""))
        (self.root / ".hushlogin").touch()
        self.assertEqual(self.interactive(body), "")

    def test_non_rtd_content_and_symlinks_are_untouched(self):
        user = self.motd / "55-rtd-wisdom"
        user.write_text("Custom greeting")
        link = self.motd / "50-rtd-neofetch"
        link.symlink_to(user)
        self.install("suse")
        self.assertTrue(link.is_symlink())
        self.assertEqual(user.read_text(), "Custom greeting")

    def test_debian_runs_quote_generator_without_evaluating_data(self):
        (self.root / "etc/update-motd.d").mkdir()
        self.quotes.write_text("\n$(echo untrusted)\n\n")
        body = self.install("debian")
        self.assertTrue(os.access(self.root / "etc/update-motd.d/55-rtd-wisdom", os.X_OK))
        self.assertEqual(subprocess.check_output(["sh", "-c", body], text=True),
                         "$(echo untrusted)\n")
        self.assertFalse((self.root / "etc/profile.d/55-rtd-wisdom.sh").exists())

    def test_xhost_repair_and_new_installs_are_idempotent(self):
        rc = self.root / ".bashrc"
        old = "echo kept\nxhost local:root >/dev/null\nxhost local:root\n"
        rc.write_text(old)
        for _ in range(2):
            subprocess.run(["bash", str(HELPER), "--user"], env=self.env,
                           check=True, capture_output=True)
        backups = list(self.root.glob(".bashrc.before-rtd.*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), old)
        original = rc.read_text()
        self.assertEqual(original.count("RTD local X11"), 1)
        self.assertIn("echo kept", original)
        rc.unlink()
        for _ in range(2):
            subprocess.run(["bash", "-c", library_function("system::configure_local_xhost")
                            + '\nsystem::configure_local_xhost "$(id -un)"'],
                           env=dict(self.env, _OEM_DIR=str(CORE.parent)), check=True)
        self.assertEqual(rc.read_text().count("RTD local X11"), 1)
        for display, ssh, expected in (("", "", ""), (":0", "remote", ""),
                                       ("localhost:10.0", "remote", ""), (":1", "", "+SI:localuser:root")):
            proc = subprocess.run(["bash", "-c",
                'xhost() { echo "$*" >&2; }; source "$HOME/.bashrc"'],
                env=dict(self.env, DISPLAY=display, SSH_CONNECTION=ssh),
                check=True, capture_output=True, text=True)
            self.assertEqual(proc.stderr.strip(), expected)


if __name__ == "__main__":
    unittest.main()
