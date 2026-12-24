# RTD Simple Support Tool

[Back to Tool Reference](../../docs/TOOLS.md) | [Back to Modules](../README.md)

![RTD Simple Support Tool](Media_files/header-time.jpg "RTD Simple Support Tool")

## Purpose

`rtd-simple-support-tool` presents common support operations in a terminal-oriented menu, making it practical to inspect or maintain a Linux computer locally or through a remote shell without remembering each individual RTD command.

![Simple Support in Byobu with System selected in the two-pane ncurses menu](Media_files/1-main_menu.png)

## Good For

- Initial investigation of a Linux computer during a support session.
- Running common maintenance tasks through a single menu.
- Supporting a remote Debian-family or RPM-family host over SSH.

## Available Tasks

The menu exposes workflows such as:

- Listing and managing local users and groups.
- Listing and managing systemd services.
- Searching, installing, and removing native packages on Zypper and APT systems.
- Displaying system information.
- Updating installed software.
- Backing up virtual machines.
- Reporting on or cleaning package repository configuration.
- Showing public system location information.
- Checking whether a proposed password appears in a breach-data service.

The exact operations available depend on the installed RTD library and tools on the target system.

## Requirements

- Bash and the RTD `_rtd_library`.
- Byobu for reconnectable sessions. An existing tmux or Screen session is reused.
- Python 3 with the standard `curses` module for the default interface, or
  `dialog` for the classic interface. No Python packages need to be installed with pip.
- Administrator authorization for tasks that change the system.
- Network access for operations that query remote services or download packages.

## Quick Start

```bash
rtd-simple-support-tool
```

To force the Bash and Dialog interface, even when Python is available:

```bash
rtd-simple-support-tool --dialog
```

The tool checks for a usable terminal and [Python renderer](support_menu.py)
before the first menu. If the check fails, it selects Dialog for the whole
session. Both modes use the same Bash actions. A standalone copy of the Bash
script can still run without the Python file.

<details>
<summary>Preview the classic Dialog interface</summary>

![Classic Dialog menu showing the six support categories](Media_files/dialog.png)

</details>

When running a copy directly rather than an installed command:

```bash
bash /path/to/rtd-simple-support-tool
```

## Navigating over SSH

Start as your normal administrative user. Byobu starts before sudo, so after
an SSH disconnect you can sign in as the same user and run `byobu` to reattach.
With Byobu's tmux backend you can also rerun the original command, including
`--dialog` if used. The two modes have separate named sessions.

At 72 columns or wider, the curses interface shows categories on the left and their
actions on the right. Use **↑ / ↓** to move, **← / →** or **Tab** to switch
panes, and **Enter** to open the selected action. **Esc** returns to the
categories; **Q** exits. The launcher remembers the last action you opened.

Narrower terminals show one pane at a time. Use **Space** to toggle checklist
items, **Enter** to accept, and **Esc** to cancel. In reports, scroll with the
arrow keys or **Page Up / Page Down**. Press **Esc** to stop following a live log.
Dialog mode presents the same choices in successive menus with **Back** and **Exit**.
Dialog boxes use the classic 90-column by 20-row layout with 12 list rows,
shrinking to fit smaller terminals.
External full-screen monitors such as Glances keep their own controls.

| Category | Actions |
| --- | --- |
| ⚙ System | System information, performance, logs, and systemd services |
| ♟ Users & groups | Browse and create local users and groups |
| ▦ Software | Search, install and remove packages, update software, manage Ubuntu PPAs, install terminal tools, remove fonts, and upgrade the OS |
| ◇ Security | Change your password, check for breached passwords, and change the disk passphrase |
| ▣ VMs & media | Manage virtual machines and create server or desktop installation media |
| ⓘ Help | Reconnect to Byobu after an SSH interruption or read about the tool |

![Software menu with package search, updates and repository tools](Media_files/4-softw.png)

### Browsing users, groups, and services

Choose **Users & groups → Browse local users** or **Browse local groups** for
accounts on this machine. Choose **System → Manage system services** for loaded
systemd services and installed service files. The list shows runtime state
separately from boot settings.

![Service browser showing runtime and boot states, with alsa-restore.service selected](Media_files/services.png)

Use the arrow keys or **Page Up / Page Down** to scroll. **Home** takes you to
**Filter by name**. In curses, **/** opens the filter directly.
Enter part of a name in any letter case, or clear the filter
to show everything. Press **Enter** on a row to see its full name and choose an
action. The first action shows account details, group members, or service status.
**Back** returns to the list with your filter and selection preserved.

Changes require confirmation. Deleting a user keeps their home directory.

## What It Changes

The menu itself is a launcher. Reporting choices are read-only, while update, cleanup, backup, or configuration choices may install packages, modify configuration, or write backup data. Review the selected action before confirming it.

## Related Tools

- [`rtd-update-system`](../oem-system-update.mod/README.md) for direct software updates or today's update report.
- [`rtd-system-hardware-information`](../system-hardware-information.mod/README.md) for a graphical local hardware report.
- [`rtd-oem-backup-linux-config`](../system-user-backup.mod/README.md) for user data backups before rebuilding a machine.
