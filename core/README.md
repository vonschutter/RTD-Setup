# RTD Core Library

[Back to RTD Power Tools](../README.md) | [Module Index](../modules/README.md) | [Repository Index](../docs/REPOSITORY_INDEX.md)

This document is for module authors and maintainers. Users looking for commands to accomplish a system task should start with the [tool reference](../docs/TOOLS.md) or [use cases](../docs/USE_CASES.md).

## Contents

| Path | Purpose |
| --- | --- |
| `_rtd_library` | Shared Linux Bash functions used by module scripts |
| `_rtd_recipies.info` | Software bundles and installation recipes |
| `_branding.info` and location configuration | RTD names, paths, URLs, and presentation defaults |
| `sigs/` | Hashes used when verifying packaged OEM applications |
| `rtd-login-setup.sh` | Install or repair the interactive login greeting and local X11 startup guard |
| `rtd-oem-enable-config.sh` | Registration/configuration path used during automated installs |
| `rtd-oem-linux-config.sh` | Linux workstation, server, or VM configuration entry point |
| `rtd-vm-template-finalize-linux.sh` | Default bundle installation and validated VM template reseal |
| `rtd-oem-macos-config.sh` | macOS configuration entry point |
| `rtd-oem-windows-setup.ps1` | Unified, capability-driven Windows 10+ configuration worker |
| `rtd-oem-windows-setup-splash.ps1` | Interactive Windows WPF setup frontend |

## What `_rtd_library` Provides

Linux modules source `_rtd_library` to reuse package-management, UI, logging, system, desktop, network, security, media, and virtualization routines. This prevents individual tools from reimplementing distro detection, dependency installation, dialog handling, and standard logging.

Native package requests use `software::add_native_package` as a best-effort
operation. It checks repository availability, warns about skipped or failed
requests, and continues with the remaining packages. Its success status does
not guarantee installation. Invalid arguments, privilege failures, and unsupported
package managers still return errors.

Use `software::check_native_package_dependency` for required packages. It checks
availability and verifies the installed state after attempting installation,
returning nonzero if any dependency cannot be satisfied. Propagate that failure
before running code that needs the dependency:

```bash
software::add_native_package rar 7zip-rar
software::check_native_package_dependency curl git || return 1
```

Major function namespaces include:

| Namespace | Responsibility |
| --- | --- |
| `dialog::`, `yad::`, `zenity::`, `term::` | Interactive UI and terminal output |
| `system::` | System information, services, logging, and files |
| `software::` | Native packages, Flatpak, Snap, dependencies, and updates |
| `oem::`, `gnome::` | Installation branding and desktop configuration |
| `security::`, `disk::` | Security configuration, scans, and disk operations |
| `network::`, `ssh::` | Connectivity, transfer, and SSH helpers |
| `kvm::`, `whonix::` | Virtual-machine and specialized guest workflows |
| `template::`, `library::` | Configuration generation and library internals |
| `tool::` | General administration and media helpers |

## Repair the login greeting on existing guests

During OEM setup, Debian-family images with `/etc/update-motd.d` use a quote generator there. Fedora, RHEL, SUSE and other systems without that dynamic mechanism get a guarded interactive shell hook in `/etc/profile.d`. Files in `/etc/motd.d` are displayed as text, not executed. The hook skips non-interactive commands, nested shells and users with `~/.hushlogin`. It reads nonempty lines from `/opt/rtd/config/kens_quotes.txt` as data.

For an existing guest, copy the current [login helper](rtd-login-setup.sh) to the guest, review it and run these commands from its directory:

```bash
bash rtd-login-setup.sh --user
sudo bash rtd-login-setup.sh --system
```

The first command backs up the current account’s Bash configuration if it contains RTD’s old unconditional X11 commands. It replaces only those lines with a local-display guard. Run it as each affected user, not with sudo. The second command installs the system greeting and removes matching legacy RTD quote and neofetch scripts from the static message directory. It does not replace the administrator’s main MOTD or re-run OEM registration. If the quotes file is missing, restore it before expecting a quote. Reconnect in a new interactive login to verify the result.

Prompt icons are drawn by the local terminal emulator. Select a patched monospace font such as SauceCodePro Nerd Font on the SSH client.

## Loading The Library

`_rtd_library` is Linux-oriented and requires Bash 4.4 or newer. Apple ships
Bash 3.2 with macOS, which cannot parse several modern Bash features used by
the library.

