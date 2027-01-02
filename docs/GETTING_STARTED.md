# Installation and recovery

[Installer overview](../README.md) · [Installer source](../rtd-me.sh.cmd) · [Architecture and update diagrams](ARCHITECTURE.md)

RTD Setup installs a collection of tools for common Linux tasks. Once setup is complete, open the tool for the job you want to do. You don't need to run the installer each time.

## Before you start

Use Bash 4.4 or newer on Linux. Check the target with `hostname` and `cat /etc/os-release`. Allow free space for staged repositories, the assembled files and the existing installation. The live installer requests sudo, installs missing prerequisites via APT, DNF, YUM or Zypper, and uses Git and Python 3.8+ to verify and register the checkout. Check connectivity to your distribution repositories and GitHub. Start from a saved copy; do not pipe an unreviewed download into a root shell.

## Desktop theme prerequisites

Setup checks GTK 3 for its own optional picker. When you select Themes, its installer tries local archive readers before requesting another one and retrying. It stages 40 icon variants, 87 RTD backgrounds and 846 categorized wallpapers rendered from local masters before Core activates the installation. Allow room for the previous tree as well as the new checkout and extracted artwork. To repair an older tools-only install, run the current installer with `--repair` and the existing profile.

All live Linux installations that include Theme Studio Plus! check Python 3.10+, GTK 4, Libadwaita, SVG loading, Bubblewrap, font tools, Sass, GLib compilers and XML tools. On a GNOME host, the Themes installer also prepares User Themes, Dash to Panel and Dash to Dock. It checks existing copies, tries distribution packages, then requests a version-matched release from extensions.gnome.org if needed. No GNOME desktop is installed on other desktops. Headless, Desktop Admin without Themes, plan-only and isolated test installs skip host provisioning. A test root still needs a local archive reader.

## Install on Linux

Run `bash rtd-me.sh.cmd` to choose components. On a local desktop, select the cards you want and click **Install**. In the terminal, enter numbers separated by commas, press Enter to accept the suggested selection, or type `q` to cancel. Selection happens before Setup requests administrator access.

The GTK installer starts full screen. Press **Esc** to switch to a window, for example to answer a terminal password prompt. **F11** or the button in the upper right toggles full screen. Switching views keeps your selections and does not interrupt an installation or dismiss a retry prompt. On small displays, scroll the center panel to see all the choices.

![Full-screen RTD component picker](images/components.png)

1. **Core Admin** provides the system tools and shared library. Choose it alone for a terminal-only installation.
2. **Desktop Admin** adds graphical utilities and includes Core.
3. **Theme Studio Plus!** adds the theme application and assets and includes Core. You don't need the rest of Desktop Admin.
4. **Virtualization Workstation** installs separately. Choose it alone to leave your current RTD tools untouched, or include it with any combination above.
5. **Document Templates** adds the shared template collection and includes Core. It does not require Desktop Admin or Theme Studio Plus!
6. **OEM usability tweaks** includes Desktop Admin and Core. This is a separate opt-in, not part of `all`.

**Changing the RTD selection replaces the managed set.** For example, switching from the full desktop to Core and Theme Studio Plus! removes the managed Desktop Admin files and shortcuts. Normal updates and repairs remember the new selection. Unchecking Workstation does not uninstall it.

The GTK window highlights the active step, checks off finished steps and shows live command output. The percentage counts completed steps, not downloaded bytes. **Hide** leaves the worker running in the terminal. Zenity is a fallback when the GTK bindings are unavailable. SSH and headless sessions use text. To force the terminal, run `RTD_BOOTSTRAP_NO_GUI=1 bash rtd-me.sh.cmd`.

![RTD Setup checklist, progress bar and installation log](images/bootstrap.png)

### Automation and previews

Use `--auto` to accept the saved RTD selection or the detected profile. Workstation, Document Templates and OEM usability tweaks are opt-in. You may still need to authenticate with the operating system. For example:

```bash
# Preview without installing anything
bash rtd-me.sh.cmd --auto --components desktop,themes --plan
# Install Core and Theme Studio Plus!, without Desktop Admin
bash rtd-me.sh.cmd --auto --components themes
# Add templates to the saved selection or the default profile
bash rtd-me.sh.cmd --auto --templates
# Install all five software components without changing personal preferences
bash rtd-me.sh.cmd --auto --components all
```

