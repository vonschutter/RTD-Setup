# Back up, test a restore and prepare installation media

[Task guide](USE_CASES.md) · [Backup reference](../modules/system-user-backup.mod/README.md) · [Ventoy reference](../modules/oem-ventoy.mod/USAGE.md)

**Use two different drives.** One holds your backup; the other is disposable installation media. Do not select the backup drive in the USB creator. Keep the old system intact until you have opened files from a test restore.

## Back up a user

1. Sign in as the account you intend to migrate. Close browsers, mail clients and other applications that are writing to their profiles. Mount an external disk or a private network share. Check the actual mount and free space with `findmnt -T /media/alex/BackupDrive` and `df -h /media/alex/BackupDrive`, substituting your path. An empty mount directory is not proof the disk is mounted.
2. Run `rtd-oem-backup-linux-config --gui`. For a rehearsal select **Personal documents** and **Pictures**, plus **Firefox profiles** if needed. Select only what you intend to move. Avoid combining a full home backup with redundant individual folders.
3. Choose **Browse** under **Destination**. Select a writable directory outside the data being backed up. In **Review**, verify the source selections and destination. Choose **Estimate Size** and allow room for temporary work and the output archive. The estimate is not a guaranteed compressed size.

![RTD User Backup with a small migration selection and an external destination](images/backup.png)

4. Enter and confirm a unique passphrase. The graphical tool requires at least eight characters; use a long, unique phrase. Keep it separate from the backup. Leave compression at its default for the first run. A higher setting can take longer. Choose **Start Backup** and review any privilege request.
5. Wait for **Backup complete**. Check the output for skipped paths and warnings. Find both the timestamped `.tar.zst.gpg` archive and its matching `.sha256` file. Do not remove the original data yet.

### Choose the right profiles

| Need | Select or check |
| --- | --- |
| Documents, pictures, downloaded files | Select the individual folders that actually exist. Nonstandard paths may need a separate copy. |
| Desktop preferences | GNOME settings, themes, icons and fonts as needed. Restore personal files before applying desktop settings. |
| Browser or remote access | Firefox, Chrome or Remmina. Close the applications first. Treat these archives as sensitive. |
| Credentials | The keyring profile includes keyrings and GnuPG data. Preserve recovery material separately. Do not blindly merge it into an active account. |
| Full home | Check exclusions: caches, trash and some archive patterns can be omitted. This is not a complete disk image. |
| Virtual machines | Stop them first. Select KVM or VirtualBox as appropriate and follow the storage checks below. |

### Estimate from a terminal

Run the following as the intended user. These two examples do not create an archive.

```bash
rtd-oem-backup-linux-config --no-gui --list-profiles
rtd-oem-backup-linux-config --no-gui --estimate --profiles documents,pictures,firefox
```

For a headless backup, first verify the destination. The following **Bash** example keeps the passphrase out of shell history and removes its private file on exit. Replace the destination. If any step fails, stop and check the output.

```bash
(
  set -eu
  umask 077
  destination="/media/$USER/BackupDrive"
  mountpoint -q "$destination" || { echo "Mount the backup drive first"; exit 1; }
  secret=$(mktemp)
  trap 'rm -f -- "$secret"' EXIT
  read -rs -p "Backup passphrase: " pass; printf '\n'
  read -rs -p "Repeat passphrase: " again; printf '\n'
  [[ ${#pass} -ge 8 && $pass == "$again" ]] || { echo "Use at least eight characters and match both entries"; exit 1; }
  printf '%s' "$pass" > "$secret"
  unset pass again
  rtd-oem-backup-linux-config --no-gui --backup \
    --profiles documents,pictures,firefox \
    --destination "$destination" --passphrase-file "$secret"
)
```

## Test a restore before reinstalling

1. Work as the destination user. Choose a trusted archive and its matching checksum. Substitute the actual filename below. Check that the checksum file refers to the same archive. The original path may be absolute; if the drive moved, compare the two digests manually rather than verifying an old copy at another path.

   ```bash
   cd "/media/$USER/BackupDrive"
   archive="alex-backup-20261220T100000Z.tar.zst.gpg"
   cat "$archive.sha256"
   sha256sum "$archive"
   ```

2. Compare the full hashes. If they differ, stop. A matching hash checks the copy, not the trustworthiness of its origin. Use a new, private staging directory with enough free space for **decrypted** data. The commands below use the same Bash session.

   ```bash
   set -o pipefail
   umask 077
   staging=$(mktemp -d "$HOME/RTD-restore.XXXXXXXX")
   gpg --decrypt "$archive" | zstd -d -c | tar -tf - > "$staging/contents.txt"
   less "$staging/contents.txt"
   ```

3. Confirm the pipeline succeeded and the expected paths are present, including `RTD_BACKUP_METADATA/manifest.json`. Look for a known document, not just folder names. Never extract an unfamiliar archive as root or straight into your home directory.
4. Extract to staging only. For large VM archives check disk space again before continuing.

   ```bash
   mkdir "$staging/files"
   gpg --decrypt "$archive" | zstd -d -c | tar --no-same-owner -xf - -C "$staging/files"
   less "$staging/files/RTD_BACKUP_METADATA/manifest.json"
   ```