On Linux with Bash 4.4 or newer, source it when a shell session needs to call
functions directly:

```bash
source core/_rtd_library
```

Module entry points typically bootstrap the library themselves and should validate the functions they require before continuing.

Library version 2.63 separates loading from CLI dispatch. Sourcing loads the
library without processing the caller's arguments or replacing its `main`
function. To request a library action in an existing shell, call its namespaced
entrypoint explicitly:

```bash
source core/_rtd_library || exit 1
library::is_ready 2.63 system::log_item || exit 1
library::main --list internal kvm::
```

Branding, locations, and recipe files are required for initialization. Lookup
prefers files beside the loaded library, followed by caller-relative and
installed locations. An explicit path is used as given. A missing filename can
be downloaded; a local file that fails syntax validation or sourcing returns
its error without being replaced from the network. A failed initialization
leaves `RTDFUNCTIONS` unset and can be retried after correcting the dependency.
`dependency::file _rtd_library MIN_VERSION` verifies readiness and version after
loading as well as when reusing an existing library.

`library::is_ready` checks initialization, the library's core capabilities, an
optional minimum version, and any additional function names. It does not
install packages. Readiness is local to the current shell; exported version
variables alone are insufficient after a new process or privilege transition.

The library continues to disable `nounset` (`set +u`) when loading for
compatibility with its existing functions. Other shell options are retained.
Callers that restore strict options must still guard calls to legacy helpers
as appropriate; this version does not make the entire API nounset-safe.

On macOS, use the dedicated configuration entry point instead of sourcing the
Linux library:

```bash
bash core/rtd-oem-macos-config.sh
```

Maintainers who need to inspect the Linux library on macOS can install modern
Bash through Homebrew and launch a compatible shell explicitly:

```bash
brew install bash
/opt/homebrew/bin/bash -c 'source core/_rtd_library'
```

On Intel Macs, Homebrew may install Bash under `/usr/local/bin/bash`.

## Built-In Help

Run the library directly to inspect the documented public function catalog:

```bash
bash core/_rtd_library --help
bash core/_rtd_library --list internal
bash core/_rtd_library --list internal kvm::
bash core/_rtd_library --devhelp
bash core/_rtd_library --devhelp-gtk
```

`--devhelp` is appropriate for terminal or SSH use. `--devhelp-gtk` presents the same developer-facing documentation through a graphical interface.

Descriptions are parsed once and cached under `${XDG_CACHE_HOME:-$HOME/.cache}/rtd`
using the actual library path and a content hash. Old or corrupt caches are
rebuilt; cache-write failure does not prevent help. The function list is built
from the current shell each time, so newly loaded functions appear immediately.
`--zformat` emits three lines per record (number, function, description), and
`--yformat` fills the `functions_list` array with the same triples. Cold and warm
calls use the same format.

The YAD viewer remains available through `--devhelp-gui`; its temporary files
and child processes belong to that viewer instance. Temporary downloaded
library copies retain their source text in memory so help still works after a
launcher deletes its download. `library::main --clean` resets library loading
and documentation state while retaining caller settings and configured paths.

## Operation Results

The three update interfaces (`software::update_system_txt`,
`software::update_all_ui`, and `software::update_system`) return nonzero when
an available update channel fails. They continue to the other channels, while
stopping the current native transaction after a failed prerequisite. Optional
Snap/Flatpak stores that are absent are skipped successfully. Existing
best-effort extra-repository setup remains unchanged. Text mode retains its
historical Zypper `up` followed by `dup`; UI and compact mode retain `up`.
APT and PackageKit transaction passes run once, with checked results.

Text/UI history, log, and UI errors also cause failure. The selector remembers
errors across batches until Quit; cancellation returns to its caller without
exiting the shell. The updater entrypoint retains update failures through its
optional cleanup offer. The VM finalizer continues to record an update failure
as a warning and proceed to bundle installation; required bundle/reseal
failures still prevent successful finalization.

`software::add_native_package` remains best effort for optional requests.
Use `software::check_native_package_dependency` when an installed package is
required: it verifies installation and treats an existing package as success.
`InstallSoftwareFromRepo` retains its legacy return of `1` for an already
installed package, but now verifies new installations before reporting success.
It remains available for compatibility. `software::add_software_task` preserves
command arguments and returns the command's failure status after reporting.

