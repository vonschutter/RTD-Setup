# Install RTD Power Tools and check your first session

[Project home](../README.md) · [Task guide](USE_CASES.md) · [Command reference](TOOLS.md) · [Troubleshooting](TROUBLESHOOTING.md)

RTD-Setup installs a collection of commands, not a single control panel. For a first visit, install on a spare Linux machine or a disposable VM, check that the commands are registered and open **System information**. You can stop there without selecting any optional bundles.

## Before you start

1. Decide **which machine to change**. Run `hostname`, `whoami` and `cat /etc/os-release` there. In an SSH window this is the remote computer. Run the bootstrap as your normal administrative user; it requests elevation itself.
2. Check Bash with `bash --version` (4.4 or newer for the Linux library). Check free space with `df -h /opt /var "$HOME"`. Make sure the configured package repositories and GitHub are reachable. On a company network check proxy and certificate policy first.
3. Save your work. Copy important data and any local changes to `/opt/rtd` somewhere independent. A bootstrap run can replace an existing installation. If RTD is already installed and you just need updates, use [Update RTD itself](MAINTENANCE.md#update-rtd-itself) instead.
4. For a graphical workstation, open a terminal **inside the intended user's desktop**. For an SSH-only server use a terminal with a TTY. A desktop app cannot display on a text-only console just because the shell has administrator rights.

## Install on Linux

1. Create a fresh working directory and download the installer. Keep its original name: the bootstrap uses the first three characters to determine the product name and installation paths.

   ```bash
   mkdir -p "$HOME/Downloads/RTD-Setup"
   cd "$HOME/Downloads/RTD-Setup"
   curl -fL https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/rtd-me.sh.cmd -o rtd-me.sh.cmd
   ```

   With wget instead of curl: `wget -O rtd-me.sh.cmd https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/rtd-me.sh.cmd`. Stop if the download fails.

2. Review the file with `less rtd-me.sh.cmd`. It downloads the current repository and can install software and change system configuration. Running it from a Git checkout still uses the bootstrap's download path. Only continue if you trust the source.
3. Run **one** of these commands. The first uses the graphical progress window when available. Choose the second to keep bootstrap progress in the terminal. It does not make later configuration unattended.

   ```bash
   bash ./rtd-me.sh.cmd
   # Alternative for a text session:
   # RTD_BOOTSTRAP_NO_GUI=1 bash ./rtd-me.sh.cmd
   ```

4. Respond to the local administrator prompt. Follow the package, download and registration stages. An existing installation can be archived beside the old directory as a timestamped `.bakup.zip`. A first installation has nothing to back up.
5. Keep the original terminal open. The next stage can open a separate window. On a graphical machine review **Bundle Manager**; on a server review the terminal setup choices. Review defaults before accepting. Skip roles you do not want and do not select a reboot until you are ready.

![RTD System Setup with the repository installed and registration in progress](images/bootstrap.png)

*The installation and backup screenshots in this guide use the actual windows with sample data. In this example registration is still pending. A downloaded repository is not a finished installation.*

## Confirm installation

1. Open a new terminal or run `hash -r` in Bash. Check the commands and library:

   ```bash
   command -v rtd-self-update rtd-update-system rtd-simple-support-tool
   test -r /opt/rtd/core/_rtd_library && echo "RTD library found"
   ```

2. Expect paths for each command, usually under `/usr/local/bin` or `/bin`. Type `rtd-` and press **Tab** twice for completion. If a command is absent, [check registration and PATH](TROUBLESHOOTING.md#command-not-found).
3. Run `rtd-simple-support-tool`. Choose **System → System information**. Check the hostname and distribution. Press **Esc** to return and **Q** to exit the curses menu. For the classic interface run `rtd-simple-support-tool --dialog`.
4. Run `rtd-update-system --show` to see today's recorded updates. This is a report, not a request to upgrade the computer. No entries may simply mean nothing was updated today.

![Simple Support with System information selected](../modules/simple-support-tool.mod/Media_files/1-main_menu.png)

## Choose what to do next

- **New desktop:** [Install a bundle, adjust GNOME, save and undo a look](DESKTOP.md).
- **Remote machine:** [Check services, logs, users or a missing package](MAINTENANCE.md).
- **Reinstall:** [Back up, test a restore and prepare a separate USB drive](BACKUP_AND_MEDIA.md).
- **Lab:** [Build a VM template and deploy a copy](VIRTUAL_MACHINES.md).
- **Other tools or platforms:** [File utilities, VPN, security, specialist apps, Windows and macOS](MORE_TOOLS.md).

## Find help offline

Open `/opt/rtd/docs/USE_CASES.md` in a Markdown viewer, or read it with `less /opt/rtd/docs/USE_CASES.md`. The images are local. Keep the adjacent `modules` directory if you copy the documentation. From a checkout use `docs/USE_CASES.md`. For implementation details, see the [core manual](../core/README.md).