| Option | Effect |
| --- | --- |
| `--auto` | No Setup or OEM questions. Retry failed downloads up to twice, then return an error. |
| `--components LIST` | Comma-separated `core`, `desktop`, `themes`, `workstation`, `templates`, `tweaks`, or `all`. An explicit list skips the picker. |
| `--oem-tweaks` | Add Desktop Admin and the GNOME usability option to the requested or saved selection. |
| `--templates` | Add Document Templates to the requested or saved selection (otherwise the profile defaults). With `--interactive`, preselect the card. |
| `--interactive` | Request the picker and retry prompts with other options such as `--root`. Use `--interactive --plan` for a terminal preview. |
| `--plan` | Print the proposed installation without requesting privileges or fetching components. |
| `--profile auto` | Preserve the saved profile or detect an installed desktop. The terminal environment alone does not determine the profile. |
| `--profile headless` | Core only, no graphical session or desktop packages needed for installation. |
| `--profile desktop` or `--profile vdi` | Include both tool repositories and Themes. Use an explicit profile in guests and chroots. |
| `--noninteractive` | Skip interactive setup, suitable for provisioning and SSH. |
| `--handoff tools-only` | Noninteractive tools only. Use this when an external builder owns guest verification and shutdown. |
| `--handoff workstation` | Desktop or VDI only. Prepare the guest; Setup can stage one authorized graphical login, without factory resealing or console autologin. |
| `--handoff oem` | Set up login greetings; on desktops also schedule OEM setup. |
| `--handoff template` | Desktop delivery only. Stage OEM sealing for a new owner. Never apply this to an existing personal machine. |
| `--defer-seal` | Workstation waits until its approved jobs finish, runs `--seal-guest` inside the marked guest, checks the receipt and requests shutdown. |
| `--handoff server-template` | Core VM Tool only. Finish first boot, keep the server account and power off once. |
| `--update` | Fetch the current `main` branch of each selected component without replaying first-login workflows. |
| `--repair` | Replace modified managed files after you have saved your changes. |
| `--rollback` | Restore the previous installation and registrations without fetching new repositories. |
| `--source-dir PATH` | Use selected sibling repositories RTD-Core-Admin-Tools, RTD-Desktop-Admin-Tools, RTD-Themes and RTD-Tempate-Repository at their local `main` tips. For Workstation use RTD-Virtualization-Workstation or RTD Virtualization Workstation. |
| `--root PATH` | Test in a private filesystem root with its own opt, usr and var directories, no sudo, package installation or OEM actions. Not a relocatable boot image. |

The picker installs tools only. To open the original additional configuration menus, run `bash rtd-me.sh.cmd --profile desktop` or `--profile headless` from a terminal. VM and OEM handoffs use explicit profiles and component lists.

### Unattended Linux guests

Core generates the late command for preseed, Kickstart and Ubuntu autoinstall. SUSE stages it for first boot, when DNS is available. The target downloads Setup from `main` with curl or wget before running it as root. The equivalent commands after downloading are:

```bash
bash rtd-me.sh.cmd --auto --components core --profile headless --handoff oem
bash rtd-me.sh.cmd --auto --components core,desktop --profile desktop --handoff workstation --guest-user alice
bash rtd-me.sh.cmd --auto --components core,desktop --profile vdi --handoff template --guest-user builder
```

**Guest accounts:** use `--guest-user NAME` to reuse an installer-created account. Optional `--guest-group GROUP` adds membership without removing existing groups. If cloud-init has not finished, the installed Bash library completes the request at boot. Only use `--create-user` when the OS installer is not creating the account. It creates a missing user with a home, Bash and a locked password; arrange credentials separately. Setup never resets existing passwords or SSH keys.

**Normal machines:** keep the configured account and boot normally. Only an explicit `--first-login PRESET` requests a one-time automatic graphical login and privileged Software Bundles. Keep the console private if you opt in. Server installs do not use this option. Server templates shut down without resealing.

**VDI and automatic desktop ISOs:** use the named temporary build account. On supported systems Core prepares the native new-user wizard, frees UID 1000 and locks the builder before delivery. The next boot is for the new owner. The standalone service powers off; Workstation owns shutdown for deferred builds. Check `/var/lib/rtd/vm-template/status.json` and `/var/log/rtd` on error. An unsupported or unconfirmed seal is not a ready image. The older `--on-clone` login option does not seal a template.

