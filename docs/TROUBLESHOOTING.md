# Troubleshoot RTD Power Tools

[Task guide](USE_CASES.md) · [Installation](GETTING_STARTED.md) · [Tool reference](TOOLS.md)

Start with the exact command, user, host, time and last visible message. Determine whether the job is still running. Avoid starting a second copy, especially for software updates, cloning, backups or media writes.

## Command not found

1. Type `command -v rtd-self-update` and `command -v rtd-simple-support-tool`. Start a new terminal or run `hash -r` if commands were just registered.
2. Check `ls -ld /opt/rtd /opt/rtd/core /opt/rtd/modules`. If files exist, inspect `printf '%s\n' "$PATH"` and the target of an installed command with `readlink -f "$(command -v rtd-self-update)"` after confirming the command exists.
3. If an existing updater works, use the [normal base and shortcut update](MAINTENANCE.md#update-rtd-itself). If the tree is incomplete, preserve local changes and inspect the original installation log before considering a fresh bootstrap. Internal core scripts are not expected to be separate public commands.

## No window appears or a prompt seems stuck

1. Run the command from a terminal as the intended user. Check the original terminal for a password prompt, software-source error or a second window. Do not enter a password into a command argument.
2. For remote support use `ssh -t alex@lab.example` with your own destination and start `rtd-simple-support-tool --dialog`. Widen the terminal. Use `byobu` to find an existing job after a disconnect.
3. For a graphical-only tool, sign in on the intended desktop. Do not grant unrelated X11 access or run the entire desktop as root. The bootstrap's `RTD_BOOTSTRAP_NO_GUI=1` affects its progress window, not every subsequent module.
4. If authorization is denied, verify that the account is allowed to perform that task. Do not relax system-wide permissions to work around an application error.

## An update or bundle failed

1. Distinguish the three operations: **system update** changes packages, **self-update** refreshes RTD, and **Bundle Manager** runs selected recipes.
2. Read the first failed step. Check free space, clock, DNS, access to the reported repository and whether another package manager is running. Wait for genuine locks rather than removing them.
3. Review the summary and logs. Check which packages actually installed before repeating a bundle. A desktop change may require a new login. Do not use a distribution upgrade or clean reinitialize as the first retry.
4. For a failed RTD update, check the backup and staging paths in the output. Preserve both the current tree and backup until you know which contains your local edits.

## Login shows a script or an xhost error

**Symptoms:** a Fedora SSH login prints `#!/bin/bash` and a quote script, or a terminal reports it cannot open an X display. Changing a local terminal font cannot fix a server-side login message.

1. Work **on the affected machine**. Check that `/opt/rtd/core/rtd-login-setup.sh` is the current [login helper](../core/rtd-login-setup.sh). If absent, update the base tools or copy the reviewed helper from the current checkout to the guest. Do not rerun OEM registration.
2. From the helper's directory, run `bash rtd-login-setup.sh --user` as the affected account. It backs up and replaces matching old, unconditional RTD X11 lines. Repeat for other affected users, not as root on their behalf.
3. Run `sudo bash rtd-login-setup.sh --system` once. It replaces recognized RTD generators, not the main administrator banner. Fedora uses an interactive profile hook; Debian-family systems with dynamic MOTD support use the update directory.
4. Start a **new** SSH login. Expect no script text, no headless X11 call and at most one quote. A missing or empty `/opt/rtd/config/kens_quotes.txt` means there is no quote to print. See [the repair notes](../core/README.md#repair-the-login-greeting-on-existing-guests).
5. If only icons appear as squares, select a compatible monospace Nerd Font on the **SSH client**. In RTD Virtualization Workstation use **Preferences → Appearance → Terminal font**.

## Backup or installation media failed

- **Estimate is empty:** confirm that the selected user's directories actually exist. Check the destination is mounted and writable by the expected account. Stop live writers before starting another backup.
- **Checksum differs or decryption fails:** keep the original files. Verify you selected the matching archive and checksum, check the path recorded in the checksum and test a different known-good copy. Do not reinstall until [a test restore](BACKUP_AND_MEDIA.md#test-a-restore-before-reinstalling) works.
- **USB not listed:** reconnect the intended device and refresh. Compare model and serial against `lsblk`. Stop if identification is ambiguous. A missing image on an existing Ventoy drive calls for **Add or refresh ISOs**, not **Create USB**.

## A VM is missing or still running

1. Check `virsh uri` and `virsh list --all`. A system inventory and a user's session inventory differ. The power menu excludes template names.
2. Inspect the terminal that launched the build. Check pool space, guest console and network connectivity. Wait for installation, any first-boot work and shutdown before cloning.
3. If shutdown was requested, check `virsh domstate NAME` and the guest console. A slow shutdown during updates is not proof the VM is hung. Forcing it off risks data loss. See [VM power and storage review](VIRTUAL_MACHINES.md#start-stop-and-clean-up).

## Collect information for support

1. Record `date -Is`, `cat /etc/os-release`, `bash --version` and the exact operation. Record whether it ran on the desktop, through SSH, in a guest or on a hypervisor.
2. Review recent files with `ls -lt /var/log/rtd` or `ls -lt "$HOME/.config/rtd/log"` where present. Bootstrap logs typically include the script name and date. For the package updater, inspect `/var/log/rtd/rtd-update-system.log`.
3. Extract only the relevant lines around the first failure. Redact passwords, keys, tokens, private addresses and personal data. Include what you expected, what happened, and whether a previous attempt is still running. Do not send complete archives or credential files.

[Back to tasks](USE_CASES.md)
