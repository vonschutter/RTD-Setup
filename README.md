# RTD Setup

**RTD (RunTime Data) Tools** are a collection of programs that help you set up, maintain and troubleshoot Linux computers. RTD Setup is the installer that puts those programs on your computer.

Many everyday jobs take several Linux commands. RTD brings those steps together in menus so you can choose what you want to do without having to remember each command. You can use graphical tools at your desk or work through a text menu when helping someone remotely.

## What can I do with RTD?

- **Find out why a disk is nearly full.** Open Simple Support to check free space, then see which folders use the most room.
- **Move to a new computer.** Use User Backup to save an encrypted copy of your files, browser profiles and desktop settings before reinstalling Linux.
- **Keep software up to date.** Use the system updater to check for and install updates from several software sources in one place.
- **Personalize your desktop.** Open Theme Studio Plus! to change the layout with **OS Look**, or choose a **Plus!** wallpaper and matching colors without moving your dock or panel.
- **Customize your terminal.** In [the Terminal tab in Theme Studio Plus!](docs/GETTING_STARTED.md#try-theme-studio), choose a palette, font and Bash or Zsh prompt. Try **Titus Rounded** or **Titus Sharp** to see Git status as you work.

After installation, look for **RTD** in your applications menu. For a first look at the terminal tools, [check your disk space with Simple Support](docs/GETTING_STARTED.md#try-simple-support).

## How Setup works

```mermaid
flowchart LR
    Choose["Choose tools"] --> Prepare["Check requirements and fetch sources"]
    Prepare --> Plans["Optional Desktop, Themes and document templates"]
    Prepare -->|Core only| Core["Core: stage, activate and register"]
    Plans --> Core
    Prepare -->|Optional| VM["Workstation: separate installer"]
    Core --> Verify["Verify receipt and saved selection"]
```

See the [architecture diagrams](docs/ARCHITECTURE.md) for component selection, update recovery and Theme Studio Plus! provisioning. To check a desktop installation, [verify the extensions and wallpapers](docs/GETTING_STARTED.md#verify-theme-studio-after-installation).

## Which tools will I get?

On Linux, run Setup without options to choose your tools. It suggests a starting selection based on your previous installation or the type of computer. A **headless** computer is one you manage without a graphical desktop, usually by connecting remotely. A **virtual desktop (VDI)** is a desktop running inside a virtual machine.

| Target | Suggested components | Access |
| --- | --- | --- |
| Headless | [Core](https://github.com/vonschutter/RTD-Core-Admin-Tools) | Commands in `/usr/local/bin`, including Simple Support, VM Tool, macOS KVM, Ventoy and User Backup |
| Desktop or VDI | Core + [Desktop](https://github.com/vonschutter/RTD-Desktop-Admin-Tools) + [Themes](https://github.com/vonschutter/RTD-Themes) | The same commands plus desktop utilities, theme files and application-menu shortcuts |

You can select **Desktop Admin**, **Theme Studio Plus!** and **Document Templates** separately. Each includes **Core Admin**. **Virtualization Workstation** is optional and can also be installed on its own.

**OEM usability tweaks** is optional. On GNOME it sets familiar window controls, adds a dock if needed and shows a message of the day in new interactive shells. It leaves the terminal colors, font and prompt alone. [What changes and when](docs/GETTING_STARTED.md#oem-usability-tweaks).

**Document Templates** adds a shared [collection of project plans, calculators, diagrams and other starting points](https://github.com/vonschutter/RTD-Tempate-Repository) to your file manager’s Templates folder. Everyone uses the same originals; your own templates stay in place. See [how the link works](docs/GETTING_STARTED.md#document-templates).

![RTD Setup component picker](docs/images/components.png)

## Install

Open a terminal on the computer you want to set up. Use an account with permission to install software. In an empty folder, run these commands one at a time. Press **Q** to leave the file viewer. The `--plan` command previews what Setup will install; the final command starts the installation.

```bash
curl -fsSL https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/rtd-me.sh.cmd -o rtd-me.sh.cmd
less rtd-me.sh.cmd
bash ./rtd-me.sh.cmd --plan
bash ./rtd-me.sh.cmd
```

The GTK installer opens full screen with a centered selection panel. Press **Esc** to switch to a window without losing your choices, or **F11** to toggle full screen. Click the components you want, then **Install**. Over SSH, enter numbers separated by commas, press Enter to accept the suggestion, or type `q` to cancel.

To skip Setup questions, choose one of these commands:

```bash
# Keep the saved selection or use this computer's defaults
bash ./rtd-me.sh.cmd --auto
# Add Document Templates without removing other selected RTD tools
bash ./rtd-me.sh.cmd --auto --templates
# Add GNOME usability defaults and a greeting to the saved selection
bash ./rtd-me.sh.cmd --auto --oem-tweaks
# Select all five software components, without opting in to personal settings
bash ./rtd-me.sh.cmd --auto --components all
```

Setup keeps the RTD tools in `/opt/rtd` and remembers your selection for future updates. Workstation uses its own installer and update cycle. The existing unattended profile commands still work:

```bash
bash ./rtd-me.sh.cmd --profile headless --noninteractive
bash ./rtd-me.sh.cmd --profile desktop --noninteractive
```

Choose one command. Noninteractive installation registers tools without opening setup menus. When selected, the Themes installer prepares Studio, installs the icon packs, registers wallpapers and prepares compatible GNOME extensions without applying them to every user. Core includes optional GUI frontends even on servers; only desktop and VDI profiles create shortcuts, grouped under **RTD**. See the [installation and recovery guide](docs/GETTING_STARTED.md) for image builds and platform-specific setup.

The desktop window shows the current step, overall progress and a live log. **Hide** leaves installation running. If a step fails, correct the problem and select **Retry step** to continue where you left off. The terminal offers the same retry without requiring a desktop.

![RTD Setup showing the completed steps and current download](docs/images/bootstrap.png)

## Upgrading an existing installation

Run `rtd-self-update`. It fetches Setup and the components for your profile from their current `main` branches. Quit and reopen running tools to load the new code. **If an older updater downloaded only Setup**, run `bash /opt/rtd/rtd-me.sh.cmd --plan`. If it is missing, does not support `--plan`, or shows fixed revision IDs instead of `main`, [download and review the current installer](#install) and run `bash ./rtd-me.sh.cmd --update`. Otherwise run `bash /opt/rtd/rtd-me.sh.cmd --update`.

A legacy clean refresh may have moved your old tree to `/opt/backup`; preserve that backup before proceeding. Reinstalling tools cannot recover missing local data. Review [recovery steps](docs/GETTING_STARTED.md#recovery).

New self-updaters fetch Setup into a temporary directory, then run its installer automatically. Use `rtd-update-system` for operating system package updates.

## More help

- [Command reference](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/TOOLS.md)
- [Simple Support over SSH](https://github.com/vonschutter/RTD-Core-Admin-Tools/tree/main/modules/simple-support-tool.mod)
- [Theme Studio Plus! guide](https://github.com/vonschutter/RTD-Themes/blob/main/modules/Theme-Studio/README.md) and [screenshot gallery](https://github.com/vonschutter/RTD-Themes/blob/main/doc/GALLERY.md)
- [Desktop guide](https://github.com/vonschutter/RTD-Desktop-Admin-Tools/blob/main/docs/DESKTOP.md)
- [VM and template workflows](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/VIRTUAL_MACHINES.md)
- [Virtualization Workstation](https://github.com/vonschutter/RTD-Virtualization-Workstation) installs separately under `/opt/rtd-virtualization-workstation`. Include Core Admin if you want to use its local macOS creation action.

The original complete source remains available at [the pre-split revision](https://github.com/vonschutter/RTD-Setup/tree/eed6875ecda46eea7534f5be710a0be24fca57cf).
