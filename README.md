# RTD Power Tools

![RTD Power Tools](media_files/header-time.jpg)

RTD Power Tools is a collection of interactive administration utilities for Linux workstations, remote support, installation media, networking, security checks, and KVM virtual machines. The commands are designed to turn multi-step system tasks into guided terminal or desktop workflows while keeping the underlying Bash scripts inspectable.

**[Open the illustrated task guide](docs/USE_CASES.md)** · [Install and verify](docs/GETTING_STARTED.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Find a command](docs/TOOLS.md)

After installation, open `/opt/rtd/docs/USE_CASES.md` in a Markdown viewer for the same guide offline. For support over SSH, start with `rtd-simple-support-tool`.

## Choose A Task

| I want to... | Command | What it does | Important note |
| --- | --- | --- | --- |
| Update installed software | `rtd-update-system`  | Updates native packages, Flatpaks, and snaps when configured | May require a reboot |
| See updates installed today | `rtd-update-system --show` | Displays package activity for today | Read-only |
| Update RTD Power Tools | `rtd-self-update` | Backs up and synchronizes the installed RTD files | Changes `/opt/rtd` |
| Install software by role | `rtd-oem-bundle-manager` | Installs selected application/configuration bundles | Downloads and installs software |
| Back up a user before a reinstall | `rtd-oem-backup-linux-config` | Builds encrypted archives of selected user data | Provide external or mounted storage |
| Diagnose or maintain a remote system | `rtd-simple-support-tool` | Presents common support tasks in one menu | Some tasks elevate privileges |
| View system hardware | `rtd-system-hardware-information` | Shows hardware and sensor information in a dashboard | Desktop UI required |
| Customize the GNOME desktop | `rtd-theme-studio` | Browse looks, install themes/icons, mix appearance elements, and undo changes | [Theme Studio guide](modules/Theme-Studio/README.md); run as your desktop user |
| Build a multi-ISO boot USB | `rtd-ventoy-usb` | Installs Ventoy and copies installation media | [Usage guide](modules/oem-ventoy.mod/USAGE.md); erases the selected drive |
| Build or manage KVM guests | `rtd-vm-tool` | Creates, clones, starts, and maintains virtual machines | Requires KVM/libvirt |
| Route network traffic through a VPN | `rtd-start-vpn-router` | Configures a Linux host as a VPN gateway | Changes routing/firewall rules; monitors an active service |

See the full [tool reference](docs/TOOLS.md) or start with the [example workflows](docs/USE_CASES.md).

## Install On Linux

On Linux, use a fresh directory, keep the filename and review the script before running it. For an existing installation, normally use [the in-place update](docs/MAINTENANCE.md#update-rtd-itself) instead.

```
curl -fsSL https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/rtd-me.sh.cmd -o rtd-me.sh.cmd
less rtd-me.sh.cmd
bash ./rtd-me.sh.cmd
```

The installer may request administrator privileges to install tools and dependencies under `/opt/rtd`. After installation, list available commands with shell completion:

```
rtd<TAB><TAB>
```

For first-run guidance, privilege expectations, and log locations, read [Getting Started](docs/GETTING_STARTED.md).

## Common workflows

- [Set up a workstation](docs/DESKTOP.md): install one software bundle, inspect the result, save GNOME preferences and undo a look.
- [Support a machine](docs/MAINTENANCE.md): distinguish OS updates from RTD updates, resume SSH work and diagnose services.
- [Back up before reinstalling](docs/BACKUP_AND_MEDIA.md): select profiles, verify the archive, test a restore and prepare a **separate** boot USB.
- [Build a VM lab](docs/VIRTUAL_MACHINES.md): prepare the host, create a server or desktop template, deploy and check a clone.
- [Use specialist tools](docs/MORE_TOOLS.md): mount a share, work with files, review security settings, set up networking and find other platform tools.

![Simple Support: select a category, then an action](modules/simple-support-tool.mod/Media_files/1-main_menu.png)

## Documentation

| Document | Intended reader |
| --- | --- |
| [Getting Started](docs/GETTING_STARTED.md) | Anyone installing or running RTD tools |
| [Illustrated task guide](docs/USE_CASES.md) | Step-by-step instructions, screenshots and expected results |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Recovering from errors and collecting useful details |
| [Ventoy USB Creator](modules/oem-ventoy.mod/USAGE.md) | Users creating, updating, or adding ISOs to a branded Ventoy USB |
| [Tool Reference](docs/TOOLS.md) | Users looking up a specific `rtd-*` command |
| [Modules](modules/README.md) | Contributors and users browsing module packages |
| [Core Library](core/README.md) | Developers writing modules or using `_rtd_library` |
| [Repository Index](docs/REPOSITORY_INDEX.md) | Maintainers locating existing files and symbols before adding code |

## Other Platforms

`rtd-me.sh.cmd` also contains Windows and macOS bootstrap paths. On Windows, configuration is performed through the PowerShell configuration scripts in `core/`; on macOS, the bootstrap invokes `core/rtd-oem-macos-config.sh`. The shared `core/_rtd_library` is Linux-oriented and requires Bash 4.4 or newer, so it should not be sourced with Apple's bundled Bash 3.2. Most `rtd-*` module commands documented here are Linux tools.

## Safety

Several RTD tools intentionally make system-level changes. In particular, review the prompts before using disk-writing, network-routing, security-hardening, backup, virtual-machine, or operating-system configuration commands. Module documentation identifies the expected effects and requirements for these workflows.

Contributions and corrections are welcome; see the repository license for terms.