Guest handoffs install **Base command-line tools** before writing the readiness marker. A desktop also gets the Wayland wallpaper pair. On first owner login, the installed Setup applies the wallpaper as the user and checks software as administrator. On GNOME it prepares Dash to Panel and Caffeine without enabling competing docks. Under **OEM setup → GNOME extensions**, Apps Menu, Tiling Shell, top bar icons and Dash to Dock (except on Ubuntu or where Ubuntu Dock is present) start checked. Uncheck any you do not want before reviewing and applying. Installed extensions are reused. **Undo extensions** restores the previous settings for this user without removing shared extension files. Sign out and back in if newly installed extensions are not yet visible. Software Bundles opens **Add software** directly. Select Theme Studio Plus! and Virtualization Workstation under **RTD Software** alongside other applications, then review the combined selection.

**OEM configuration** also starts with all three system actions checked. Review includes both OEM groups. Uncheck any item you want to skip, especially **Remove non-Western fonts** if you need that language support. System actions apply to all users and are outside GNOME undo. Unattended recipe defaults are unchanged.

To review **Base command-line tools**, open **OEM Software Bundles → Administration**, or preview it on a server with `rtd-software plan-bundle ADM:_Base_CLI`. To install just this bundle use `sudo rtd-software install-bundle ADM:_Base_CLI`. It includes btop, Vim, 7-Zip, zip, archive readers, SSH and file transfer tools. Installing Core alone does not run the desktop software bundle selection.

### OEM usability tweaks

Choose the card, enter option **6** in the terminal, or run:

```bash
bash rtd-me.sh.cmd --auto --oem-tweaks --plan
bash rtd-me.sh.cmd --auto --oem-tweaks
```

On GNOME desktops, Setup checks the GMenu 3 introspection library used by ArcMenu and Apps Menu even if you leave this card unchecked. After installing a missing library or extension, sign out and back in so GNOME Shell can see it.

With the option selected, Setup reuses Ubuntu Dock or Dash to Dock. It avoids stacking another dock on an enabled panel. The settings include adaptive mouse acceleration, week numbers, standard window buttons, right-click resizing, normal volume limits and workspaces on all monitors. Bash or Zsh shows a message of the day and an RTD quote before the first interactive prompt. No Starship preset, terminal color or font is selected.

Settings run as the signed-in user, or at first GNOME sign-in for a guest image. They run once per account so updates preserve subsequent choices. Deselecting the card removes the login action, not personal changes. Use **OEM Tweaks** to change individual settings, including the greeting. Use **Theme Studio Plus! → Terminal** for deliberate terminal styling.

### Document Templates

Select **Document Templates** or run `bash rtd-me.sh.cmd --auto --templates` to add the collection. Use `--components templates` only if you want **Core and Templates instead of the current selection**. For a full desktop without Workstation, use `--components desktop,themes,templates`. The similarly named `--handoff template` prepares VM images; it does not select documents.

