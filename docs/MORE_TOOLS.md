# Files, security, networking and specialist tools

[Task guide](USE_CASES.md) · [All commands](TOOLS.md) · [Troubleshooting](TROUBLESHOOTING.md)

## Mount an SMB share

1. Obtain the server, share name, login and any required domain. Make sure the server is reachable on the trusted LAN or VPN. The mount requires the CIFS utilities. Listing shares also requires smbclient.
2. Run `rtd-netuse --server nas01 --user alex --list` to inspect available shares. Replace the server and account. Enter the password at the prompt, not as a command argument.
3. Run `rtd-netuse --server nas01 --user alex --ask`. Enter the intended share, such as `Projects`, and review the local mount location. The usual base directory is `~/mnt`. Use `--domain` when required by the server.
4. Inspect the printed mount location with `findmnt -t cifs`. Open a known file. If you have write permission, test with a disposable file, not a production document.
5. When finished, close files and terminals using the mount. Unmount the exact mount point with the desktop file manager or `sudo umount /actual/mount/point`. A directory's existence alone does not mean it is mounted.

## Archive or organize files

1. Work on copies in a dedicated directory. Check `pwd` and `ls -la` before using any whole-folder command.
2. Use `rtd-7z-this "Project Notes" "Meeting Notes.txt"` to create a separate archive for each named item. Use `rtd-7z-encrypt-this` with the intended paths for encryption. Store the passphrase separately.
3. Inspect the result with your archive manager. Test extraction into an empty folder and compare important files before removing originals. For account migration use [User Backup](BACKUP_AND_MEDIA.md) instead.
4. To group files by extension, start `rtd-organize-everything` **inside a disposable copy** of the directory. It moves files. Check names with multiple dots or no extension manually. Do not run it in a home directory, source checkout or application profile.
5. For additional helpers open `rtd-script-menu` on a desktop or consult [System Administration Helpers](TOOLS.md#system-administration-helpers). Commands such as kernel cleanup and firewall resets are not ordinary file maintenance.

## Recover desktop audio

1. Check mute state and the selected output device. Test audio in a second application.
2. End calls and save recordings. Run `rtd-restart-sound` from a terminal in the affected user's desktop, not a different SSH account.
3. Test the same output again. If it is still missing, collect the device information and session errors before changing packages. If only a VM is silent, check its virtual sound device and viewer audio settings separately.

## Inspect or harden a Linux host

1. Start with a read-only baseline: `rtd-check-sec --kernel` reports kernel indicators; `rtd-check-sec --file /usr/bin/ssh` inspects one installed executable. A missing indicator does not by itself establish a vulnerability. Preserve the output and compare equivalent builds.
2. For administrative tasks open `rtd-security-tool`. Read the highlighted action. These choices invoke configuration routines, not just explanatory screens. Use **Exit** to leave without choosing an action.
3. For a folder scan, use **Run ClamAV Scan** and select the intended directory. Check that the scanner and signatures are available. Review its final report and any skipped files. Do not treat an interrupted scan as a clean result.
4. Before firewall, login-policy or system-hardening changes, back up affected configuration and arrange console recovery. Apply one approved change at a time. Verify a new remote session works **before** closing the old one. Do not change disk credentials as a troubleshooting shortcut.

![Security Tools menu with separate inspection and configuration actions](../modules/Security-tool.mod/Media_files/Screenshot.png)

[Security tool details](../modules/Security-tool.mod/README.md) · [Understanding check reports](../modules/rtd-check-sec.mod/README.md)

## Connect one PC to a VPN

1. Use `rtd-nordvpn` for the local NordVPN client rather than router setup. Review installation prompts and use your own provider account.
2. Sign in through the provider's normal workflow. Select a country and wait for the connection status. Verify that expected applications and internal resources are reachable.
3. Use the disconnect action when finished. Cancelling the country menu can disconnect and exit; it is not simply a Back button. Confirm the final state with `nordvpn status`.

## Create a VPN gateway

**This changes routing and firewall rules.** Only use it on a machine intended to forward other clients' traffic. Start from a local console or an independent management connection. This is not necessary for SSH access to a single host.

1. Record the current routes and firewall configuration. Assign a stable LAN address and confirm which interface serves the clients. Check that your provider allows the intended use and that its CLI can connect.
2. Run `sudo rtd-start-vpn-router`. Review the detected interface and client. If a client is missing, review the offered provider and software source before installation. Authenticate through its normal workflow.
3. Wait for the tunnel and monitoring view. Test **one** disposable client with the router's LAN address as its gateway. Check name resolution, allowed traffic and expected failure behavior during a controlled interruption before changing any network-wide setting.
4. Only after a successful test, use `sudo rtd-start-vpn-router --install` if automatic startup is wanted. This starts the service immediately. Check `systemctl status rtd-vpn-router.service`. When active, the no-argument command opens its monitor instead of starting another tunnel.
5. For rollback, return test clients to their original gateway first. Restore site-managed routes and firewall settings using your recorded configuration. Stopping a process is not proof every rule was reverted.

[VPN router options and monitor](../modules/rtd-vpn-router.mod/README.md) · [NordVPN Manager](../modules/nordvpn-manager.mod/README.md)

## Configure Windows or macOS

- **Windows:** Use the reviewed `rtd-me.sh.cmd` from Windows, not the Linux Bash commands. Read the **Prepare Windows** choices and review any automatic start countdown. Compare **Minimal**, **Leave Defaults** and **Aggressive**. Review the software and virtual-machine guest tools checkboxes independently of the preset. Save work before starting. On a working PC, leave **Reseal for cloning (Sysprep/OOBE)** off. Resealing is for a prepared image and can generalize and shut down the machine. Only configure licensed products through approved licensing methods. Follow progress and review `C:\RTD\log` before retrying.
- **macOS:** The bootstrap describes this path as incomplete. On macOS, from a reviewed checkout, preview the planned app setup with `bash core/rtd-oem-macos-config.sh --preset apps --dry-run`. Read the output before choosing `minimal`, `workstation` or `apps` for a real run. Do not source the Linux library with the bundled macOS Bash. For virtual machines see [the separate KVM workflow](VIRTUAL_MACHINES.md#other-guest-workflows).

![Windows setup example; options vary by image and version](../modules/windows.mod/Media_files/Screenshot-Initial-install.png)

## Optional desktop applications

- **Lightweight games:** Run `rtd-light-weight-office-games`, read the dependency prompt and choose the current user or system scope. Check the desired games, review the summary and launch one from the application menu. Flatpak and Flathub setup can require administration. [See the selection screens](../modules/light-weight-office-games.mod/README.md).
- **Steam replays:** Use `rtd-steam-world-of-tanks-utility` or `rtd-steam-world-of-warships-utility` for the matching installed game. Select the replay action and a compatible replay. Only change GE-Proton if needed; note your previous Steam compatibility selection first. [Tanks](../modules/steam-world-of-tanks-utility.mod/README.md) · [Warships](../modules/steam-world-of-warships-utility.mod/README.md).
- **OEM payload:** Run `rtd-oem-app-runner` to list packaged applications. Select only a trusted utility. Stop on a verification error; do not run the extracted binary manually. See [App Runner](../modules/oem-app-runner.mod/README.md).
- **AI chat:** Check disk space and read `rtd-ai-chat --help` before the first launch. `rtd-ai-chat` may install Ollama and download a model. Test with non-sensitive text. A configured remote fallback may transmit prompts outside the computer. Do not paste credentials or customer logs. [Model selection](../modules/rtd-ai-chat.mod/README.md).
- **Minecraft:** Review the [server manager](../modules/minecraft-server-manager.mod/README.md) and its generated configuration before launching. The script can write an EULA acceptance and start a persistent server. Run only if authorized and in agreement with the applicable terms. Back up the world while stopped and verify downloaded software through trusted sources. Closing a terminal is not a server shutdown.

[Back to tasks](USE_CASES.md)