Both compression wrappers retain archive-worker failures through their result
display. Successful work can still return a result-display error. Cancellation
returns to the caller, and encrypted compression requires a nonempty
passphrase. `--noprompt` suppresses confirmation/results, but encrypted mode
still requests its passphrase. The four compression entrypoints retain these
success/failure outcomes.

## Media and Download Safety

`create_physical_media_from_iso [ISO]` selects an eligible disk and asks for
explicit erase confirmation. Raw writing and Ventoy operations require a
writable removable/USB/hotplug whole disk. Partitions, system/boot disks,
active swap disks, and raw-write targets containing the source ISO are refused.
Inspection includes stacked block ancestry, live-image loop backing files,
and Btrfs members. Unresolvable protected storage is refused; unusual storage
layouts and container roots can therefore require running on the host.

The raw writer checks capacity and disk identity, revalidates after confirmation,
and strictly unmounts descendants before writing. It checks both the writer
and progress UI results, uses `dd`'s filesystem flush, and checks final sync.
Lazy unmount is not used to prepare a disk for destructive operations.
Ventoy also refuses an installer payload stored on its target disk. The
caller's existing Ventoy confirmation contract is retained.

Ventoy recreate installs/wipes and copies ISOs; update preserves ISO files and
refreshes boot/configuration files; sync copies/configures without installing
Ventoy. Malformed library options fail promptly. Owned mounts and temporary
directories are cleaned on failure and normal completion. Borrowed mounts and
caller signal/exit traps are preserved. An unmount failure is reported and its
mount directory is retained for recovery.

Downloads and ISO copies use unique temporary files next to their destination
and publish only after successful completion. Failed copies preserve an
existing destination. Copies also check progress-UI and flush errors.
Download permissions follow the caller's umask. Complete download caches,
including readable cache symlinks, remain usable; fixed `.part` files are not
blindly resumed. Distro-specific checksum/signature policy is unchanged.
Existing Ventoy ISOs are compared before skipping, so equal size alone cannot
hide corruption. This adds read I/O while avoiding unnecessary writes.

ISO builds register a private workspace with an ownership marker. Cleanup
uses that registration rather than mutable public path variables; it does not
sweep other workspaces or delete a caller's `custom` directory. Extraction
requires a new or empty destination, uses a private staging directory for
retries, and publishes only on success. All shipped automatic ISO builders
supply fresh extraction directories before injecting their configuration.

## Shared Workflow Implementations

The compression commands retain their two selection APIs: all visible,
non-archive items in the current directory, or explicit file arguments.
`tool::_compress_selected_items` owns the shared passphrase, worker, timing,
and report path. Item arrays, failure lists, cancellation codes, and worker
failure precedence are preserved. Reports print filenames literally.

`system::find_vm_bridge` implements network selection for all VM builders.
`system::find_vm_bridge_gemini` is a compatibility adapter. Selection still
prefers a host bridge with physical members, then active libvirt networks
(default first), then defined networks (default first). Results remain
`bridge=NAME`, `network=NAME`, or `NONE`; no network is started by discovery.
Libvirt discovery uses machine-readable names and at most two list queries.

Logging reuses a writable `_LOGFILE` before inspecting callers or probing
paths. `system::log_item` uses Bash timestamp formatting, keeps scratch
variables local, and retains resolved/fallback paths in the caller's shell.
Missing/unwritable files are resolved again; an unsuccessful append returns
failure when its temporary fallback also fails.

The maintained source for all 47 embedded module loaders is
`core/rtd-bootstrap-library.sh`. Modules keep embedded copies so a downloaded
standalone script does not need another bootstrap file beside it. After
editing the maintained source, regenerate and check them with:

```bash
python3 core/sync-module-bootstraps.py
python3 core/sync-module-bootstraps.py --check
```

Embedded loaders use `library::is_ready` (introduced in library 2.63) for RTD
readiness, requested minimum versions, and extra `--check FUNCTION` arguments.
They preserve source failures and reject malformed syntax before executing a
candidate. The first readable local candidate is authoritative: a broken or
incompatible local library returns failure rather than silently downloading
another one. Download fallback is for absent local copies, uses a unique
checked temporary file, and removes it after loading. Caller arguments, main
functions, configured script-directory hints, GitHub profile selection, and
standalone/relocated/installed layouts remain supported.

## API Deprecations

Version 2.69 publishes the deprecated API registry:

```bash
bash core/_rtd_library --deprecated
bash core/_rtd_library --deprecated InstallSoftwareFromRepo
```

All listed names remain callable through 2.x and emit no automatic warnings.
The [compatibility guide](../docs/RTD_LIBRARY_COMPATIBILITY.md) records all 13
names, replacements, return-code differences, retained legacy behavior, and
requirements for any later removal. Manual migrations are distinguished from
existing forwarding adapters. Public/registered commands are retained.

Shipped callers of `InstallSoftwareFromRepo` now use
`software::check_native_package_dependency`; already-installed packages succeed
with status 0. External legacy callers retain the old return of 1 for that
case. Optional package requests keep their existing best-effort policy.

## Regression Checks

The operation-result tests stub package managers and archive jobs. Where `dialog`
is installed, a real terminal UI test uses a private PTY and stubbed update
channels to verify selection, failure reporting, and Quit.

Run the core suite with:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s core/tests -v
```

To include actual GTK4/Zenity window tests, enable the native checks:

```bash
RTD_NATIVE_GTK_TESTS=1 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s core/tests -v
```

The native checks require Zenity linked to GTK4, `gtk4-broadwayd`, a C compiler,
and permission to open local Unix sockets. They use a private display and a
test-only probe in their own Zenity processes. They verify rendered columns,
the complete catalog's row count, selected-function documentation, and
Back/Cancel behavior. They do not open windows on the user's desktop. Native
checks are skipped unless explicitly enabled.

## Writing A Module

A public module command should:

1. Use an executable name beginning with the configured RTD prefix, normally `rtd-`.
2. Load `_rtd_library` through the established bootstrap pattern when shared helpers are required.
3. Keep user-facing entry-point logic in the module and reusable implementation in the appropriate library namespace.
4. Include concise header documentation for purpose, value, usage, examples, and requirements.
5. Include a module `README.md` documenting the task it solves, invocation, privileges, system changes, safety concerns, and related tools.
6. Add callable shared functions to the `_rtd_library` documentation catalog so they appear through `--devhelp`.

## Cross-Distribution Software Recipes

Package names can vary between distributions. Recipes may therefore use native packages, Flatpak, Snap, or vendor installers according to what the recipe supports. Module documentation should state when a command downloads software or configures an additional package channel.

## Server Setup: Minecraft

The Linux OEM server-role menu installs the maintained standalone
`modules/minecraft-server-manager.mod/rtd-minecraft-server` as `minecraft-server`
in the selected account's home directory. It selects `_OEM_USER`, then
`SUDO_USER`, then `Preference_InitialUser`; the account must exist, have a
non-root UID, and have an existing home directory. Homes are resolved through
the account database rather than assumed to be under `/home`.

Setup registers one interactive-shell startup command and enables OEM autologin
for that account. The final prompt controls whether the manager also starts
immediately. A dependency, launcher, startup-registration, or autologin failure
stops setup before the following steps.

`template::minecraft_server_launcher --write FILE` copies the maintained module
instead of embedding a second implementation. The module must be available
under `_MODS_DIR` (normally `/opt/rtd/modules`) or in the repository beside
`core`. Repeated generation replaces the output rather than appending another
script. The generated manager remains standalone after copying.

## Automated Installation

RTD functions also support templates and configuration scripts used when building installation media or KVM guests through Preseed, Kickstart, AutoYaST, or Autounattend workflows. These are implementation facilities for tools such as `rtd-vm-tool`; they are not required reading for normal command use.

Modern Ubuntu VDI builds request an installer reboot and let `virt-install`
start the installed disk once installation completes. Installation media is
removed from the persistent VM definition while remaining available to the live
installer. OEM autologin and the existing sudo authorization start the stage-two
finalizer, which installs default bundles, prepares first-user setup, and powers
off only after reseal succeeds. A failed bundle install or reseal leaves the VM
running for diagnosis and retains the stage-two marker.

Ubuntu GNOME builds use GDM's native first-user setup. Kubuntu and other Ubuntu
desktops without GDM use Ubuntu's packaged graphical `oem-config-gtk` wizard,
selected through the native OEM service. Stage two also installs Xorg, which
the OEM wizard requires even when Plasma normally runs on Wayland. The delivery
boot opens the graphical wizard before returning to the existing desktop display
manager; the wizard does not run during automated template finalization.

Debian GNOME desktop templates use the same native GDM first-user handoff.
Preseed creates the temporary build/recovery account at UID 29998, leaving UID
1000 free for the deployed user. After the installer reboot, the existing RTD
finalizer installs default bundles, hides the recovery account from
AccountsService, enables GNOME Initial Setup, and shuts down after reseal.
Other Debian desktops retain manual finalization. Existing images whose build
account occupies UID 1000 must be rebuilt or have that account migrated while
logged out before resealing; RTD refuses to reseal them as ready for first-user
setup.

Debian VM definitions include both SPICE and QEMU guest-agent channels, and
installation explicitly includes the SSH server and guest agents. RTD attaches
the SPICE user service to `graphical-session.target`, including Debian's static
unit without an `[Install]` section. The legacy desktop launcher stays disabled
so only one session agent runs. A running daemon alone is insufficient for
clipboard and display integration; the graphical session needs its user agent.

Debian's `virt-install` watcher runs under `nohup` with detached stdin and an
explicit unlimited install wait, so closing the build launcher does not interrupt
the one-time restart from installer to installed disk. Final OEM shutdown remains
a power-off. Unattended update checks (`RTD_NONINTERACTIVE=1` or
`DEBIAN_FRONTEND=noninteractive`) log and defer required reboots to the calling
workflow; interactive update commands retain their reboot confirmation.

On current Kubuntu, the legacy OEM GTK greeter temporarily switches effective
user IDs while retaining saved root privileges. Glycin image decoding launches
Bubblewrap, which rejects that mixed-ID context. RTD supplies an adapter visible
only to the OEM greeter: the image-loader child permanently adopts its effective
UID/GID before executing the system Bubblewrap. Sandboxing remains enabled. A
private Python startup hook restores the adapter path after PAM rebuilds PATH;
other Python programs retain their normal path. The OEM service also uses a
system-managed cache outside the temporary user's restricted home directory.

SUSE AutoYaST profiles stage RTD through a chroot script with `chrooted=true`
before the installer reboot. Init scripts depend on the installed AutoYaST
runner and can remain queued when that runner is absent. The profile explicitly
installs the SSH server, sudo, and the GUI prerequisites, and records bootstrap
output in `/var/log/rtd/rtd-install-bootstrap.log`. The installer owns the first
reboot; the bootstrap script does not issue another reboot itself.

Fedora and SUSE installer watchers use the same detached `nohup`/unlimited-wait
handoff as Debian. Closing the build launcher therefore preserves the one-time
restart from installer to installed disk. Successful final OEM reseal still
powers off the template. Fedora compression dependencies resolve the `7z`
command instead of requiring obsolete `p7zip` package names.

Fedora GNOME uses GDM's native GNOME Initial Setup session. Workstation Kickstart
reserves UID 29998 for the build/recovery account, leaving UID 1000 for the
end user. Reseal hides the recovery account and creates or updates Fedora's
`/etc/gdm/custom.conf`, including when temporary autologin cleanup removed that
file. Other Fedora desktops require the native `initial-setup` packages and a
working initial-setup service; unavailable tools fail reseal instead of reporting
readiness. The existing SSH recovery account is retained until first-user login.

Fedora GNOME delivery boot uses GDM's native `gnome.initial-setup=1` kernel
option. RTD removes it from all kernel entries through grubby only after the
new UID 1000 user's first login; a marker preserves recovery if cleanup fails.
This is separate from the installer reboot and final reseal power-off.

SUSE profiles install GNU gzip and YaST Firstboot together, avoiding the
BusyBox gzip conflict observed on Tumbleweed. Reseal requires the package and
native `YaST2-Firstboot.service`, then creates
`/var/lib/YaST2/reconfig_system` to activate the delivery wizard. A missing
package or service fails preparation instead of producing a ready template.

Native behavior references: [AutoYaST script stages](https://doc.opensuse.org/documentation/leap/autoyast/html/book-autoyast/cha-configuration-installation-options.html),
[GDM initial-setup selection](https://github.com/GNOME/gdm/blob/main/daemon/gdm-display.c),
and [Kickstart user UID options](https://pykickstart.readthedocs.io/en/latest/commands.html).

Verify package availability for the target distribution, release, and configured
installation repositories before adding packages to generated installer profiles.
AutoYaST's base package list excludes `yad`: it is available through Packman
Extra, which is configured later. GUI helpers may resolve it through the shared
dependency checker after those repositories are enabled and refreshed.