Setup installs the [repository’s Templates folder](https://github.com/vonschutter/RTD-Tempate-Repository/tree/main/Templates) once under `/opt/rtd/templates`. Open **Templates → RTD** in your file manager, or use **New Document** if your file manager supports it. Make your own copy to edit; updates replace the managed originals.

Setup creates the link for the invoking user, and an XDG desktop login action does the same for other accounts. RTD reads `XDG_TEMPLATES_DIR` from the account’s `user-dirs.dirs` in the XDG configuration directory, normally `~/.config`. It defaults to `~/Templates` if no location is set and respects a disabled folder pointing to home. If you already have an item named `RTD`, the link uses `RTD Templates` instead. Neither name is overwritten.

If you change your Templates location, sign in again or run `bash /opt/rtd/core/_rtd_library --sync-templates` **without sudo**. This also cleans up RTD’s own link after deselection. A test installation using `--root` never writes to the caller’s home.

### Workstation installation

Setup fetches [Virtualization Workstation](https://github.com/vonschutter/RTD-Virtualization-Workstation) only when selected. It prefers `main`; the separate upstream currently publishes only `master` as its default branch. Setup verifies the branch and runs the project's installer, which manages its own prerequisites, desktop entry and receipt at `/opt/rtd-virtualization-workstation/.rtd-files`. To update just that application, use `bash rtd-me.sh.cmd --auto --components workstation`. RTD self-update and rollback cover the RTD tools, not Workstation or system packages.

## Confirm installation

```bash
cat /opt/rtd/.rtd-profile
command -v rtd-self-update rtd-simple-support-tool
test -r /opt/rtd/core/_rtd_library
rtd-simple-support-tool --help
```

Check the component IDs and registrations in `/opt/rtd/.rtd-install.json`. Read the installed handbook at `/opt/rtd/docs/USE_CASES.md`. To change the installed profile, run the current installer with an explicit profile and `--update`.

Desktop users can find the graphical shortcuts together under **RTD** in the application menu or GNOME overview. Setup automatically refreshes the local desktop after installing, updating, repairing or rolling back. On GNOME the RTD folder can briefly disappear and return while its icons refresh. After an SSH update, run `bash /opt/rtd/core/_rtd_library --refresh-desktop` in the desktop session without sudo, or wait for the next login. GNOME-specific entries appear only in suitable sessions.

<a id="verify-theme-studio-after-installation"></a>

## Verify Theme Studio Plus! after installation

1. Close and reopen **Settings → Appearance → Background**. The GNOME gallery should include the RTD images without using **Add Picture**. Themes includes 87 original backgrounds plus 846 pictures sized for the display. The first upgrade downloads the master library. Later updates reuse matching files. To fit a different display offline, reapply a selection in Theme Studio. Select a thumbnail only if you want to change your background.

![GNOME Appearance showing RTD wallpapers on an openSUSE Tumbleweed guest](images/gnome-backgrounds.png)

2. Open **Extensions** or run `gnome-extensions list`. Look for **User Themes**, **Dash to Panel** and **Dash to Dock**. If GNOME was running during installation, sign out and back in once. It is normal for the switches to be off. Studio activates the panel or dock for the chosen look, not both.

![GNOME Extensions after installation with all three system extensions available and disabled](images/gnome-extensions.png)

3. Open **RTD → Theme Studio Plus!** without sudo. For a read-only dependency check on either installation, run:

```bash
python3 -I -B /opt/rtd/themes/modules/Theme-Studio/install_support.py --check
```

4. If an extension could not be fetched, reconnect to the network. Retry with `rtd-theme-studio --setup-dependencies` or select your look in Studio to retry for just your account. RTD never installs an incompatible Shell release or forces a layout. Per-user extensions can take priority over system installations.
5. Check the installed icon list in `/opt/rtd/themes/assets/receipt.json` and the links under `/usr/share/icons`. If wallpapers are absent, check `/usr/share/backgrounds/RTD`, `/usr/share/backgrounds/RTD Collections` and `/usr/share/gnome-background-properties/rtd-themes.xml`. Older installations may already list some photos in `oem-backgrounds.xml`. Run `rtd-self-update` for current managed installations; avoid editing generated files. For standalone Themes installations, use [the standalone installer](https://github.com/vonschutter/RTD-Themes#install-rtd-themes).

<a id="try-theme-studio"></a>

## Try Theme Studio Plus!

On a **desktop or VDI** installation, open **RTD → Theme Studio Plus!** or run `rtd-theme-studio` as your desktop user. The installer does not apply a theme for you.

- For a different desktop layout, open **OS Look**. To keep the layout and change the wallpaper and colors, open **Plus!**.
- For a segmented prompt, open **Terminal**, select your terminal and shell, then choose **Starship · Titus Rounded** or **Starship · Titus Sharp**. Click **Apply terminal theme** and open a new terminal window. **Undo terminal change** reverses the last terminal change independently of the desktop.

If the prompts are missing, close Studio and run `rtd-self-update`. Check for both IDs with `rtd-theme-studio list terminal --search titus`, then reopen Studio. See [the prompts in Bash](https://github.com/vonschutter/RTD-Themes/blob/main/doc/GALLERY.md#titus-prompts) or [troubleshoot fonts and shell settings](https://github.com/vonschutter/RTD-Themes/blob/main/doc/README.md#terminal-troubleshooting).

## Try Simple Support

You can check how much storage space is left without changing or deleting any files. This works at your computer or over a remote SSH connection.

1. Open a terminal and run `rtd-simple-support-tool`. Enter your administrator password if prompted.
2. Use the arrow keys and **Enter** to choose **System → System information → Storage utilization**.
3. Find the row with `/` in the **Mounted on** column. That's where Linux is installed. **Avail** shows how much space is left, and **Use%** shows how much is already in use.
4. Press **Enter** to return. If space is low, choose **Home directory usage** to see how much space each user's files occupy.

## Recovery

- **Another RTD installation is running (exit 75):** Leave the first installation running and check its result in the original window or `/var/log/rtd/setup.log`. If it completes with the components you wanted, you are done. Otherwise retry once it finishes. Do not remove lock files: their presence alone does not mean Setup is busy.

- **`bash: /home/…/bash: No such file or directory`:** an older Setup mistook the shell name for the installer when launched without a filename. Close that window, [download the current installer](../README.md#install) and run `bash ./rtd-me.sh.cmd` from the directory where you saved it. You do not need to copy Bash into your home directory.
- **GitHub download failed:** The self-updater and Setup retry public downloads up to three times without asking for GitHub credentials. A failed component download retries only that component, not earlier steps. If an older updater asks for a username, cancel with **Ctrl+C** and run the current Setup installer with `--update`. Check network and repository access if the error persists.
- **Failed step:** read the last log lines, fix the problem and click **Retry step** or type `r` in the terminal. Setup keeps your choices and completed steps. **Stop** returns an error. For unattended runs, check `/var/log/rtd/setup.log` and rerun the command. If only Workstation installation failed after RTD was verified, retry just Workstation.
- **Old in-place updater:** it may report missing registration code even though it copied the new installer. Run the two migration commands in the [overview](../README.md#upgrading-an-existing-installation). Confirm the profile and retain your previous backup.
- **Old clean refresh:** the old files may be in a dated folder or ZIP under `/opt/backup`. Check this before proceeding. Save the original, install the new tools and restore only the settings, application data and other local files you need. Do not copy old executable trees over the split release.
- **Failed download:** check repository access, available disk space and DNS. Setup fetches every selected component before activating RTD. A failed transfer does not replace your current tools.
- **Failed activation:** rerun the installer to recover an interrupted file transaction. Review any reported local edits or command-name conflicts. An unrelated executable must not be overwritten. Use `rtd-self-update --rollback` or a saved installer with `--rollback` for a previous split update. The previous tree is retained at `/opt/.rtd-previous` until the next successful installation. Back up newer local data before rollback. Packages, accounts and OEM configuration are outside file rollback.
- **Old ISO or template:** a fixed late command that clones the former monolith cannot discover the new source layout on its own. Regenerate media using a migrated builder. For installed guests, run the installer in the guest; do not modify an active template's backing disk.

## Platform and image builders

Run the same file with CMD on Windows. The installer downloads the graphical splash from Desktop, which resolves the PowerShell worker and banner from Core. The macOS Bash path uses Desktop's native setup and wallpapers; it is separate from the Linux macOS KVM tool. Linux VM/ISO builds retain their own guest profiles regardless of the host. See [the release contract](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/DEPLOYMENT.md) before publishing new releases or rebuilding media.


## Test local changes before publishing

The [test-rtd helper](../tests/test-rtd) runs a desktop installation using your working copies of Core, Desktop Admin and Themes. Unlike `--source-dir` alone, it includes uncommitted edits and new, non-ignored files by creating temporary single-commit bundles on `main`. Review those files before deploying, especially to another machine.

Keep all four checkouts under `~/GIT` with their original repository names. From `~/GIT/RTD-Setup`, try an isolated installation first:

```bash
./tests/test-rtd --local --root "$HOME/.cache/rtd-test-root"
```

Inspect the result in `~/.cache/rtd-test-root/opt/rtd`. To update the **live** installation in `/opt/rtd`, use `./tests/test-rtd --local` on this computer or `./tests/test-rtd --remote user@host` over SSH. The helper uses Git, rsync and ShellCheck; remote deployment also uses SSH, SCP and Ansible.

## Publishing changes

Push tested changes directly to `main` in the affected repository. The installer and `rtd-self-update` follow `main` for Core, Desktop, Themes and Templates, so publishing a component does not require an installer edit or tag. Publish compatible component changes before an installer change that needs them.

`--plan` shows the branches without contacting GitHub. The update log and `/opt/rtd/.rtd-install.json` record the exact commits fetched. These records do not constrain the next update. Use `rtd-self-update --rollback` to restore the previous local installation without fetching anything.
