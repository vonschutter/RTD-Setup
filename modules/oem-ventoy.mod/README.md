# RTD Ventoy USB Creator 💾🧭

![Ventoy Flow](Media_files/ScrRTDVtGui.png)

This is a tool that adds convenience to managing you USB thumb drive with multiple bootable ISO files on it. It uses the Ventoy tool in the background, and can easily grab the latest version, saving some manual work. It also has a more pleasant theme for the boot menus. One could say that it is an interactive helper that wraps the Ventoy functions in `core/_rtd_library` to build a branded, multi-ISO USB stick in just a few steps.

For usage manual and boot menu screenshots, see the [Ventoy USB usage guide](USAGE.md).

## What It Does

- 🚀 Downloads the latest (or requested) Ventoy release to a cache directory.
- 🔌 Prompts for the target removable USB drive (or honor `--device`).
- 🧹 Installs Ventoy (destructive), formats the data partition as ext4.
- 📁 Builds RTD folder layout and copies discovered ISO boot images grouped by type.
- 💿 Adds or refreshes ISOs on an existing Ventoy USB without recreating it.
- 🎨 Applies a RunTime Data Ventoy boot theme.

## Quickstart

### Installation (how to get the RTD Ventoy USB Tool)

Please see "getting started" in the documentation section of this repository for details. For the impatient just run and the installer will add the RTD tools to you computer:

```bash
curl -fsSL https://raw.githubusercontent.com/vonschutter/RTD-Setup/main/rtd-me.sh.cmd -o rtd-me.sh.cmd
bash ./rtd-me.sh.cmd
```

The installer may request administrator privileges. Installed Linux tools and their module files are normally placed under `/opt/rtd`.

### Start using the tool

```bash
# Just start the GUI Tool and get on with it
rtd-ventoy-usb
# or specify the device and allow overwrites
rtd-ventoy-usb --device /dev/sdb --overwrite
# add or refresh ISOs without wiping or updating Ventoy
rtd-ventoy-usb --device /dev/sdb --sync-isos --source ~/Downloads
```

## Options

- `--device /dev/sdX` : Explicit target block device.
- `--version 1.0.99`  : Pin a Ventoy version (default: latest).
- `--dest /path`      : Cache/extract Ventoy into a custom directory.
- `--update`          : Update Ventoy in place and refresh `/ventoy` files.
- `--recreate`        : Wipe the USB and recreate the full Ventoy layout.
- `--sync-isos`       : Copy ISOs to an existing Ventoy USB without wiping it.
- `--overwrite`       : Replace ISOs that already exist on the stick.
- `--gui`             : Launch the graphical frontend when available.
- `--no-gui`          : Force the terminal/dialog workflow.
- `-h, --help`        : Show help.
- `-V, --script-version` : Print wrapper version.

## Graphical Routing

- In GNOME or KDE graphical sessions, the launcher routes to the GTK frontend when no CLI arguments are passed.
- Use `--gui` to force the GTK frontend or `--no-gui` to force the terminal/dialog workflow.
- The GTK frontend discovers removable USB devices, runs create/update/sync workflows through the backend, and streams live progress output.
- Existing scripted CLI usage remains unchanged.

## Progress Output

- ISO sync emits stream-friendly progress lines while copying:
  - Human-readable `ISO copy progress: ...` status lines.
  - Machine-readable `RTD_PROGRESS phase=iso-copy ...` lines for the GTK TextView/progress bar.

## Dialog-Driven UX

- Uses `dialog` for notices and confirmation before running the destructive step.
- Falls back to simple terminal prompts if `dialog` is unavailable.

## Safety

- ⚠️ **ALL DATA ON THE SELECTED DEVICE WILL BE ERASED.**
- `--sync-isos` is non-destructive and does not recreate or update Ventoy.
- Requires tools such as `dialog`, `curl`/`wget`, `tar`, `gzip`; these are checked/installed via the shared RTD library loader.

## File Map

- `rtd-ventoy-usb` — entry point; sources `core/_rtd_library` and calls `oem::ventoy::setup_usb`.
- `ventoy-usb-gtk.py` — internal GTK frontend for GNOME/KDE sessions.
- `Media_files/rtd-ventoy-background-1024x768.png` — branded Ventoy boot background copied to the USB.