5. Open a few restored files. For example, compare the contents of `files/home/alex/Documents` under staging with the original documents. Check hidden files and any required browser data. Read the manifest's source paths, since the original home directory may not be under `/home`.
6. After reinstalling, restore selected items into the correct new account. Back up conflicting destination files first. Close the application before copying its profile. Keep the encrypted original until the restored account works. Protect or remove the **decrypted** staging copy when done.

### Confirm KVM coverage

1. Shut down the VMs and wait for disk activity to stop. Use `virsh uri` and `virsh list --all` on the intended host. Compare system and session inventories if necessary.
2. Run `virsh domblklist VM_NAME --details` for each VM. Record external disk folders, backing images, UEFI variables, TPM state and required secrets. The KVM profile targets `/var/lib/libvirt` and attempts domain XML exports with virsh. A custom home pool or a desktop user's session inventory may be outside its coverage.
3. Authorize the KVM backup and inspect the archive listing for **every** required disk and the generated definitions under `RTD_BACKUP_METADATA/generated/libvirt-domains`. Back up missing items separately. Do not make libvirt storage world-readable.
4. Test recovery on an isolated host with matching firmware, paths and network definitions before retiring the originals. Never attach the same writable disk to two running guests.

## Build an unattended installation ISO

**Do you need this?** A standard vendor ISO plus an interactive installer is usually simpler for a single PC. Use the RTD media workflow to prepare a repeatable OS and role. Building the ISO and writing it to a USB device are separate decisions.

1. On the machine doing the build, check disk space for the source ISO, unpacked working tree, finished ISO and any test VM. Start `rtd-simple-support-tool` and open **VMs & media**.
2. Choose **Create server installation media** for a server image such as **Debian minimal server**, or **Create desktop installation media** for a desktop such as **Debian Cinnamon**. Do not select **Manage virtual machines** if you only want a file.
3. Review the selected release and source, installer account, public keys, locale and any automatic partitioning or boot choices offered by that recipe. Use only a trusted source and licensed media where required. Keep the output private: an answer file can contain account information or credentials.
4. Watch the build output until the new ISO is available. If the post-build menu appears, start with **Just show me the location of the new ISO file**. Record that exact path. This choice does not write a USB drive.

![The post-build dialog showing the path-only choice before testing or writing media](images/iso-actions.png)

5. Verify the file exists and record its checksum with `sha256sum "/actual/path/to/output.iso"`. This lets you compare later copies, not authenticate the original download. Test in an isolated VM with a new, empty disk and no host disk passthrough. The QEMU test option creates a virtual disk and needs suitable virtualization and storage resources.
6. Confirm the guest boots into the intended OS, accepts the intended login and has the expected services. Only then add the ISO to an existing Ventoy drive or use a separate disposable USB. **Booting an automated installer can erase the target machine's disk.**

## Create or update a Ventoy USB

1. Disconnect the backup drive. Run `lsblk -o NAME,PATH,SIZE,MODEL,SERIAL,TRAN,MOUNTPOINTS`, insert the intended USB stick and run it again. Match the new whole device by **model, serial and capacity**. Stop if uncertain. Names can change when devices are reconnected.
2. Start `rtd-ventoy-usb --gui`, or use `rtd-ventoy-usb --no-gui` in a terminal. Choose **Refresh** and select the intended drive. Do not choose an internal disk or an individual partition.
3. Choose the correct action **before** proceeding:

   - **Create USB** erases the entire selected device. Use only on a disposable disk. Review MBR versus GPT for the target hardware.
   - **Add or refresh ISOs** is for an existing Ventoy disk. It adds images and refreshes the RTD layout without recreating the disk. Existing files are not ordinary free space.
   - **Update Ventoy** updates Ventoy and the configuration without adding your ISO collection.

![Ventoy window with the device, action, partition options and ISO sources](../modules/oem-ventoy.mod/Media_files/ScrRTDVtGui.png)

4. For images, select **Add Folder** and choose a directory containing verified ISOs. Review the command preview and destination again. Leave overwrite off unless you intend to replace existing copies. Choose **Run**. Review the device one last time at **Erase and Create** if creating new media. Authorize the selected operation and wait for **Complete**.
5. Inspect the USB data partition's `Images` directory. Safely eject it. Use a spare computer's one-time boot menu to verify Ventoy starts and the intended entry appears. Stop at the picker: an unattended image can begin repartitioning without further questions.

![Ventoy boot menu with Commercial, OEM, OSS and Tools categories](../modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot.png)

Use the arrow keys to highlight the category and Enter to list its images. **OSS** contains Linux and other open-source images. **Tools** contains maintenance utilities. **Commercial** and **OEM** are distinct: OEM entries may be automated.

**Example for existing media only:** after identifying the device, use `rtd-ventoy-usb --device /dev/sdX --sync-isos --source "$HOME/Downloads"`. Replace `/dev/sdX` with the verified whole device. For a Ventoy update use `--update` instead of `--sync-isos`. Never use `--recreate` to fix a missing ISO.

[Back to tasks](USE_CASES.md) · [If a backup or USB operation fails](TROUBLESHOOTING.md)
