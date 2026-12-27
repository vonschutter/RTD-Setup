# RTD Setup

Install RTD administration tools on a Linux server, workstation or virtual desktop. This repository contains the installer and its guide. The installer combines the selected repositories under `/opt/rtd`. It never uses the Setup checkout as the tool payload.

| Target | Components | Access |
| --- | --- | --- |
| Headless | [Core](https://github.com/vonschutter/RTD-Core-Admin-Tools) | Commands in `/usr/local/bin`, including Simple Support, VM Tool, macOS KVM, Ventoy and User Backup |
| Desktop or VDI | Core + [Desktop](https://github.com/vonschutter/RTD-Desktop-Admin-Tools) + [Themes](https://github.com/vonschutter/RTD-Themes) | The same commands plus desktop utilities, theme files and application-menu shortcuts |

## Install

Use a normal administrative account. Download the file into a fresh directory, review it and preview the target profile before running it.

```bash
curl -fsSL https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/rtd-me.sh.cmd -o rtd-me.sh.cmd
less rtd-me.sh.cmd
bash ./rtd-me.sh.cmd --plan
bash ./rtd-me.sh.cmd
```

With no profile argument, the installer preserves a previous selection or checks for installed X11 and Wayland sessions. Over SSH you can select the target explicitly:

```bash
bash ./rtd-me.sh.cmd --profile headless --noninteractive
bash ./rtd-me.sh.cmd --profile desktop --noninteractive
```

Choose one command. Noninteractive installation registers tools without opening setup menus. The desktop profile downloads themes but does not apply them to every user. Core includes optional GUI frontends even on servers; only desktop and VDI profiles create shortcuts, grouped under **RTD**. See the [installation and recovery guide](docs/GETTING_STARTED.md) for image builds and platform-specific setup.

On a local desktop, Zenity shows a live checklist and progress bar. SSH and headless sessions report progress in the terminal. Closing the progress window leaves installation running.

![RTD Setup showing the completed steps and current download](docs/images/bootstrap.png)

## Upgrading an existing installation

Run `rtd-self-update`. **If an older updater downloaded only Setup**, run:

```bash
bash /opt/rtd/rtd-me.sh.cmd --plan
bash /opt/rtd/rtd-me.sh.cmd --update
```

If the file is absent or does not recognize `--plan`, download the current installer first. A legacy clean refresh may have moved your old tree to `/opt/backup`; preserve that backup before proceeding. Reinstalling tools cannot recover missing local data. Review [recovery steps](docs/GETTING_STARTED.md#recovery).

New self-updaters fetch Setup into a temporary directory, then run its installer automatically. Use `rtd-update-system` for operating system package updates.

## More help

- [Command reference](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/TOOLS.md)
- [Simple Support over SSH](https://github.com/vonschutter/RTD-Core-Admin-Tools/tree/main/modules/simple-support-tool.mod)
- [Plus! Theme Manager and Theme Studio](https://github.com/vonschutter/RTD-Themes)
- [Desktop guide](https://github.com/vonschutter/RTD-Desktop-Admin-Tools/blob/main/docs/DESKTOP.md)
- [VM and template workflows](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/VIRTUAL_MACHINES.md)
- [Virtualization Workstation](https://github.com/vonschutter/RTD-Virtualization-Workstation) is a separate application. Its local macOS creation action uses the Core launcher.

The original complete source remains available at [the pre-split revision](https://github.com/vonschutter/RTD-Setup/tree/eed6875ecda46eea7534f5be710a0be24fca57cf).
