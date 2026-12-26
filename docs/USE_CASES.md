# RTD Power Tools: illustrated task guide

[Project home](../README.md) · [Install and verify](GETTING_STARTED.md) · [All commands](TOOLS.md) · [Fix a problem](TROUBLESHOOTING.md)

Choose the job, not the script name. Each guide explains where to run the command, what to select and how to check the result. Screenshots show examples; your hostnames, applications, drives and versions will differ.

| I want to… | Open this walkthrough |
| --- | --- |
| Install RTD or find the commands | [Install and verify your first session](GETTING_STARTED.md#install-on-linux) |
| Check today's changes or update the OS packages | [System updates](MAINTENANCE.md#update-system-software) |
| Get a newer RTD version or repair menu shortcuts | [RTD update versus replacement](MAINTENANCE.md#update-rtd-itself) |
| Work over SSH and survive a disconnect | [Simple Support and Byobu](MAINTENANCE.md#support-a-linux-computer-remotely) |
| Diagnose load, logs or a stopped service | [System and service checks](MAINTENANCE.md#diagnose-a-service) |
| Manage accounts, groups or packages | [Administration](MAINTENANCE.md#work-with-users-and-groups) |
| Install, inspect or remove bundles | [Bundle Manager](DESKTOP.md#configure-a-fresh-linux-workstation) |
| Change GNOME settings or move a tweak profile | [OEM Tweaks](DESKTOP.md#change-and-save-gnome-tweaks) |
| Apply a look, install an extension or undo a change | [Theme Studio and extensions](DESKTOP.md#try-a-look-and-revert-it) |
| Back up a user or virtual machines | [Select profiles and estimate space](BACKUP_AND_MEDIA.md#back-up-a-user) |
| Check a backup before reinstalling | [Verify and restore to staging](BACKUP_AND_MEDIA.md#test-a-restore-before-reinstalling) |
| Prepare an unattended installation image | [Build and test an ISO](BACKUP_AND_MEDIA.md#build-an-unattended-installation-iso) |
| Create a boot USB or add ISOs without wiping it | [Ventoy operations](BACKUP_AND_MEDIA.md#create-or-update-a-ventoy-usb) |
| Create a KVM template, deploy a copy or start a VM | [Virtual machine lab](VIRTUAL_MACHINES.md) |
| Fix a login banner or SSH prompt | [Guest login repair](TROUBLESHOOTING.md#login-shows-a-script-or-an-xhost-error) |
| Use an SMB share, compress files or restore audio | [Everyday utilities](MORE_TOOLS.md#mount-an-smb-share) |
| Check security or configure a VPN | [Host checks and networking](MORE_TOOLS.md#inspect-or-harden-a-linux-host) |
| Use the Windows/macOS tools or optional apps | [Specialist workflows](MORE_TOOLS.md#configure-windows-or-macos) |

## Three useful starting points

**New workstation:** [Install](GETTING_STARTED.md) → [choose one bundle](DESKTOP.md) → [check software updates](MAINTENANCE.md) → [back up](BACKUP_AND_MEDIA.md). Apply cosmetic changes last so you can distinguish setup problems from desktop changes.

**Remote support:** Confirm the host, start [Simple Support](MAINTENANCE.md#support-a-linux-computer-remotely), capture the symptom and check status before changing anything. Arrange a second connection before a network or SSH change. Verify the fix with the affected user.

**Reinstall:** Make a [backup and test extraction](BACKUP_AND_MEDIA.md), disconnect the backup drive, prepare separate installation media and reinstall. Restore files selectively; do not overwrite the new home directory wholesale.

**Which RTD product?** The VM Tool in this repository is a local KVM administration workflow. [RTD Virtualization Workstation](https://github.com/vonschutter/RTD-Virtualization-Workstation) is a separate GTK application with local and SSH hosts, an embedded console, snapshots and its own **F1** handbook.
