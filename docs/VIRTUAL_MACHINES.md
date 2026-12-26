# Build and operate a KVM test lab

[Task guide](USE_CASES.md) · [VM Tool reference](../modules/vm-tool.mod/README.md) · [Back up VM storage](BACKUP_AND_MEDIA.md#confirm-kvm-coverage)

**Goal:** Build one reusable Debian server and create a working VM from it. The commands in this guide are the RTD-Setup VM Tool, **not** the separate [RTD Virtualization Workstation](https://github.com/vonschutter/RTD-Virtualization-Workstation). A template is a base image. A deployment is a separate guest you can change without altering that base.

## Check the host and choose the interface

1. Work on the Linux virtualization host. Confirm virtualization support and access to KVM. Check `ls -l /dev/kvm`, then `virsh uri`, `virsh list --all`, `virsh pool-list --all` and `virsh net-list --all`. Use the same account and libvirt connection throughout. If a command fails, fix that connection before creating anything.
2. Check space for the installer, template, working copy and future growth. Use `virsh pool-info default` for a pool called default and `df -h /var/lib/libvirt` for the usual filesystem. Do not rely on free space on the desktop if you are administering another host.
3. Launch `rtd-vm-tool-gtk` from the desktop or `rtd-vm-tool --tui` in a terminal. The graphical front end opens a terminal for some workflows. Keep that window open for prompts, progress and errors.

![VM Tool GTK menu, with separate deployment, template, power and settings actions](../modules/vm-tool.mod/Media_files/Screenshot_rtd-vm-tool-gtk.png)

![Terminal alternative for the same VM Tool workflows](../modules/vm-tool.mod/Media_files/Screenshot_rtd-vm-tool.png)

## Set defaults before building

1. Open **Tool Settings → Manage VM T-Shirt sizes and defaults**. Review CPU count, memory and disk capacity. Pick a small server size for a first experiment and reserve capacity for the host. A desktop may need considerably more.
2. Choose **Manage VM Unattended install preferences**. Check the login, language, keyboard and any keys presented. Use a disposable build account with unique credentials. Review the saved defaults before using them on multiple systems. Never distribute a template with personal private keys.
3. For Ubuntu, decide whether to enable the version prompt. When disabled the workflow selects the latest LTS; when enabled it asks which release track to use. Check that the selected release and network mirrors suit your workload.
4. Return to the main menu. These preferences affect new builds. They are not a resize command for existing machines.

## Create a server template

1. Choose **Create VM Templates → Create Server VM Templates → Debian Minimal Server**. For a first lab, avoid a DHCP or other network infrastructure role on a shared LAN.
2. In the terminal review the release, media location, disk allocation and network before proceeding. Allow the chosen installer to finish downloading and verify any site-supplied media against the publisher's checksum. Ensure an unattended network install can use DHCP, DNS and package mirrors.
3. Monitor the terminal and the guest display in a libvirt viewer. If an installer waits for input, identify the actual question. Do not launch an identical second build. A defined VM does not mean first boot and configuration succeeded.
4. Wait for the workflow to finish. If this image uses RTD's first-boot finalizer, let it complete and shut down. Run `virsh list --all` to identify the actual **Template** name and confirm it is stopped. Template guests are deliberately excluded from the ordinary Start / Stop list.
5. Check the disks with `virsh domblklist TEMPLATE_NAME`, replacing the placeholder. Do not boot or change that source during a clone.

## Create a desktop instead

1. Choose **Create VM Templates → Create Virtual Desktop VM Templates**. Pick a desktop, for example **Debian Cinnamon Desktop** or **Fedora Plasma (KDE) VDI**. The desktop selection is part of the recipe, not just a theme applied to the VM Tool window.
2. Review the hardware and network requirements. Use appropriate installation media and ensure desktop package repositories are reachable. For Windows use licensed media, matching edition details and the required virtual firmware, TPM and drivers.
3. Check the console during the build and allow first-boot tasks to finish. Wait for the base to be stopped. Test the final desktop by deploying a copy rather than using the template as a daily workstation.

![An example Fedora KDE virtual desktop after the installation has completed](../modules/vm-tool.mod/Media_files/Screenshot_Fedora_VDI_KDE.png)

## Deploy and verify a clone

1. Select **Deploy Server VM's** for the server recipe or **Deploy Virtual Desktop VM's** for a VDI. Choose the stopped template by its full name. Check that the source disks and available space belong to the intended host.
2. For a first server deployment decline optional CI/CD customization. To use it later, review the Ansible repository, playbook and tasks first. The seed can run automation on boot; the guest needs network access to the repository. Never embed credentials in the repository URL.
3. Review any clone options and confirm once. When the progress dialog reports completion, note the generated VM name. On failure check both the domain list and storage for a partial copy before retrying.
4. Compare `virsh domuuid NAME`, `virsh domiflist NAME` and `virsh domblklist NAME` for the template and the clone. The domain UUIDs, NIC MACs and private writable disk paths should be different. A shared read-only installer is not the same as a shared writable system disk.
5. Start the new guest on an isolated network if identity has not been verified. Check hostname, machine identity, SSH host keys, static IP settings and account credentials. Change copied passwords before granting network access. A unique libvirt UUID alone does not regenerate guest identities.
6. Reboot the clone, verify its applications and confirm the source remains stopped. To automate Linux image customization, review the [supported clone options](../modules/vm-tool.mod/README.md#usage); `--sysprep` invokes virt-sysprep for supported guests, not the Windows Sysprep program.

## Start, stop and clean up

1. Choose **Start / Stop VM's**. Read the name and current state. Selecting a stopped VM offers to start it. Confirm and check the returned state. An operating system can still be booting after the VM becomes running.
2. Save work inside the guest. Select the running machine and request graceful shutdown. The GTK tool can offer **Force Stop** after 45 seconds. Decline while updates or disk writes are in progress. Inspect the console first.
3. Check `virsh domstate NAME`. A guest missing from this menu may be a template, in another libvirt scope or on another host. Do not create a replacement just because the list is empty.
4. For storage review choose **Maintenance → Dry run: list unused QCOW images** or **Dry run: list virtual floppy images**. These are previews. Check domain definitions, backing chains, snapshots, offline guests, other connections and backups before considering any removal. A disk not attached to a running VM can still be essential.

## Other guest workflows

- **macOS on KVM:** Check applicable Apple licensing and hardware requirements. Start with `rtd-macos-kvm doctor`. Open `rtd-macos-kvm-gui`, review the chosen version, VM name, memory, CPU and command preview. Use **Prepare** only after reviewing storage and existing domain names. Continue in the guest recovery environment; never use force as a routine retry. See the [illustrated macOS workflow](../modules/macos-kvm.mod/README.md).
- **Whonix:** Back up existing guest disks. Check the default libvirt network, review [the module and image verification requirements](../modules/setup-whonix.mod/README.md) and run `sudo rtd-setup-whonix.sh` only on the intended KVM host. Verify both definitions and networks. Start the Gateway before the Workstation. The `--refresh` option can replace staged images; it is not a harmless inventory refresh.
- **Guest prints shell code on login:** Use the [standalone login repair](TROUBLESHOOTING.md#login-shows-a-script-or-an-xhost-error) in the guest, not on the hypervisor.

[Back to tasks](USE_CASES.md)
