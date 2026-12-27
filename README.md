# RTD Setup

**RTD (RunTime Data) Tools** are a collection of programs that help you set up, maintain and troubleshoot Linux computers. RTD Setup is the installer that puts those programs on your computer.

Many everyday jobs take several Linux commands. RTD brings those steps together in menus so you can choose what you want to do without having to remember each command. You can use graphical tools at your desk or work through a text menu when helping someone remotely.

## What can I do with RTD?

- **Find out why a disk is nearly full.** Open Simple Support to check free space, then see which folders use the most room.
- **Move to a new computer.** Use User Backup to save an encrypted copy of your files, browser profiles and desktop settings before reinstalling Linux.
- **Keep software up to date.** Use the system updater to check for and install updates from several software sources in one place.
- **Personalize your desktop.** Open Theme Studio to change the layout with **OS Look**, or choose a **Plus!** wallpaper and matching colors without moving your dock or panel.
- **Customize your terminal.** In [Theme Studio’s Terminal tab](docs/GETTING_STARTED.md#try-theme-studio), choose a palette, font and Bash or Zsh prompt. Try **Titus Rounded** or **Titus Sharp** to see Git status as you work.

After installation, look for **RTD** in your applications menu. For a first look at the terminal tools, [check your disk space with Simple Support](docs/GETTING_STARTED.md#try-simple-support).

## Which tools will I get?

Setup normally chooses for you. A **headless** computer is one you manage without a graphical desktop, usually by connecting remotely. A **virtual desktop (VDI)** is a desktop running inside a virtual machine.

| Target | Components | Access |
| --- | --- | --- |
| Headless | [Core](https://github.com/vonschutter/RTD-Core-Admin-Tools) | Commands in `/usr/local/bin`, including Simple Support, VM Tool, macOS KVM, Ventoy and User Backup |
| Desktop or VDI | Core + [Desktop](https://github.com/vonschutter/RTD-Desktop-Admin-Tools) + [Themes](https://github.com/vonschutter/RTD-Themes) | The same commands plus desktop utilities, theme files and application-menu shortcuts |

## Install

Open a terminal on the computer you want to set up. Use an account with permission to install software. In an empty folder, run these commands one at a time. Press **Q** to leave the file viewer. The `--plan` command previews what Setup will install; the final command starts the installation.

```bash
curl -fsSL https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/rtd-me.sh.cmd -o rtd-me.sh.cmd
less rtd-me.sh.cmd
bash ./rtd-me.sh.cmd --plan
bash ./rtd-me.sh.cmd
```

Setup keeps the tools in `/opt/rtd` and remembers your selection for future updates. If you're using SSH (a secure remote terminal), you can also choose the installation type yourself:

```bash
bash ./rtd-me.sh.cmd --profile headless --noninteractive
bash ./rtd-me.sh.cmd --profile desktop --noninteractive
```

Choose one command. Noninteractive installation registers tools without opening setup menus. The desktop profile downloads themes but does not apply them to every user. Core includes optional GUI frontends even on servers; only desktop and VDI profiles create shortcuts, grouped under **RTD**. See the [installation and recovery guide](docs/GETTING_STARTED.md) for image builds and platform-specific setup.

On a local desktop, Zenity shows a live checklist and progress bar. SSH and headless sessions report progress in the terminal. Closing the progress window leaves installation running.

![RTD Setup showing the completed steps and current download](docs/images/bootstrap.png)

## Upgrading an existing installation

Run `rtd-self-update`. It fetches Setup and the components for your profile from their current `main` branches. Quit and reopen running tools to load the new code. **If an older updater downloaded only Setup**, run `bash /opt/rtd/rtd-me.sh.cmd --plan`. If it is missing, does not support `--plan`, or shows fixed revision IDs instead of `main`, [download and review the current installer](#install) and run `bash ./rtd-me.sh.cmd --update`. Otherwise run `bash /opt/rtd/rtd-me.sh.cmd --update`.

A legacy clean refresh may have moved your old tree to `/opt/backup`; preserve that backup before proceeding. Reinstalling tools cannot recover missing local data. Review [recovery steps](docs/GETTING_STARTED.md#recovery).

New self-updaters fetch Setup into a temporary directory, then run its installer automatically. Use `rtd-update-system` for operating system package updates.

## More help

- [Command reference](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/TOOLS.md)
- [Simple Support over SSH](https://github.com/vonschutter/RTD-Core-Admin-Tools/tree/main/modules/simple-support-tool.mod)
- [Theme Studio guide](https://github.com/vonschutter/RTD-Themes/blob/main/modules/Theme-Studio/README.md) and [screenshot gallery](https://github.com/vonschutter/RTD-Themes/blob/main/GALLERY.md)
- [Desktop guide](https://github.com/vonschutter/RTD-Desktop-Admin-Tools/blob/main/docs/DESKTOP.md)
- [VM and template workflows](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/VIRTUAL_MACHINES.md)
- [Virtualization Workstation](https://github.com/vonschutter/RTD-Virtualization-Workstation) is a separate application. Its local macOS creation action uses the Core launcher.

The original complete source remains available at [the pre-split revision](https://github.com/vonschutter/RTD-Setup/tree/eed6875ecda46eea7534f5be710a0be24fca57cf).
