# RTD-Setup Repository Index

This generated catalog is the routing layer for repository work. Search it first, then open only the listed source files and symbols needed for the task.

Snapshot: commit `a35875f` with working-tree changes; 360 indexed paths; 1489 extracted code symbols. `docs/REPOSITORY_INDEX.md` excludes itself from counts.

Regenerate after structural or symbol changes:

```bash
python3 core/generate-repository-index.py
```

Fast, low-context lookups:

```bash
# Locate declarations without opening source files
rg -n -F '`symbol_name` —' docs/REPOSITORY_INDEX.md
# Find a module or tracked path
rg -n -F 'path_fragment' docs/REPOSITORY_INDEX.md
```

## Reuse Before Adding Code

1. Search the Symbol Index for an existing function before adding a helper.
2. Put cross-module Bash behavior in `core/_rtd_library`; keep UI and command orchestration in modules.
3. Put install/remove bundles in `core/_rtd_recipies.info` and command registration in `core/_locations.info`.
4. Reuse `_branding.info`, shared media, and existing GTK/TUI launch patterns instead of copying constants or assets.
5. Check sibling modules and their README before introducing another frontend or dependency wrapper.

## Repository Shape

| Area | Paths | Role |
| --- | ---: | --- |
| `LICENSE` | 1 | Repository license text. |
| `LICENSE.md` | 1 | License documentation. |
| `README.md` | 1 | Primary user documentation and task routing. |
| `core` | 62 | Shared implementation, OEM flows, metadata, signatures, and core media. |
| `docs` | 16 | Getting-started, tool-reference, use-case, and generated repository documentation. |
| `media_files` | 26 | Repository-wide screenshots and branding assets. |
| `modules` | 250 | User-facing tools, compatibility commands, and module-local assets/docs. |
| `rtd-me.sh.cmd` | 1 | Cross-platform bootstrap/installation entry point. |
| `wallpaper` | 2 | Shared light/dark wallpaper assets. |

### File kinds

archive: 5, c: 1, csv: 1, documentation: 61, file: 2, image: 162, json: 1, metadata: 1, powershell: 4, python: 41, shell: 71, signature: 9, yml: 1

## Core Sources

| Source | Lines | Symbols | Purpose |
| --- | ---: | ---: | --- |
| [`core/_rtd_library`](../core/_rtd_library) | 36226 | 483 | Shared Bash API: platform, package, desktop, security, media, and VM functions. |
| [`core/_rtd_recipies.info`](../core/_rtd_recipies.info) | 1473 | 42 | Software bundle recipes consumed by the bundle managers. |
| [`core/_locations.info`](../core/_locations.info) | 374 | 0 | Tool registration and launcher metadata. |
| [`core/_branding.info`](../core/_branding.info) | 373 | 0 | Shared product names, paths, URLs, and presentation defaults. |
| [`core/rtd-login-setup.sh`](../core/rtd-login-setup.sh) | 121 | 2 | Install and repair RTD login greetings and local-only X11 startup. |
| [`core/rtd-oem-enable-config.sh`](../core/rtd-oem-enable-config.sh) | 290 | 7 | Register and configure RTD during automated Linux installs. |
| [`core/rtd-oem-linux-config.sh`](../core/rtd-oem-linux-config.sh) | 346 | 5 | Linux OEM workstation/server/VM configuration entry point. |
| [`core/rtd-vm-template-finalize-linux.sh`](../core/rtd-vm-template-finalize-linux.sh) | 283 | 12 | Install default bundles and reseal Linux VM templates. |
| [`core/rtd-bootstrap-progress-gtk.py`](../core/rtd-bootstrap-progress-gtk.py) | 358 | 3 | GTK progress UI for bootstrap and template finalization. |
| [`core/rtd-oem-macos-config.sh`](../core/rtd-oem-macos-config.sh) | 597 | 29 | macOS OEM configuration entry point. |
| [`core/rtd-oem-windows-setup.ps1`](../core/rtd-oem-windows-setup.ps1) | 2148 | 60 | Windows OEM setup and KVM guest integration. |
| [`core/rtd-oem-windows-setup-splash.ps1`](../core/rtd-oem-windows-setup-splash.ps1) | 1018 | 22 | Windows setup progress/splash UI. |

## Module Map

| Module | Entry points | Purpose |
| --- | --- | --- |
| [Security-tool.mod](../modules/Security-tool.mod/README.md) | `rtd-security-tool` | Interactive security auditing and hardening actions. |
| [Theme-Studio](../modules/Theme-Studio/README.md) | `rtd-theme-studio`, `studio.py`, `studio_gtk.py` | Browse and install GNOME themes/icons, compose looks, and recover user-local appearance changes. |
| [gnome-shell-extension-installer.mod](../modules/gnome-shell-extension-installer.mod/README.md) | `rtd-gnome-shell-extension-installer` | Search for and install GNOME Shell extensions. |
| [light-weight-office-games.mod](../modules/light-weight-office-games.mod/README.md) | `rtd-light-weight-office-games` | Install a curated group of lightweight desktop games. |
| [macos-kvm.mod](../modules/macos-kvm.mod/README.md) | `macos-kvm-gtk.py`, `rtd-macos-kvm`, `rtd-macos-kvm-gui` | Prepare and define macOS recovery VMs on QEMU/KVM. |
| [minecraft-server-manager.mod](../modules/minecraft-server-manager.mod/README.md) | `rtd-minecraft-server` | Launch and monitor a dedicated Minecraft server. |
| [nordvpn-manager.mod](../modules/nordvpn-manager.mod/README.md) | `rtd-nordvpn` | Dialog wrapper for common NordVPN CLI operations. |
| [oem-app-runner.mod](../modules/oem-app-runner.mod/README.md) | `rtd-oem-app-runner` | Verify, unpack, and run packaged OEM support tools. |
| [oem-bundle-manager.mod](../modules/oem-bundle-manager.mod/README.md) | `rtd-oem-bundle-manager`, `rtd-oem-bundle-manager-legacy` | Install or remove role-oriented software bundles. |
| [oem-system-admin.mod](../modules/oem-system-admin.mod/README.md) | `rtd-7z-all-files-here`, `rtd-7z-encrypt-all-files-here`, `rtd-7z-encrypt-this`, `rtd-7z-this`, `rtd-add-ubuntu-to-landscape-onprem`, `rtd-burniso`, `rtd-clear-zombie`, `rtd-clear_iptables`, `rtd-configure-huion`, `rtd-deb-cleanup`, `rtd-dropbox-on-ecryptfs`, `rtd-get-Windows-product-key`, `rtd-internet-location`, `rtd-join-avi`, `rtd-make-bootable-cd`, `rtd-make-bootable-usb-drive`, `rtd-make-swap`, `rtd-malware-scan`, `rtd-malware-scan-HOME`, `rtd-mv`, `rtd-netuse`, `rtd-oem-old-kernel-remover`, `rtd-on-notify-wait`, `rtd-organize-everything`, `rtd-ppa-checker`, `rtd-restart-sound`, `rtd-script-menu`, `rtd-ssh-connection-list-local`, `rtd-tracker-force-update`, `rtd-unrar-all`, `rtd-xterm-sysconsole` | Small system-administration and support commands. |
| [oem-system-update.mod](../modules/oem-system-update.mod/README.md) | `rtd-self-update`, `rtd-update-system` | Update the OS and update/reinitialize RTD itself. |
| [oem-ventoy.mod](../modules/oem-ventoy.mod/README.md) | `rtd-ventoy-usb`, `ventoy-usb-gtk.py` | Build and maintain branded multi-ISO Ventoy media. |
| [rtd-ai-chat.mod](../modules/rtd-ai-chat.mod/README.md) | `rtd-ai-chat` | Launch local Ollama chat with an OpenAI-client fallback. |
| [rtd-check-sec.mod](../modules/rtd-check-sec.mod/README.md) | `rtd-check-sec` | Inspect exploit-mitigation properties of Linux binaries and processes. |
| [rtd-desktop-look-switcher.mod](../modules/rtd-desktop-look-switcher.mod/README.md) | `rtd-desktop-look-switcher` | Compatibility launcher for integrated desktop profiles. |
| [rtd-oem-tweaks.mod](../modules/rtd-oem-tweaks.mod/README.md) | `rtd-oem-tweaks`, `rtd-oem-tweaks-gtk.py` | GTK frontend for reusable GNOME/OEM tweaks. |
| [rtd-vpn-router.mod](../modules/rtd-vpn-router.mod/README.md) | `rtd-start-vpn-router` | Configure a fail-closed Linux VPN router. |
| [setup-whonix.mod](../modules/setup-whonix.mod/README.md) | `rtd-setup-whonix.sh` | Discover, verify, and define Whonix KVM guests. |
| [simple-support-tool.mod](../modules/simple-support-tool.mod/README.md) | `rtd-simple-support-tool`, `support_menu.py` | Terminal menu for common local and remote support tasks. |
| [steam-world-of-tanks-utility.mod](../modules/steam-world-of-tanks-utility.mod/README.md) | `rtd-steam-world-of-tanks-utility` | Manage World of Tanks replays and GE-Proton. |
| [steam-world-of-warships-utility.mod](../modules/steam-world-of-warships-utility.mod/README.md) | `rtd-steam-world-of-warships-utility` | Manage World of Warships replays and GE-Proton. |
| [system-hardware-information.mod](../modules/system-hardware-information.mod/README.md) | `rtd-system-hardware-information` | Display hardware and sensor information in a YAD dashboard. |
| [system-user-backup.mod](../modules/system-user-backup.mod/README.md) | `rtd-oem-backup-linux-config`, `user-backup-gtk.py` | Create encrypted migration backups through GTK or CLI. |
| [theme-manager](../modules/theme-manager/README.md) | `rtd-theme-manager`, `theme-manager-gtk.py` | Apply GNOME themes, appearance elements, wallpapers, and desktop profiles. |
| [vm-tool.mod](../modules/vm-tool.mod/README.md) | `rtd-vm-tool`, `rtd-vm-tool-gtk` | Create and manage libvirt/KVM VMs through TUI and GTK frontends. |
| [windows.mod](../modules/windows.mod/README.md) | — | Payloads injected into unattended Windows VM installations. |

## Symbol Index

Format: `symbol` — `path:line`. Symbols are grouped by source so searches return a small, relevant slice.

### `core/_rtd_library`

- `display_gui` — `core/_rtd_library:669`
- `dialog::clear_screen` — `core/_rtd_library:693`
- `dialog::ensure_menu_command` — `core/_rtd_library:734`
- `dialog` — `core/_rtd_library:770`
- `dialog::check_menu_availability` — `core/_rtd_library:816`
- `rtd_ui::backend` — `core/_rtd_library:854`
- `rtd_ui::message` — `core/_rtd_library:903`
- `rtd_ui::text_file` — `core/_rtd_library:950`
- `rtd_ui::yes_no` — `core/_rtd_library:1002`
- `rtd_ui::form` — `core/_rtd_library:1049`
- `rtd_ui::input` — `core/_rtd_library:1144`
- `rtd_ui::menu` — `core/_rtd_library:1196`
- `rtd_ui::checklist` — `core/_rtd_library:1276`
- `dialog::display_cmd_output` — `core/_rtd_library:1353`
- `dialog::copy_file_progress` — `core/_rtd_library:1381`
- `dialog::copy_with_progress` — `core/_rtd_library:1527`
- `dialog::display_notice` — `core/_rtd_library:1568`
- `dialog::display_error` — `core/_rtd_library:1602`
- `dialog::display_summary_message` — `core/_rtd_library:1636`
- `dialog::display_result` — `core/_rtd_library:1682`
- `dialog::prompt_yes_no` — `core/_rtd_library:1722`
- `yad::display_cmd_output` — `core/_rtd_library:1799`
- `yad::display_progressbar_pulsating` — `core/_rtd_library:1852`
- `zenity::display_info` — `core/_rtd_library:1895`
- `yad::display_info` — `core/_rtd_library:1929`
- `zenity::display_url` — `core/_rtd_library:1963`
- `yad::display_url` — `core/_rtd_library:2000`
- `zenity::display_file` — `core/_rtd_library:2038`
- `yad::display_file` — `core/_rtd_library:2074`
- `term::animate_while_command` — `core/_rtd_library:2109`
- `term::configure_tty_console_font` — `core/_rtd_library:2167`
- `term::configure_tty_console_font::usage` — `core/_rtd_library:2217`
- `term::configure_tty_console_font::find_font` — `core/_rtd_library:2291`
- `term::start_animation` — `core/_rtd_library:2445`
- `term::stop_animation` — `core/_rtd_library:2505`
- `term::task_exec_list_output` — `core/_rtd_library:2532`
- `term::err_no_menu_system_found` — `core/_rtd_library:2588`
- `network::check_inet_access` — `core/_rtd_library:2667`
- `network::get_oem_test_ips` — `core/_rtd_library:2736`
- `network::whats_my_ipinfo` — `core/_rtd_library:2752`
- `network::whats_my_external_ip` — `core/_rtd_library:2841`
- `network::rsync_upload` — `core/_rtd_library:2906`
- `network::rsync_download` — `core/_rtd_library:3032`
- `dependency::command_exists` — `core/_rtd_library:3206`
- `sudo` — `core/_rtd_library:3301`
- `system::package_candidates_for_command` — `core/_rtd_library:3340`
- `dependency::current_desktop` — `core/_rtd_library:3370`
- `dependency::desktop` — `core/_rtd_library:3442`
- `desktop::apply_user_tweaks` — `core/_rtd_library:3528`
- `dependency::os_linux` — `core/_rtd_library:3631`
- `dependency::find_local` — `core/_rtd_library:3703`
- `dependency::source_file` — `core/_rtd_library:3744`
- `dependency::search_local` — `core/_rtd_library:3759`
- `dependency::file` — `core/_rtd_library:3768`
- `dialog::build_backtitle` — `core/_rtd_library:3816`
- `dependency::check_hardware_virtualization_support` — `core/_rtd_library:3840`
- `check_hardware_virtualization_support::_log_status` — `core/_rtd_library:3878`
- `check_hardware_virtualization_support::_log_error` — `core/_rtd_library:3886`
- `dependency::check_if_running_in_vm` — `core/_rtd_library:3954`
- `check_if_running_in_vm::_log_status` — `core/_rtd_library:3992`
- `check_if_running_in_vm::_log_error` — `core/_rtd_library:4000`
- `dependency::virtualization` — `core/_rtd_library:4039`
- `dependency::virtualization_log_status` — `core/_rtd_library:4079`
- `dependency::virtualization_log_error` — `core/_rtd_library:4087`
- `dependency::virtualization::_record_failure` — `core/_rtd_library:4100`
- `dependency::virtualization::_unit_exists` — `core/_rtd_library:4108`
- `dependency::virtualization::_enable_unit` — `core/_rtd_library:4112`
- `oem::task::iso::create_workspace` — `core/_rtd_library:4356`
- `oem::task::iso::cleanup_workspace` — `core/_rtd_library:4369`
- `system::prepare_environment_for_iso_creation` — `core/_rtd_library:4383`
- `oem::task::iso::fetch_url` — `core/_rtd_library:4601`
- `oem::task::iso::sanitize_label` — `core/_rtd_library:4625`
- `oem::task::iso::sanitize_volume_id` — `core/_rtd_library:4645`
- `oem::task::iso::format_output_name` — `core/_rtd_library:4667`
- `oem::task::iso::find_cached_iso` — `core/_rtd_library:4693`
- `oem::task::iso::escape_ere` — `core/_rtd_library:4735`
- `oem::task::iso::prepare_keyring` — `core/_rtd_library:4751`
- `oem::task::iso::update_md5sum_entries` — `core/_rtd_library:4802`
- `oem::task::iso::collect_boot_cfg_paths` — `core/_rtd_library:4833`
- `oem::task::iso::inject_preseed_boot_params` — `core/_rtd_library:4880`
- `oem::task::iso::tweak_autoinstall_menu_labels` — `core/_rtd_library:5006`
- `oem::task::iso::inject_initrd` — `core/_rtd_library:5067`
- `oem::task::iso::rebuild_initrd_simple` — `core/_rtd_library:5799`
- `oem::task::iso::force_ubiquity_preseed` — `core/_rtd_library:6072`
- `oem::task::iso::download_url` — `core/_rtd_library:6141`
- `oem::task::iso::resolve_ubuntu_iso` — `core/_rtd_library:6180`
- `oem::task::iso::verify_ubuntu_iso` — `core/_rtd_library:6363`
- `oem::task::iso::resolve_debian_iso` — `core/_rtd_library:6435`
- `oem::task::iso::verify_debian_iso` — `core/_rtd_library:6623`
- `oem::task::iso::resolve_debian_netinst` — `core/_rtd_library:6695`
- `oem::task::iso::extract_iso` — `core/_rtd_library:6712`
- `oem::task::iso::_extract_iso_into_owned_directory` — `core/_rtd_library:6738`
- `oem::task::iso::extract_efi_boot_image` — `core/_rtd_library:6907`
- `oem::task::iso::detect_boot_args` — `core/_rtd_library:6996`
- `oem::task::iso::repack_iso` — `core/_rtd_library:7116`
- `oem::task::iso::post_build_menu` — `core/_rtd_library:7275`
- `oem::task::iso::ensure_grub_splash_fallback` — `core/_rtd_library:7353`
- `oem::task::debian::tweak_boot_cfg` — `core/_rtd_library:7386`
- `oem::task::debian::inject_initrd` — `core/_rtd_library:7424`
- `oem::task::ubuntu::inject_cloud_config` — `core/_rtd_library:7442`
- `oem::task::auto_install_iso_debian` — `core/_rtd_library:7533`
- `oem::task::auto_install_iso_ubuntu` — `core/_rtd_library:7632`
- `oem::task::auto_install_iso_zorin` — `core/_rtd_library:7840`
- `oem::task::auto_install_iso_windows` — `core/_rtd_library:8051`
- `system::download_and_manipulate_iso_debian` — `core/_rtd_library:8261`
- `system::create_iso_image_debian` — `core/_rtd_library:8267`
- `system::detect_session` — `core/_rtd_library:8395`
- `system::laptop_detect` — `core/_rtd_library:8433`
- `system::laptop_detect::_log` — `core/_rtd_library:8505`
- `system::preseed_to_ubuntu_ks_cfg` — `core/_rtd_library:8649`
- `system::make_preseed_cfg` — `core/_rtd_library:8681`
- `system::generate_cloudconfig` — `core/_rtd_library:8790`
- `system::generate_ks_cfg_file` — `core/_rtd_library:8970`
- `system::generate_autoyast_file` — `core/_rtd_library:9148`
- `system::install_missing_commands` — `core/_rtd_library:9254`
- `system::keyboard_set_layout` — `core/_rtd_library:9436`
- `system::check_file_limits` — `core/_rtd_library:9607`
- `system::check_file_limits::spinner` — `core/_rtd_library:9651`
- `system::distribution_type` — `core/_rtd_library:9709`
- `system::check_required_variables` — `core/_rtd_library:9870`
- `system::find_vm_bridge_gemini` — `core/_rtd_library:9936`
- `system::find_vm_bridge` — `core/_rtd_library:9943`
- `system::restart_sound` — `core/_rtd_library:10038`
- `system::remove_old_kernel` — `core/_rtd_library:10073`
- `system::oem_autounlock_disk` — `core/_rtd_library:10136`
- `system::get_Windows_Product_Key` — `core/_rtd_library:10201`
- `system::wait_for_internet_availability` — `core/_rtd_library:10219`
- `system::io_on_notify_wait` — `core/_rtd_library:10313`
- `system::display_spinner` — `core/_rtd_library:10357`
- `_spinner` — `core/_rtd_library:10369`
- `_start_spinner` — `core/_rtd_library:10422`
- `_stop_spinner` — `core/_rtd_library:10430`
- `system::add_or_remove_login_script` — `core/_rtd_library:10445`
- `_create_autostart_file` — `core/_rtd_library:10486`
- `_remove_autostart_file` — `core/_rtd_library:10532`
- `util::validate_heredoc_tabs_only` — `core/_rtd_library:10565`
- `system::update_config` — `core/_rtd_library:10625`
- `system::read_config` — `core/_rtd_library:10671`
- `system::generate_report_disk_space_used_by_directory` — `core/_rtd_library:10704`
- `system::toggle_oem_auto_login` — `core/_rtd_library:10744`
- `__toggle_dm_autologin` — `core/_rtd_library:10797`
- `system::configure_local_xhost` — `core/_rtd_library:10919`
- `system::set_oem_elevated_privilege_gui` — `core/_rtd_library:10936`
- `system::preserve_graphical_session_environment` — `core/_rtd_library:11057`
- `system::toggle_oem_auto_elevated_privilege` — `core/_rtd_library:11142`
- `system::make_system_recovery_partition` — `core/_rtd_library:11259`
- `system::run_command_in_gnome_user_session` — `core/_rtd_library:11325`
- `system::rtd_oem_reseal::_virtualization_context` — `core/_rtd_library:11367`
- `system::rtd_oem_reseal::_install_guest_additions` — `core/_rtd_library:11393`
- `system::rtd_oem_reseal::_prepare_ubuntu_graphical` — `core/_rtd_library:11512`
- `system::rtd_oem_reseal::_prepare_gdm_first_user` — `core/_rtd_library:11583`
- `system::rtd_oem_reseal::_prepare_ubuntu_like` — `core/_rtd_library:11701`
- `system::rtd_oem_reseal::_prepare_debian` — `core/_rtd_library:11715`
- `system::rtd_oem_reseal::_prepare_fedora` — `core/_rtd_library:11766`
- `system::rtd_oem_reseal::_complete_gdm_first_user` — `core/_rtd_library:11801`
- `system::rtd_oem_reseal::_prepare_suse` — `core/_rtd_library:11810`
- `system::rtd_oem_reseal::_finalize_shutdown` — `core/_rtd_library:11902`
- `system::rtd_oem_reseal` — `core/_rtd_library:11962`
- `system::create_swapfile` — `core/_rtd_library:12032`
- `system::create_swapfile::usage_mesage` — `core/_rtd_library:12069`
- `system::tune_system_power_profile` — `core/_rtd_library:12127`
- `system::rtd_oem_find_live_release` — `core/_rtd_library:12184`
- `system::validate_parameters` — `core/_rtd_library:12295`
- `system::optimize_harddrive` — `core/_rtd_library:12336`
- `_set_scheduler` — `core/_rtd_library:12350`
- `system::optimize_startup` — `core/_rtd_library:12418`
- `system::cleanup_and_finish` — `core/_rtd_library:12444`
- `github::clone_repo_user` — `core/_rtd_library:12491`
- `github::list_all_user_repositories` — `core/_rtd_library:12517`
- `oem::rtd_reset_default_environment_config` — `core/_rtd_library:12541`
- `oem::distro_release_upgrade` — `core/_rtd_library:12633`
- `oem::remove_non_western_latin_fonts` — `core/_rtd_library:12783`
- `oem::deploy_themes` — `core/_rtd_library:12814`
- `oem::register_all_tools` — `core/_rtd_library:12868`
- `oem::rtd_tools_make_launchers` — `core/_rtd_library:13006`
- `oem::create_single_launcher` — `core/_rtd_library:13020`
- `oem::rtd_tools_make_launchers_from_locations` — `core/_rtd_library:13097`
- `__oem_launcher_flush_entry` — `core/_rtd_library:13139`
- `oem::check_boot_splash_screen_enable` — `core/_rtd_library:13231`
- `oem::setup_brand_splash_screen` — `core/_rtd_library:13252`
- `gnome::set_tilix_ui_tweaks_for_user` — `core/_rtd_library:13434`
- `gnome::set_power_configuraton_for_user` — `core/_rtd_library:13590`
- `gnome::set_better_font_smoothing_for_user` — `core/_rtd_library:13620`
- `gnome::set_better_usability_for_user` — `core/_rtd_library:13640`
- `gnome::configure_dash_to_dock` — `core/_rtd_library:13661`
- `gnome::configure_dash_to_panel` — `core/_rtd_library:13697`
- `gnome::configure_nautilus` — `core/_rtd_library:13755`
- `gnome::organize_overlay_menu` — `core/_rtd_library:13775`
- `gnome::_apply_gtk4_theme` — `core/_rtd_library:13822`
- `gnome::_reset_ui_theme_settings` — `core/_rtd_library:13850`
- `gnome::ensure_window_buttons_visible` — `core/_rtd_library:13877`
- `gnome::_reload_shell_theme` — `core/_rtd_library:13894`
- `gnome::set_ui_common_tweaks_for_user` — `core/_rtd_library:13913`
- `gnome::_apply_terminal_preferences` — `core/_rtd_library:13928`
- `gnome::set_ui_tweaks_for_user` — `core/_rtd_library:13991`
- `gnome::set_basic_extensions_enabled` — `core/_rtd_library:14020`
- `gnome::set_startup_sound` — `core/_rtd_library:14130`
- `desktop::enable_firefox_pip_global` — `core/_rtd_library:14405`
- `gnome::set_ui_tweak_no_media_error` — `core/_rtd_library:14513`
- `gnome::set_ui_mac_tweaks_for_user` — `core/_rtd_library:14546`
- `gnome::set_ui_win10_tweaks_for_user` — `core/_rtd_library:14633`
- `gnome::set_ui_corporate_crisp_tweaks_for_user` — `core/_rtd_library:14719`
- `gnome::set_ui_moca_tweaks_for_user` — `core/_rtd_library:14809`
- `oem::register_wallpapers_for_gnome` — `core/_rtd_library:14876`
- `rtd_oem_turn_on_gui_network_management` — `core/_rtd_library:14928`
- `system::_enable_service` — `core/_rtd_library:14950`
- `system::ensure_directory_exists` — `core/_rtd_library:15003`
- `system::_disable_service` — `core/_rtd_library:15022`
- `system::prepare_ubuntu_desktop_networking` — `core/_rtd_library:15130`
- `system::_turn_on_gui_network_management` — `core/_rtd_library:15203`
- `add_gnome3_favorite_app` — `core/_rtd_library:15316`
- `kde::set_wallpaper` — `core/_rtd_library:15342`
- `kde::_kwriteconfig_cmd` — `core/_rtd_library:15413`
- `kde::_list_desktop_themes` — `core/_rtd_library:15431`
- `kde::_desktop_theme_exists` — `core/_rtd_library:15447`
- `kde::_default_desktop_theme` — `core/_rtd_library:15461`
- `kde::_plasma_version_major` — `core/_rtd_library:15484`
- `kde::_reload_shell` — `core/_rtd_library:15500`
- `kde::set_global_look_and_feel` — `core/_rtd_library:15541`
- `kde::set_font_preferences` — `core/_rtd_library:15583`
- `kde::set_color_scheme` — `core/_rtd_library:15611`
- `kde::set_icon_theme` — `core/_rtd_library:15661`
- `kde::set_cursor_theme` — `core/_rtd_library:15710`
- `kde::set_layout_panel` — `core/_rtd_library:15766`
- `kde::tune_fonts_antialias` — `core/_rtd_library:15812`
- `kde::apply_window_rules` — `core/_rtd_library:15850`
- `kde::set_startup_apps` — `core/_rtd_library:15916`
- `media::_block_ancestry` — `core/_rtd_library:15971`
- `media::_path_ancestry` — `core/_rtd_library:15991`
- `media::validate_disk` — `core/_rtd_library:16016`
- `media::exclude_source_disk` — `core/_rtd_library:16059`
- `media::validate_iso_target` — `core/_rtd_library:16072`
- `media::write_iso` — `core/_rtd_library:16087`
- `create_physical_media_from_iso` — `core/_rtd_library:16113`
- `util::add_iso_to_ventoy` — `core/_rtd_library:16141`
- `util::add_iso_to_ventoy::build_device_list` — `core/_rtd_library:16172`
- `oem::ventoy::resolve_latest_version` — `core/_rtd_library:16275`
- `oem::ventoy::download` — `core/_rtd_library:16331`
- `oem::ventoy::select_usb_device` — `core/_rtd_library:16439`
- `oem::ventoy::select_usb_device::build_list` — `core/_rtd_library:16473`
- `oem::ventoy::wipe_device` — `core/_rtd_library:16576`
- `oem::ventoy::unmount_device_partitions` — `core/_rtd_library:16611`
- `oem::ventoy::refresh_device_partitions` — `core/_rtd_library:16633`
- `oem::ventoy::create_usb` — `core/_rtd_library:16671`
- `oem::ventoy::detect_data_partition` — `core/_rtd_library:16834`
- `oem::ventoy::create_ext4_data_partition` — `core/_rtd_library:16918`
- `oem::ventoy::install_legacy_bios_fallback` — `core/_rtd_library:16962`
- `oem::ventoy::prepare_folders` — `core/_rtd_library:17020`
- `oem::ventoy::classify_iso` — `core/_rtd_library:17052`
- `oem::ventoy::copy_isos` — `core/_rtd_library:17083`
- `oem::ventoy::write_partition_title` — `core/_rtd_library:17233`
- `oem::ventoy::find_rtd_theme_background` — `core/_rtd_library:17272`
- `oem::ventoy::install_rtd_theme_assets` — `core/_rtd_library:17291`
- `oem::ventoy::write_menu_theme` — `core/_rtd_library:17328`
- `oem::ventoy::write_control_config` — `core/_rtd_library:17429`
- `oem::ventoy::brand_media` — `core/_rtd_library:17479`
- `oem::ventoy::setup_usb` — `core/_rtd_library:17506`
- `_rtd_ventoy_cleanup` — `core/_rtd_library:17537`
- `rtd_oem_ubuntu_auto_install_iso_builder` — `core/_rtd_library:17680`
- `system::process_vm_opt_args` — `core/_rtd_library:17690`
- `system::find_download_ubuntu_iso` — `core/_rtd_library:17756`
- `system::create_physical_media_from_ubuntu_iso` — `core/_rtd_library:17804`
- `cleanup` — `core/_rtd_library:17828`
- `log` — `core/_rtd_library:17836`
- `die` — `core/_rtd_library:17840`
- `usage` — `core/_rtd_library:17850`
- `tool::_compress_7z_items` — `core/_rtd_library:18039`
- `tool::_compress_7z_item_should_store` — `core/_rtd_library:18154`
- `tool::_format_elapsed_time` — `core/_rtd_library:18186`
- `tool::_compress_selected_items` — `core/_rtd_library:18215`
- `tool::compress_all_items_here` — `core/_rtd_library:18260`
- `tool::compress_provided_items` — `core/_rtd_library:18331`
- `tool::recompress_all_items_in_folder` — `core/_rtd_library:18375`
- `tool::recompress_provided_items` — `core/_rtd_library:18454`
- `tool::up_2_date` — `core/_rtd_library:18520`
- `tool::test_iso_boot_media` — `core/_rtd_library:18561`
- `ssh::ensure_user_ssh_key` — `core/_rtd_library:18736`
- `ssh::ensure_key_installed_on_remote` — `core/_rtd_library:18805`
- `security::encrypt_disk_with_luks` — `core/_rtd_library:18889`
- `disk::reencrypt_device` — `core/_rtd_library:19017`
- `security::enable_firewall` — `core/_rtd_library:19165`
- `security::check_if_password_pOwned` — `core/_rtd_library:19296`
- `security::scan_for_malware` — `core/_rtd_library:19348`
- `security::change_disk_pass` — `core/_rtd_library:19432`
- `security::harden_ubuntu` — `core/_rtd_library:19457`
- `security::configure_clamav` — `core/_rtd_library:19537`
- `security::configure_fail2ban` — `core/_rtd_library:19625`
- `security::configure_rkhunter` — `core/_rtd_library:19734`
- `security::configure_auditd` — `core/_rtd_library:19815`
- `security::configure_auditd::ensure_audit_rules_dir` — `core/_rtd_library:19851`
- `security::sysctl_hardening` — `core/_rtd_library:19894`
- `security::secure_password_policy` — `core/_rtd_library:19986`
- `security::install_AIDE` — `core/_rtd_library:20040`
- `security::ensure_admin` — `core/_rtd_library:20085`
- `software::package_kit::add_package` — `core/_rtd_library:20323`
- `software::package_kit::remove_package` — `core/_rtd_library:20380`
- `software::list_bundles` — `core/_rtd_library:20407`
- `software::ensure_gnome_software_store_available` — `core/_rtd_library:20471`
- `software::refresh_flatpak_desktop_registration` — `core/_rtd_library:20530`
- `software::ensure_flatpak_package_managment` — `core/_rtd_library:20649`
- `software::enable_extra_repos` — `core/_rtd_library:20748`
- `software::offer_reboot_if_required` — `core/_rtd_library:20814`
- `software::updates_installed_today::native` — `core/_rtd_library:20928`
- `software::updates_installed_today::snap` — `core/_rtd_library:20981`
- `software::updates_installed_today::flatpak` — `core/_rtd_library:20998`
- `software::_flatpak_cmd` — `core/_rtd_library:21018`
- `software::_flatpak_filter_advisories` — `core/_rtd_library:21087`
- `software::update_flatpaks` — `core/_rtd_library:21144`
- `software::flatpak_list_eol_apps` — `core/_rtd_library:21244`
- `software::report_updates_installed_today` — `core/_rtd_library:21277`
- `software::show_updates_installed_today` — `core/_rtd_library:21306`
- `software::_update_native_packages` — `core/_rtd_library:21333`
- `software::_update_apt_packages` — `core/_rtd_library:21371`
- `software::_update_channel` — `core/_rtd_library:21398`
- `software::_update_progress` — `core/_rtd_library:21423`
- `software::update_system_txt` — `core/_rtd_library:21441`
- `software::update_all_ui` — `core/_rtd_library:21469`
- `software::from_flathub.org` — `core/_rtd_library:21527`
- `software::from_snapcraft.io` — `core/_rtd_library:21656`
- `software::from_snapcraft.io::_cleanup_tmp` — `core/_rtd_library:21707`
- `software::from_snapcraft.io::_install_snap` — `core/_rtd_library:21715`
- `software::add_software_task` — `core/_rtd_library:21817`
- `software::ensure_restricted_codecs` — `core/_rtd_library:21845`
- `software::vendor_download_and_install` — `core/_rtd_library:21880`
- `fetch_file` — `core/_rtd_library:21900`
- `software::is_native_package_available` — `core/_rtd_library:21971`
- `InstallSoftwareFromRepo` — `core/_rtd_library:22065`
- `display_message` — `core/_rtd_library:22089`
- `software::determine_package_name_from_dnf_command` — `core/_rtd_library:22114`
- `software::determine_package_name_from_cmd` — `core/_rtd_library:22137`
- `software::add_native_package` — `core/_rtd_library:22204`
- `software::native_management_availability_check` — `core/_rtd_library:22368`
- `software::ensure_snap_package_managment` — `core/_rtd_library:22444`
- `software::zypper_add_repo` — `core/_rtd_library:22610`
- `software::is_native_package_installed` — `core/_rtd_library:22670`
- `software::set_install_command` — `core/_rtd_library:22762`
- `software::add_gnome_extensions` — `core/_rtd_library:22829`
- `software::check_native_package_dependency` — `core/_rtd_library:22922`
- `software::rtd_ppa_checker` — `core/_rtd_library:23005`
- `software::remove_native_software_package` — `core/_rtd_library:23065`
- `system::determine_logfile` — `core/_rtd_library:23161`
- `system::log_item` — `core/_rtd_library:23287`
- `software::update_system` — `core/_rtd_library:23319`
- `display_software_installation_choices_gtk` — `core/_rtd_library:23332`
- `software::display_bundle_install_choices_gtk` — `core/_rtd_library:23365`
- `run_bundle_install` — `core/_rtd_library:23473`
- `software::display_bundle_removal_choices_gtk` — `core/_rtd_library:23531`
- `run_bundle_uninstall` — `core/_rtd_library:23606`
- `rtd_server_setup_choices_services` — `core/_rtd_library:23642`
- `rtd_server_setup_choices_productivity` — `core/_rtd_library:23732`
- `oem::setup_choices_server` — `core/_rtd_library:23799`
- `debian::download_iso` — `core/_rtd_library:23830`
- `oem::task::iso::resolve_fedora_iso` — `core/_rtd_library:23928`
- `oem::task::iso::verify_fedora_iso` — `core/_rtd_library:24165`
- `fedora::download_iso` — `core/_rtd_library:24233`
- `oem::task::iso::resolve_opensuse_iso` — `core/_rtd_library:24355`
- `oem::task::iso::verify_opensuse_iso` — `core/_rtd_library:24549`
- `opensuse::download_iso` — `core/_rtd_library:24628`
- `ubuntu::enable_plymouth_theme` — `core/_rtd_library:24727`
- `ubuntu::get_target_version` — `core/_rtd_library:24789`
- `ubuntu::get_latest_release_version` — `core/_rtd_library:25046`
- `ubuntu::download_iso` — `core/_rtd_library:25116`
- `macoskvm::normalize_installer_version` — `core/_rtd_library:25221`
- `macoskvm::normalize_modern_installer_version` — `core/_rtd_library:25253`
- `macoskvm::is_modern_installer_version` — `core/_rtd_library:25281`
- `macoskvm::version_label` — `core/_rtd_library:25295`
- `macoskvm::check_modern_host_requirements` — `core/_rtd_library:25320`
- `macoskvm::ensure_installer_dependencies` — `core/_rtd_library:25368`
- `macoskvm::ensure_vm_dependencies` — `core/_rtd_library:25410`
- `macoskvm::stage_boot_assets` — `core/_rtd_library:25499`
- `macoskvm::ensure_system_disk` — `core/_rtd_library:25690`
- `macoskvm::fetch_modern_installer_image` — `core/_rtd_library:25766`
- `macoskvm::fetch_installer_image` — `core/_rtd_library:25907`
- `macoskvm::define_vm` — `core/_rtd_library:26089`
- `macoskvm::prepare_host` — `core/_rtd_library:26448`
- `kvm::util::validate_vm_name` — `core/_rtd_library:26728`
- `kvm::util::set_vm_name` — `core/_rtd_library:26749`
- `kvm::util::config_label` — `core/_rtd_library:26879`
- `kvm::util::read_common_options` — `core/_rtd_library:26920`
- `kvm::util::read_distro_options` — `core/_rtd_library:27044`
- `kvm::util::read_distro_options::process_all_params` — `core/_rtd_library:27116`
- `kvm::get_vm_config_preferences` — `core/_rtd_library:27435`
- `kvm::get_vm_size_preferences` — `core/_rtd_library:27621`
- `kvm::get_kali_iso` — `core/_rtd_library:27797`
- `mint::get_mint_lmde_iso` — `core/_rtd_library:27896`
- `kvm::get_almalinux_boot_iso` — `core/_rtd_library:27955`
- `kvm::get_fedora_workstation_iso` — `core/_rtd_library:28043`
- `kvm::get_zorin_iso` — `core/_rtd_library:28096`
- `kvm__get_zorin_iso__get_latest_directory` — `core/_rtd_library:28137`
- `kvm__get_zorin_iso__get_highest_version_file` — `core/_rtd_library:28157`
- `kvm__get_zorin_iso__download_file` — `core/_rtd_library:28180`
- `kvm::mount_local_folder_to_guest` — `core/_rtd_library:28365`
- `kvm::create_expanding_vm_hardisk` — `core/_rtd_library:28510`
- `kvm::wait_for_domain_definition` — `core/_rtd_library:28589`
- `kvm::wait_for_domain_start` — `core/_rtd_library:28637`
- `kvm::cleanup_unused_qcow_images` — `core/_rtd_library:28713`
- `kvm::cleanup_virtual_floppy_images` — `core/_rtd_library:28814`
- `kvm::make_vm_now_from_fedora_org` — `core/_rtd_library:28885`
- `kvm::make_vm_now_from_redhat_com` — `core/_rtd_library:29081`
- `kvm::make_vm_now_from_opensuse_org` — `core/_rtd_library:29235`
- `kvm::make_vm_now_from_debian_org` — `core/_rtd_library:29375`
- `kvm::make_vm_now_from_kali_org` — `core/_rtd_library:29561`
- `kvm::make_vm_now_from_zorin` — `core/_rtd_library:29691`
- `kvm::make_vm_now_from_ubuntu_com` — `core/_rtd_library:29896`
- `kvm::make_vm_now_from_microsoft` — `core/_rtd_library:30380`
- `kvm::backup_all_running_vm` — `core/_rtd_library:30664`
- `kvm::backup_all_running_vm::do_vm_backup` — `core/_rtd_library:30689`
- `kvm::template_metadata_dir` — `core/_rtd_library:30781`
- `kvm::template_metadata_safe_name` — `core/_rtd_library:30785`
- `kvm::template_metadata_json_escape` — `core/_rtd_library:30793`
- `kvm::template_metadata_path` — `core/_rtd_library:30803`
- `kvm::template_metadata_write` — `core/_rtd_library:30808`
- `kvm::template_metadata_read_label` — `core/_rtd_library:30855`
- `kvm::clone_template_vm::_build_customize_args` — `core/_rtd_library:30886`
- `kvm::clone_template_vm::_format_name_component` — `core/_rtd_library:30949`
- `kvm::clone_template_vm::_display_template_label` — `core/_rtd_library:30978`
- `kvm::clone_template_vm::_remove_install_media_from_config` — `core/_rtd_library:31004`
- `kvm::clone_template_vm::_clone_from_category` — `core/_rtd_library:31078`
- `kvm::clone_server_template_vm` — `core/_rtd_library:31351`
- `kvm::clone_vdi_template_vm` — `core/_rtd_library:31381`
- `kvm::cicd::_render_extra_vars` — `core/_rtd_library:31411`
- `kvm::cicd::_render_user_data` — `core/_rtd_library:31451`
- `kvm::cicd::_render_meta_data` — `core/_rtd_library:31494`
- `kvm::cicd::_create_nocloud_iso` — `core/_rtd_library:31511`
- `kvm::cicd::configure_vm_with_ansible_pull` — `core/_rtd_library:31543`
- `whonix::init_context` — `core/_rtd_library:31700`
- `whonix::version_ge` — `core/_rtd_library:31747`
- `whonix::current_vm_version` — `core/_rtd_library:31766`
- `whonix::discover_bundle` — `core/_rtd_library:31790`
- `whonix::prepare_workdir` — `core/_rtd_library:31830`
- `whonix::download_with_verify` — `core/_rtd_library:31852`
- `whonix::download_bundle` — `core/_rtd_library:31887`
- `whonix::extract_archive` — `core/_rtd_library:31907`
- `whonix::detect_image_owner` — `core/_rtd_library:31952`
- `whonix::stage_images` — `core/_rtd_library:31977`
- `whonix::ensure_networks_defined` — `core/_rtd_library:32011`
- `whonix::ensure_networks_running` — `core/_rtd_library:32049`
- `whonix::add_extra_workstation` — `core/_rtd_library:32073`
- `whonix::define_vms` — `core/_rtd_library:32103`
- `whonix::maybe_skip_install` — `core/_rtd_library:32172`
- `template::preseed_cfg::early_command` — `core/_rtd_library:32263`
- `template::preseed_cfg::main` — `core/_rtd_library:32338`
- `template::preseed_cfg::auto_disk_layout` — `core/_rtd_library:32561`
- `template::preseed_cfg::expert_recipe` — `core/_rtd_library:32658`
- `template::preseed_cfg::late_command` — `core/_rtd_library:32723`
- `template::kickstart_cfg` — `core/_rtd_library:32877`
- `template::rtd_me_sh_cmd` — `core/_rtd_library:33110`
- `template::config_menu_cmd` — `core/_rtd_library:33307`
- `template::sysprep_unattend_xml` — `core/_rtd_library:33441`
- `template::autounattend_xml` — `core/_rtd_library:33506`
- `template::suse_bootstrap_stage` — `core/_rtd_library:33883`
- `template::AutoYast_xml` — `core/_rtd_library:33974`
- `template::Agama_json` — `core/_rtd_library:34193`
- `template::cloud_config` — `core/_rtd_library:34455`
- `template::minecraft_server_launcher` — `core/_rtd_library:34947`
- `term::set_colors` — `core/_rtd_library:35025`
- `pause::for_input` — `core/_rtd_library:35216`
- `pause::a_given_time` — `core/_rtd_library:35252`
- `write_host` — `core/_rtd_library:35305`
- `write_error` — `core/_rtd_library:35381`
- `write_warning` — `core/_rtd_library:35410`
- `write_status` — `core/_rtd_library:35440`
- `write_information` — `core/_rtd_library:35470`
- `library::__cache_dir` — `core/_rtd_library:35500`
- `library::__source_signature` — `core/_rtd_library:35516`
- `library::__read_documentation_source` — `core/_rtd_library:35524`
- `library::__desc_cache_file` — `core/_rtd_library:35537`
- `library::__load_desc_cache` — `core/_rtd_library:35546`
- `library::__save_desc_cache` — `core/_rtd_library:35578`
- `library::__build_header_desc_map` — `core/_rtd_library:35603`
- `library::__get_function_description` — `core/_rtd_library:35653`
- `library::list_loaded_internal_functions` — `core/_rtd_library:35663`
- `library::function_documentation` — `core/_rtd_library:35698`
- `library::show_devhelp` — `core/_rtd_library:35724`
- `library::show_devhelp_yad` — `core/_rtd_library:35761`
- `_rtd_devhelp_stop_children` — `core/_rtd_library:35768`
- `library::check_status` — `core/_rtd_library:35808`
- `library::is_ready` — `core/_rtd_library:35860`
- `library::apply_rtd_defaults` — `core/_rtd_library:35879`
- `library::envcheck_report` — `core/_rtd_library:35965`
- `library::list_loaded_software_functions` — `core/_rtd_library:36000`
- `library::list_deprecated_functions` — `core/_rtd_library:36057`
- `library::main` — `core/_rtd_library:36089`

### `core/_rtd_recipies.info`

- `recipe:_Internet_Browsing_Private` — `core/_rtd_recipies.info:232`
- `recipe:_Internet_Browsing_Corporate` — `core/_rtd_recipies.info:289`
- `recipe:_Virtualization:_Desktop_Software` — `core/_rtd_recipies.info:314`
- `recipe:_CLOUD:_Management_Options` — `core/_rtd_recipies.info:327`
- `recipe:_ADM:_Software_Stores` — `core/_rtd_recipies.info:353`
- `recipe:_Office:_3D_Printing` — `core/_rtd_recipies.info:378`
- `recipe:_Office:_CAD_Software_Options` — `core/_rtd_recipies.info:405`
- `recipe:_Office:_Standard_Apps` — `core/_rtd_recipies.info:435`
- `recipe:_Media:_Streaming_Apps` — `core/_rtd_recipies.info:464`
- `recipe:_Media:_Streaming_Servers` — `core/_rtd_recipies.info:503`
- `recipe:_Media:_Players` — `core/_rtd_recipies.info:514`
- `recipe:_Media:_Audio_Editing_Options` — `core/_rtd_recipies.info:539`
- `recipe:_Media:_Video_Editing` — `core/_rtd_recipies.info:569`
- `recipe:_Office:_Developer_Software` — `core/_rtd_recipies.info:620`
- `recipe:_ADM:_Compression_Tools` — `core/_rtd_recipies.info:653`
- `recipe:_Top_Curated_Games_for_Linux` — `core/_rtd_recipies.info:699`
- `recipe:_ADM:_System_Admin_Tools` — `core/_rtd_recipies.info:774`
- `recipe:_ADM:_Linux_Subsystem_for_Windows` — `core/_rtd_recipies.info:798`
- `recipe:_Media:_Digital_Art_and_Imaging` — `core/_rtd_recipies.info:830`
- `recipe:_OEM:_Restricted_Fonts` — `core/_rtd_recipies.info:857`
- `recipe:_SEC:_Secure_Communication_Options` — `core/_rtd_recipies.info:871`
- `recipe:_Office:_AI_Tools` — `core/_rtd_recipies.info:888`
- `recipe:_Office:_Collaboration_and_Communicaiton` — `core/_rtd_recipies.info:907`
- `recipe:_OEM:_Remove_non_western_latin_fonts` — `core/_rtd_recipies.info:930`
- `recipe:_SEC:_Password_Management` — `core/_rtd_recipies.info:938`
- `recipe:_SEC:_Secure_Storage` — `core/_rtd_recipies.info:948`
- `recipe:_SEC:_network_security` — `core/_rtd_recipies.info:956`
- `recipe:_SEC:_Proton_Suite_of_Ecrypted_Services` — `core/_rtd_recipies.info:968`
- `recipe:_SEC:_VPN_Software` — `core/_rtd_recipies.info:1018`
- `recipe:_ADM:_Advanced_Terminals` — `core/_rtd_recipies.info:1051`
- `recipe:_OEM:_Themes_and_Tweaks` — `core/_rtd_recipies.info:1059`
- `sudo` — `core/_rtd_recipies.info:1140`
- `recipe:_RDP:_Team_Viewer_Remote_Desktop` — `core/_rtd_recipies.info:1203`
- `recipe:_RDP:_Remmina_Remote_Desktop` — `core/_rtd_recipies.info:1225`
- `recipe:_RDP:_Chrome_Remote_Desktop` — `core/_rtd_recipies.info:1240`
- `recipe:_RDP:_Anydesk_Remote_Desktop` — `core/_rtd_recipies.info:1249`
- `recipe:_RDP:_RustDesk_Remote_Desktop` — `core/_rtd_recipies.info:1259`
- `recipe:_CLOUD:_MEGA_Cloud_Storage` — `core/_rtd_recipies.info:1269`
- `fetch_mega_file` — `core/_rtd_recipies.info:1291`
- `recipe:_CLOUD:_Dropbox_Cloud_Storage` — `core/_rtd_recipies.info:1344`
- `recipe:_RDP:_Citrix_App` — `core/_rtd_recipies.info:1366`
- `recipe:_Virtualization:_VirtualBox` — `core/_rtd_recipies.info:1389`

### `core/generate-repository-index.py`

- `git` — `core/generate-repository-index.py:72`
- `repository_paths` — `core/generate-repository-index.py:76`
- `is_text` — `core/generate-repository-index.py:92`
- `read_text` — `core/generate-repository-index.py:99`
- `kind_for` — `core/generate-repository-index.py:106`
- `declarations_for` — `core/generate-repository-index.py:127`
- `entrypoints_for` — `core/generate-repository-index.py:148`
- `markdown_escape` — `core/generate-repository-index.py:162`
- `main` — `core/generate-repository-index.py:166`

### `core/rtd-bootstrap-library.sh`

- `rtd::bootstrap_library` — `core/rtd-bootstrap-library.sh:3`
- `rtd::bootstrap_library::ok` — `core/rtd-bootstrap-library.sh:29`

### `core/rtd-bootstrap-progress-gtk.py`

- `sanitize_terminal_output` — `core/rtd-bootstrap-progress-gtk.py:91`
- `BootstrapProgressWindow` — `core/rtd-bootstrap-progress-gtk.py:96`
- `main` — `core/rtd-bootstrap-progress-gtk.py:340`

### `core/rtd-login-setup.sh`

- `rtd_login::greeting` — `core/rtd-login-setup.sh:6`
- `rtd_login::configure_xhost` — `core/rtd-login-setup.sh:80`

### `core/rtd-oem-enable-config.sh`

- `main` — `core/rtd-oem-enable-config.sh:80`
- `rtd_oem_enable::json_escape` — `core/rtd-oem-enable-config.sh:173`
- `rtd_oem_enable::template_workflow_supported` — `core/rtd-oem-enable-config.sh:183`
- `rtd_oem_enable::write_template_workflow_config` — `core/rtd-oem-enable-config.sh:200`
- `wisdom_quotes_setup` — `core/rtd-oem-enable-config.sh:223`
- `configure_motd` — `core/rtd-oem-enable-config.sh:251`
- `tty_login_banner` — `core/rtd-oem-enable-config.sh:256`

### `core/rtd-oem-linux-config.sh`

- `complete_setup` — `core/rtd-oem-linux-config.sh:109`
- `search_local` — `core/rtd-oem-linux-config.sh:158`
- `dependency_file` — `core/rtd-oem-linux-config.sh:187`
- `oem_linux_config` — `core/rtd-oem-linux-config.sh:220`
- `oem_first_login_bundle_manager` — `core/rtd-oem-linux-config.sh:277`

### `core/rtd-oem-macos-config.sh`

- `usage` — `core/rtd-oem-macos-config.sh:80`
- `write_log` — `core/rtd-oem-macos-config.sh:104`
- `write_status` — `core/rtd-oem-macos-config.sh:118`
- `write_ok` — `core/rtd-oem-macos-config.sh:120`
- `write_warning` — `core/rtd-oem-macos-config.sh:121`
- `write_error` — `core/rtd-oem-macos-config.sh:122`
- `run_cmd` — `core/rtd-oem-macos-config.sh:123`
- `run_shell` — `core/rtd-oem-macos-config.sh:133`
- `run_user_cmd` — `core/rtd-oem-macos-config.sh:143`
- `run_user_shell` — `core/rtd-oem-macos-config.sh:157`
- `run_privileged_cmd` — `core/rtd-oem-macos-config.sh:169`
- `command_exists` — `core/rtd-oem-macos-config.sh:181`
- `require_macos` — `core/rtd-oem-macos-config.sh:185`
- `detect_target_user` — `core/rtd-oem-macos-config.sh:194`
- `parse_args` — `core/rtd-oem-macos-config.sh:220`
- `initialize_log` — `core/rtd-oem-macos-config.sh:295`
- `ensure_command_line_tools` — `core/rtd-oem-macos-config.sh:307`
- `homebrew_bin` — `core/rtd-oem-macos-config.sh:321`
- `ensure_homebrew` — `core/rtd-oem-macos-config.sh:332`
- `install_homebrew_apps` — `core/rtd-oem-macos-config.sh:357`
- `apply_privacy_defaults` — `core/rtd-oem-macos-config.sh:389`
- `apply_ui_defaults` — `core/rtd-oem-macos-config.sh:409`
- `apply_firewall_defaults` — `core/rtd-oem-macos-config.sh:446`
- `find_rtd_wallpaper_dir` — `core/rtd-oem-macos-config.sh:463`
- `apply_rtd_wallpapers` — `core/rtd-oem-macos-config.sh:495`
- `cleanup_user_caches` — `core/rtd-oem-macos-config.sh:531`
- `restart_user_interface` — `core/rtd-oem-macos-config.sh:541`
- `complete_setup` — `core/rtd-oem-macos-config.sh:554`
- `main` — `core/rtd-oem-macos-config.sh:562`

### `core/rtd-oem-windows-setup-splash.ps1`

- `Test-SetupAdministrator` — `core/rtd-oem-windows-setup-splash.ps1:40`
- `Test-SetupVirtualMachine` — `core/rtd-oem-windows-setup-splash.ps1:46`
- `Start-SetupElevated` — `core/rtd-oem-windows-setup-splash.ps1:67`
- `New-SetupDefaultState` — `core/rtd-oem-windows-setup-splash.ps1:114`
- `ConvertTo-SetupStateHashtable` — `core/rtd-oem-windows-setup-splash.ps1:121`
- `Read-SetupState` — `core/rtd-oem-windows-setup-splash.ps1:142`
- `Test-SetupStateCompleted` — `core/rtd-oem-windows-setup-splash.ps1:162`
- `Save-SetupState` — `core/rtd-oem-windows-setup-splash.ps1:171`
- `Set-SetupStateCompleted` — `core/rtd-oem-windows-setup-splash.ps1:185`
- `Initialize-SetupTransportSecurity` — `core/rtd-oem-windows-setup-splash.ps1:199`
- `Assert-SetupPowerShellSyntax` — `core/rtd-oem-windows-setup-splash.ps1:204`
- `Resolve-SetupWorker` — `core/rtd-oem-windows-setup-splash.ps1:226`
- `Resolve-SetupBanner` — `core/rtd-oem-windows-setup-splash.ps1:288`
- `Update-PresetDescription` — `core/rtd-oem-windows-setup-splash.ps1:539`
- `Set-SetupStep` — `core/rtd-oem-windows-setup-splash.ps1:554`
- `Add-SetupOutput` — `core/rtd-oem-windows-setup-splash.ps1:595`
- `Invoke-ConfiguredLicenseActivation` — `core/rtd-oem-windows-setup-splash.ps1:611`
- `Invoke-SetupSysprep` — `core/rtd-oem-windows-setup-splash.ps1:635`
- `Read-SetupMarker` — `core/rtd-oem-windows-setup-splash.ps1:684`
- `Receive-SetupOutput` — `core/rtd-oem-windows-setup-splash.ps1:762`
- `Complete-SetupFrontend` — `core/rtd-oem-windows-setup-splash.ps1:776`
- `Start-SetupWorker` — `core/rtd-oem-windows-setup-splash.ps1:842`

### `core/rtd-oem-windows-setup.ps1`

- `New-RtdDefaultState` — `core/rtd-oem-windows-setup.ps1:106`
- `ConvertTo-RtdStateHashtable` — `core/rtd-oem-windows-setup.ps1:117`
- `Read-RtdSetupState` — `core/rtd-oem-windows-setup.ps1:138`
- `Save-RtdSetupState` — `core/rtd-oem-windows-setup.ps1:164`
- `Test-RtdStateCompleted` — `core/rtd-oem-windows-setup.ps1:175`
- `Set-RtdStateCompleted` — `core/rtd-oem-windows-setup.ps1:184`
- `Invoke-RtdDefaultOnce` — `core/rtd-oem-windows-setup.ps1:200`
- `Write-RtdLog` — `core/rtd-oem-windows-setup.ps1:238`
- `Write-RtdStep` — `core/rtd-oem-windows-setup.ps1:263`
- `Test-RtdAdmin` — `core/rtd-oem-windows-setup.ps1:279`
- `Start-RtdElevated` — `core/rtd-oem-windows-setup.ps1:287`
- `Get-RtdWindowsIdentity` — `core/rtd-oem-windows-setup.ps1:321`
- `Mount-RtdDefaultUserHive` — `core/rtd-oem-windows-setup.ps1:379`
- `Dismount-RtdDefaultUserHive` — `core/rtd-oem-windows-setup.ps1:405`
- `Initialize-RtdWindowsConfig` — `core/rtd-oem-windows-setup.ps1:426`
- `Set-RtdRegistryValue` — `core/rtd-oem-windows-setup.ps1:473`
- `Remove-RtdRegistryValue` — `core/rtd-oem-windows-setup.ps1:510`
- `Save-RtdWallpaper` — `core/rtd-oem-windows-setup.ps1:537`
- `Set-RtdCurrentUserWallpaper` — `core/rtd-oem-windows-setup.ps1:574`
- `Set-RtdDefaultUserWallpaper` — `core/rtd-oem-windows-setup.ps1:603`
- `Set-RtdWindowsWallpaper` — `core/rtd-oem-windows-setup.ps1:629`
- `Set-RtdServiceStartup` — `core/rtd-oem-windows-setup.ps1:640`
- `Disable-RtdScheduledTask` — `core/rtd-oem-windows-setup.ps1:667`
- `Disable-RtdWindowsTelemetry` — `core/rtd-oem-windows-setup.ps1:690`
- `Disable-RtdWindowsSuggestionsAndAds` — `core/rtd-oem-windows-setup.ps1:730`
- `Disable-RtdWindowsCopilotWidgetsChat` — `core/rtd-oem-windows-setup.ps1:783`
- `Disable-RtdWindowsBackgroundApps` — `core/rtd-oem-windows-setup.ps1:797`
- `Disable-RtdWindowsGaming` — `core/rtd-oem-windows-setup.ps1:811`
- `Disable-RtdWindowsOneDrive` — `core/rtd-oem-windows-setup.ps1:831`
- `Set-RtdWindowsPerformanceUi` — `core/rtd-oem-windows-setup.ps1:858`
- `Set-RtdWindowsCompatibilityBaseline` — `core/rtd-oem-windows-setup.ps1:876`
- `Set-RtdWindowsEdgePolicy` — `core/rtd-oem-windows-setup.ps1:948`
- `Optimize-RtdWindowsServices` — `core/rtd-oem-windows-setup.ps1:965`
- `Remove-RtdAppxPackagePattern` — `core/rtd-oem-windows-setup.ps1:1014`
- `Remove-RtdWindowsBloatApps` — `core/rtd-oem-windows-setup.ps1:1061`
- `Initialize-RtdChocolatey` — `core/rtd-oem-windows-setup.ps1:1120`
- `Install-RtdChocolateyPackage` — `core/rtd-oem-windows-setup.ps1:1163`
- `Get-RtdVirtualizationPlatform` — `core/rtd-oem-windows-setup.ps1:1210`
- `Resolve-RtdSecureDownloadUrl` — `core/rtd-oem-windows-setup.ps1:1246`
- `Get-RtdLatestVirtioGuestTools` — `core/rtd-oem-windows-setup.ps1:1277`
- `Assert-RtdInstallerFile` — `core/rtd-oem-windows-setup.ps1:1337`
- `Save-RtdInstallerDownload` — `core/rtd-oem-windows-setup.ps1:1383`
- `Invoke-RtdMsiInstall` — `core/rtd-oem-windows-setup.ps1:1464`
- `Get-RtdKvmGuestComponentStatus` — `core/rtd-oem-windows-setup.ps1:1492`
- `Start-RtdKvmGuestServices` — `core/rtd-oem-windows-setup.ps1:1503`
- `Install-RtdVirtioGuestTools` — `core/rtd-oem-windows-setup.ps1:1524`
- `Install-RtdVirtualizationGuestTools` — `core/rtd-oem-windows-setup.ps1:1593`
- `Install-RtdShutUp10` — `core/rtd-oem-windows-setup.ps1:1630`
- `Enable-RtdWindowsMediaPlayer` — `core/rtd-oem-windows-setup.ps1:1662`
- `Install-RtdWindowsSoftware` — `core/rtd-oem-windows-setup.ps1:1680`
- `Expand-RtdKmsArchive` — `core/rtd-oem-windows-setup.ps1:1725`
- `Test-RtdPowerShellScriptSyntax` — `core/rtd-oem-windows-setup.ps1:1785`
- `Resolve-RtdDodSecureDefaultsScript` — `core/rtd-oem-windows-setup.ps1:1823`
- `Invoke-RtdDodSecureDefaults` — `core/rtd-oem-windows-setup.ps1:1873`
- `Run-RtdWindowsMinimal` — `core/rtd-oem-windows-setup.ps1:1907`
- `Run-RtdWindowsAggressive` — `core/rtd-oem-windows-setup.ps1:1920`
- `Test-RtdPendingReboot` — `core/rtd-oem-windows-setup.ps1:1926`
- `Test-RtdSysprepRequirements` — `core/rtd-oem-windows-setup.ps1:1951`
- `Invoke-RtdSysprepReseal` — `core/rtd-oem-windows-setup.ps1:1992`
- `Complete-RtdWindowsConfig` — `core/rtd-oem-windows-setup.ps1:2036`

### `core/rtd-vm-template-finalize-linux.sh`

- `rtd_template_finalize::json_escape` — `core/rtd-vm-template-finalize-linux.sh:35`
- `rtd_template_finalize::supported` — `core/rtd-vm-template-finalize-linux.sh:45`
- `rtd_template_finalize::manual_instruction` — `core/rtd-vm-template-finalize-linux.sh:62`
- `rtd_template_finalize::full_software_update` — `core/rtd-vm-template-finalize-linux.sh:76`
- `rtd_template_finalize::run_with_progress_gui` — `core/rtd-vm-template-finalize-linux.sh:88`
- `rtd_template_finalize::run_finalization_tasks` — `core/rtd-vm-template-finalize-linux.sh:106`
- `rtd_template_finalize::configure_post_oobe_bundle_manager` — `core/rtd-vm-template-finalize-linux.sh:149`
- `rtd_template_finalize::configure_post_oobe_sudoers` — `core/rtd-vm-template-finalize-linux.sh:173`
- `rtd_template_finalize::disable_temporary_oem_autologin` — `core/rtd-vm-template-finalize-linux.sh:189`
- `rtd_template_finalize::scrub_oem_autologin` — `core/rtd-vm-template-finalize-linux.sh:197`
- `rtd_template_finalize::write_status` — `core/rtd-vm-template-finalize-linux.sh:245`
- `rtd_template_finalize::main` — `core/rtd-vm-template-finalize-linux.sh:266`

### `core/sync-module-bootstraps.py`

- `function_span` — `core/sync-module-bootstraps.py:13`
- `synchronize` — `core/sync-module-bootstraps.py:21`
- `main` — `core/sync-module-bootstraps.py:47`

### `core/tests/test_automated_kde.py`

- `AutomatedKdeTests` — `core/tests/test_automated_kde.py:22`

### `core/tests/test_cloud_config.py`

- `CloudConfigTests` — `core/tests/test_cloud_config.py:17`

### `core/tests/test_compression_recipe.py`

- `CompressionRecipeTests` — `core/tests/test_compression_recipe.py:10`

### `core/tests/test_debian_oem.py`

- `DebianOemTests` — `core/tests/test_debian_oem.py:13`

### `core/tests/test_fedora_oem.py`

- `FedoraOemTests` — `core/tests/test_fedora_oem.py:12`

### `core/tests/test_install_media_cleanup.py`

- `InstallMediaCleanupTests` — `core/tests/test_install_media_cleanup.py:17`

### `core/tests/test_iso_workspace_safety.py`

- `IsoWorkspaceSafetyTests` — `core/tests/test_iso_workspace_safety.py:14`

### `core/tests/test_library_deprecations.py`

- `LibraryDeprecationTests` — `core/tests/test_library_deprecations.py:8`

### `core/tests/test_library_gtk_native.py`

- `NativeGtkHelpTests` — `core/tests/test_library_gtk_native.py:21`

### `core/tests/test_library_help.py`

- `LibraryHelpTests` — `core/tests/test_library_help.py:13`

### `core/tests/test_library_loading.py`

- `LibraryFixture` — `core/tests/test_library_loading.py:19`
- `LibraryLoadingTests` — `core/tests/test_library_loading.py:57`

### `core/tests/test_library_logging.py`

- `LibraryLoggingTests` — `core/tests/test_library_logging.py:13`

### `core/tests/test_login_setup.py`

- `LoginSetupTests` — `core/tests/test_login_setup.py:18`

### `core/tests/test_media_resources.py`

- `MediaResourceTests` — `core/tests/test_media_resources.py:12`

### `core/tests/test_media_safety.py`

- `MediaSafetyTests` — `core/tests/test_media_safety.py:83`

### `core/tests/test_module_bootstrap.py`

- `ModuleBootstrapTests` — `core/tests/test_module_bootstrap.py:10`

### `core/tests/test_native_package_policy.py`

- `NativePackagePolicyTests` — `core/tests/test_native_package_policy.py:11`

### `core/tests/test_oem_handoff.py`

- `UbuntuOemHandoffTests` — `core/tests/test_oem_handoff.py:16`

### `core/tests/test_oem_themes.py`

- `library_function` — `core/tests/test_oem_themes.py:17`
- `OemThemeTests` — `core/tests/test_oem_themes.py:23`

### `core/tests/test_operation_results.py`

- `OperationResultTests` — `core/tests/test_operation_results.py:12`

### `core/tests/test_shared_workflows.py`

- `SharedWorkflowTests` — `core/tests/test_shared_workflows.py:10`

### `core/tests/test_support_ui.py`

- `SupportUI` — `core/tests/test_support_ui.py:15`

### `core/tests/test_suse_bootstrap.py`

- `SuseBootstrapTests` — `core/tests/test_suse_bootstrap.py:12`

### `core/tests/test_update_dialog_native.py`

- `NativeUpdateDialogTests` — `core/tests/test_update_dialog_native.py:19`

### `core/tests/test_update_results.py`

- `UpdateResultTests` — `core/tests/test_update_results.py:60`

### `core/tests/test_user_guides.py`

- `HandbookTests` — `core/tests/test_user_guides.py:19`

### `core/tests/test_vdi_lifecycle.py`

- `VdiLifecycleTests` — `core/tests/test_vdi_lifecycle.py:23`

### `core/tests/test_workflow_routes.py`

- `shell_function` — `core/tests/test_workflow_routes.py:19`
- `WorkflowRouteTests` — `core/tests/test_workflow_routes.py:27`

### `modules/Security-tool.mod/rtd-security-tool`

- `rtd::bootstrap_library` — `modules/Security-tool.mod/rtd-security-tool:77`
- `rtd::bootstrap_library::ok` — `modules/Security-tool.mod/rtd-security-tool:104`
- `security_menu` — `modules/Security-tool.mod/rtd-security-tool:163`
- `display_help` — `modules/Security-tool.mod/rtd-security-tool:233`
- `main` — `modules/Security-tool.mod/rtd-security-tool:243`

### `modules/Theme-Studio/rtd-theme-studio`

- `theme_studio::error` — `modules/Theme-Studio/rtd-theme-studio:14`
- `theme_studio::bootstrap_library` — `modules/Theme-Studio/rtd-theme-studio:16`
- `theme_studio::packages` — `modules/Theme-Studio/rtd-theme-studio:31`
- `theme_studio::user_theme_schema_needs_repair` — `modules/Theme-Studio/rtd-theme-studio:58`
- `theme_studio::missing_capabilities` — `modules/Theme-Studio/rtd-theme-studio:76`
- `theme_studio::missing_packages` — `modules/Theme-Studio/rtd-theme-studio:94`
- `theme_studio::manual_instructions` — `modules/Theme-Studio/rtd-theme-studio:104`
- `theme_studio::install_dependencies` — `modules/Theme-Studio/rtd-theme-studio:121`
- `theme_studio::confirm_install` — `modules/Theme-Studio/rtd-theme-studio:152`
- `theme_studio::ensure_dependencies` — `modules/Theme-Studio/rtd-theme-studio:165`
- `theme_studio::main` — `modules/Theme-Studio/rtd-theme-studio:205`

### `modules/Theme-Studio/studio.py`

- `StudioError` — `modules/Theme-Studio/studio.py:32`
- `atomic_json` — `modules/Theme-Studio/studio.py:36`
- `read_json` — `modules/Theme-Studio/studio.py:50`
- `run` — `modules/Theme-Studio/studio.py:59`
- `catalog` — `modules/Theme-Studio/studio.py:72`
- `looks` — `modules/Theme-Studio/studio.py:76`
- `extract_archive` — `modules/Theme-Studio/studio.py:98`
- `copy_assets` — `modules/Theme-Studio/studio.py:143`
- `normalize_build_links` — `modules/Theme-Studio/studio.py:195`
- `Settings` — `modules/Theme-Studio/studio.py:211`
- `Studio` — `modules/Theme-Studio/studio.py:297`
- `quote` — `modules/Theme-Studio/studio.py:828`
- `terminal` — `modules/Theme-Studio/studio.py:832`
- `main` — `modules/Theme-Studio/studio.py:880`

### `modules/Theme-Studio/studio_gtk.py`

- `thumbnail_texture` — `modules/Theme-Studio/studio_gtk.py:7`
- `create_application` — `modules/Theme-Studio/studio_gtk.py:22`
- `launch` — `modules/Theme-Studio/studio_gtk.py:330`

### `modules/Theme-Studio/tests/test_launcher_dependencies.py`

- `function` — `modules/Theme-Studio/tests/test_launcher_dependencies.py:13`
- `LauncherDependencyTests` — `modules/Theme-Studio/tests/test_launcher_dependencies.py:19`

### `modules/Theme-Studio/tests/test_preview_memory.py`

- `PreviewMemoryTests` — `modules/Theme-Studio/tests/test_preview_memory.py:24`

### `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer`

- `repair_extension_schemas` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:37`
- `usage_guide` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:94`
- `enable_extension` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:120`
- `extract_extension` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:131`
- `install_version` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:141`
- `move_file` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:155`
- `download_version` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:162`
- `check_version_availability` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:188`
- `select_version` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:220`
- `get_other_version` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:240`
- `extract_info` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:252`
- `download_info` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:267`
- `extract_comments` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:295`
- `download_comments` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:319`
- `search_help` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:345`
- `load_content` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:364`
- `restart_shell` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:385`
- `interactive_search` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:393`
- `get_info_from_id` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:525`
- `get_extension` — `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer:534`

### `modules/light-weight-office-games.mod/rtd-light-weight-office-games`

- `write_information` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:153`
- `write_warning` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:154`
- `write_error` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:155`
- `system::log_item` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:156`
- `rtd::bootstrap_library` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:157`
- `rtd::bootstrap_library::ok` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:183`
- `usage` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:244`
- `parse_args` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:265`
- `ui_message` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:306`
- `office_games::cleanup` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:323`
- `office_games::handle_signal` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:333`
- `detect_ui_tool` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:339`
- `confirm_ui_tool_installation` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:372`
- `install_ui_dependency` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:397`
- `install_requested_ui_tool` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:410`
- `flatpak_capability_is_present` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:423`
- `confirm_flatpak_capability_setup` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:430`
- `show_flatpak_setup_progress` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:453`
- `setup_flatpak_capability_as_admin` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:471`
- `ensure_flatpak_capability_for_installer` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:479`
- `show_welcome` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:503`
- `choose_scope` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:523`
- `select_games` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:587`
- `install_games` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:626`
- `office_games::log_progress_output` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:671`
- `show_progress` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:679`
- `build_install_summary` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:700`
- `main` — `modules/light-weight-office-games.mod/rtd-light-weight-office-games:737`

### `modules/macos-kvm.mod/macos-kvm-gtk.py`

- `combo` — `modules/macos-kvm.mod/macos-kvm-gtk.py:94`
- `entry` — `modules/macos-kvm.mod/macos-kvm-gtk.py:102`
- `spin` — `modules/macos-kvm.mod/macos-kvm-gtk.py:108`
- `switch` — `modules/macos-kvm.mod/macos-kvm-gtk.py:115`
- `sanitize_terminal_output` — `modules/macos-kvm.mod/macos-kvm-gtk.py:122`
- `MacOSKvmWindow` — `modules/macos-kvm.mod/macos-kvm-gtk.py:127`
- `main` — `modules/macos-kvm.mod/macos-kvm-gtk.py:495`

### `modules/macos-kvm.mod/rtd-macos-kvm`

- `die` — `modules/macos-kvm.mod/rtd-macos-kvm:41`
- `rtd::bootstrap_library` — `modules/macos-kvm.mod/rtd-macos-kvm:50`
- `rtd::bootstrap_library::ok` — `modules/macos-kvm.mod/rtd-macos-kvm:76`
- `usage` — `modules/macos-kvm.mod/rtd-macos-kvm:130`
- `doctor` — `modules/macos-kvm.mod/rtd-macos-kvm:181`
- `main` — `modules/macos-kvm.mod/rtd-macos-kvm:240`

### `modules/macos-kvm.mod/rtd-macos-kvm-gui`

- `die` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:72`
- `warn` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:78`
- `info` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:83`
- `ensure_graphical_session` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:88`
- `rtd::bootstrap_library` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:106`
- `rtd::bootstrap_library::ok` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:132`
- `gtk_frontend_ready` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:186`
- `install_python_gtk_dependencies` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:193`
- `ensure_python_gtk_frontend` — `modules/macos-kvm.mod/rtd-macos-kvm-gui:216`

### `modules/minecraft-server-manager.mod/rtd-minecraft-server`

- `dialog::clear_screen` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:47`
- `dialog` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:62`
- `check_dependencies` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:82`
- `install_software` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:103`
- `setup_minecraft_root` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:123`
- `run_minecraft_server_manager` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:141`
- `check_java` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:171`
- `find_active_network_interface` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:184`
- `minecraft_update` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:192`
- `announce.py` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:231`
- `start.sh` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:283`
- `update_gamemode` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:310`
- `server.properties` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:375`
- `eula.txt` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:427`
- `filetowrite.txt` — `modules/minecraft-server-manager.mod/rtd-minecraft-server:438`

### `modules/nordvpn-manager.mod/rtd-nordvpn`

- `set_colors` — `modules/nordvpn-manager.mod/rtd-nordvpn:58`
- `dialog::clear_screen` — `modules/nordvpn-manager.mod/rtd-nordvpn:61`
- `dialog` — `modules/nordvpn-manager.mod/rtd-nordvpn:76`
- `check_menu_availability` — `modules/nordvpn-manager.mod/rtd-nordvpn:98`
- `err_no_menu_system_found` — `modules/nordvpn-manager.mod/rtd-nordvpn:112`
- `install_software` — `modules/nordvpn-manager.mod/rtd-nordvpn:126`
- `err_nordvpn_install` — `modules/nordvpn-manager.mod/rtd-nordvpn:147`
- `err_no_menu_system_available` — `modules/nordvpn-manager.mod/rtd-nordvpn:155`
- `check_if_first_run` — `modules/nordvpn-manager.mod/rtd-nordvpn:165`
- `watch_vpn_connection` — `modules/nordvpn-manager.mod/rtd-nordvpn:179`
- `status_cycle` — `modules/nordvpn-manager.mod/rtd-nordvpn:183`
- `_cleanup` — `modules/nordvpn-manager.mod/rtd-nordvpn:192`
- `select_country_to_tunnel_to` — `modules/nordvpn-manager.mod/rtd-nordvpn:197`
- `run_nordvpn` — `modules/nordvpn-manager.mod/rtd-nordvpn:238`

### `modules/oem-app-runner.mod/rtd-oem-app-runner`

- `rtd::bootstrap_library` — `modules/oem-app-runner.mod/rtd-oem-app-runner:72`
- `rtd::bootstrap_library::ok` — `modules/oem-app-runner.mod/rtd-oem-app-runner:100`
- `oem::refresh_apps` — `modules/oem-app-runner.mod/rtd-oem-app-runner:154`
- `oem::run_payload` — `modules/oem-app-runner.mod/rtd-oem-app-runner:171`
- `internal::chk_param_payload` — `modules/oem-app-runner.mod/rtd-oem-app-runner:254`
- `display::help` — `modules/oem-app-runner.mod/rtd-oem-app-runner:275`
- `display::oem_program_list` — `modules/oem-app-runner.mod/rtd-oem-app-runner:302`

### `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager`

- `rtd::bootstrap_library` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:99`
- `rtd::bootstrap_library::ok` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:126`
- `bm2::log` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:186`
- `bm2::trim` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:194`
- `bm2::ensure_yad` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:201`
- `bm2::ensure_admin` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:210`
- `bm2::completed_file` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:219`
- `bm2::category_for_bundle` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:225`
- `bm2::display_name_for_bundle` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:236`
- `bm2::source_summary_for_bundle` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:247`
- `bm2::count_zformat_records` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:266`
- `bm2::build_list_args` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:275`
- `bm2::build_installed_list_args` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:311`
- `bm2::show_about` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:342`
- `bm2::dashboard` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:350`
- `bm2::select_bundles` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:378`
- `bm2::show_installed` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:417`
- `bm2::progress_dialog` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:443`
- `bm2::install_bundles` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:457`
- `bm2::default_installable_bundles` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:495`
- `bm2::install_default_bundles_noninteractive` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:518`
- `bm2::remove_bundles` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:565`
- `bm2::summary` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:601`
- `bm2::help` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:621`
- `bm2::main` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager:643`

### `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy`

- `rtd::bootstrap_library` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:149`
- `rtd::bootstrap_library::ok` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:177`
- `system::ExecStart` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:231`
- `system::ExecStart::help` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:365`
- `system::open_url_in_browser` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:395`
- `main` — `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy:464`

### `modules/oem-system-admin.mod/rtd-7z-all-files-here`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-all-files-here:132`

### `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here:132`

### `modules/oem-system-admin.mod/rtd-7z-encrypt-this`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:53`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:79`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-encrypt-this:133`

### `modules/oem-system-admin.mod/rtd-7z-this`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-7z-this:56`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-7z-this:82`
- `local_help` — `modules/oem-system-admin.mod/rtd-7z-this:136`

### `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem:76`

### `modules/oem-system-admin.mod/rtd-burniso`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-burniso:48`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-burniso:74`

### `modules/oem-system-admin.mod/rtd-clear-zombie`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-clear-zombie:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-clear-zombie:76`
- `local_help` — `modules/oem-system-admin.mod/rtd-clear-zombie:130`

### `modules/oem-system-admin.mod/rtd-clear_iptables`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-clear_iptables:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-clear_iptables:76`

### `modules/oem-system-admin.mod/rtd-configure-huion`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-configure-huion:49`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-configure-huion:75`
- `local_help` — `modules/oem-system-admin.mod/rtd-configure-huion:129`

### `modules/oem-system-admin.mod/rtd-deb-cleanup`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-deb-cleanup:60`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-deb-cleanup:86`
- `rtd_oem_clean_deb` — `modules/oem-system-admin.mod/rtd-deb-cleanup:140`
- `local_help` — `modules/oem-system-admin.mod/rtd-deb-cleanup:168`
- `conditional_run` — `modules/oem-system-admin.mod/rtd-deb-cleanup:193`

### `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:49`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:75`
- `local_help` — `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs:129`

### `modules/oem-system-admin.mod/rtd-get-Windows-product-key`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-get-Windows-product-key:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-get-Windows-product-key:76`

### `modules/oem-system-admin.mod/rtd-internet-location`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-internet-location:49`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-internet-location:75`
- `local_help` — `modules/oem-system-admin.mod/rtd-internet-location:129`

### `modules/oem-system-admin.mod/rtd-join-avi`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-join-avi:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-join-avi:77`
- `local_help` — `modules/oem-system-admin.mod/rtd-join-avi:131`
- `rtd_join_avis` — `modules/oem-system-admin.mod/rtd-join-avi:171`

### `modules/oem-system-admin.mod/rtd-make-bootable-cd`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:69`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:95`
- `cancelled` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:149`
- `exit_on_error` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:154`
- `expand_user_path` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:159`
- `prompt_yes_no_or_exit` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:175`
- `prompt_input` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:186`
- `directory_has_entries` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:199`
- `require_file` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:205`
- `check_environment` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:211`
- `get_task_information` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:270`
- `warn_deprecated` — `modules/oem-system-admin.mod/rtd-make-bootable-cd:297`

### `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive:76`

### `modules/oem-system-admin.mod/rtd-make-swap`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-make-swap:49`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-make-swap:75`

### `modules/oem-system-admin.mod/rtd-malware-scan`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-malware-scan:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-malware-scan:78`
- `local_help` — `modules/oem-system-admin.mod/rtd-malware-scan:132`

### `modules/oem-system-admin.mod/rtd-malware-scan-HOME`

- `log_info` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:67`
- `log_warn` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:75`
- `log_error` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:83`
- `usage` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:91`
- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:118`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:144`
- `prompt_text` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:198`
- `resolve_invoking_user` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:214`
- `parse_args` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:233`
- `ensure_clamav` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:274`
- `run_freshclam` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:286`
- `validate_inputs` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:300`
- `build_scan_opts` — `modules/oem-system-admin.mod/rtd-malware-scan-HOME:335`

### `modules/oem-system-admin.mod/rtd-mv`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-mv:56`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-mv:82`
- `file_mover` — `modules/oem-system-admin.mod/rtd-mv:185`
- `build_file_list` — `modules/oem-system-admin.mod/rtd-mv:205`
- `move_file_list` — `modules/oem-system-admin.mod/rtd-mv:217`
- `display_help` — `modules/oem-system-admin.mod/rtd-mv:234`

### `modules/oem-system-admin.mod/rtd-netuse`

- `sanitize_args_for_log` — `modules/oem-system-admin.mod/rtd-netuse:75`
- `require_option_value` — `modules/oem-system-admin.mod/rtd-netuse:103`
- `clear_screen` — `modules/oem-system-admin.mod/rtd-netuse:113`
- `usage` — `modules/oem-system-admin.mod/rtd-netuse:121`
- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-netuse:148`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-netuse:174`
- `prompt_text` — `modules/oem-system-admin.mod/rtd-netuse:228`
- `prompt_password` — `modules/oem-system-admin.mod/rtd-netuse:244`
- `parse_yes_no` — `modules/oem-system-admin.mod/rtd-netuse:266`
- `prompt_netuse_form` — `modules/oem-system-admin.mod/rtd-netuse:277`
- `parse_args` — `modules/oem-system-admin.mod/rtd-netuse:340`
- `resolve_defaults` — `modules/oem-system-admin.mod/rtd-netuse:381`
- `create_credential_file` — `modules/oem-system-admin.mod/rtd-netuse:405`
- `cleanup_credential_file` — `modules/oem-system-admin.mod/rtd-netuse:420`
- `require_sudo_credentials` — `modules/oem-system-admin.mod/rtd-netuse:425`
- `run_admin_command` — `modules/oem-system-admin.mod/rtd-netuse:443`
- `ensure_mount_dir` — `modules/oem-system-admin.mod/rtd-netuse:451`
- `list_shares` — `modules/oem-system-admin.mod/rtd-netuse:465`
- `mount_share` — `modules/oem-system-admin.mod/rtd-netuse:491`

### `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:80`
- `main_sh` — `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover:154`

### `modules/oem-system-admin.mod/rtd-on-notify-wait`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-on-notify-wait:66`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-on-notify-wait:92`

### `modules/oem-system-admin.mod/rtd-organize-everything`

- `dialog::clear_screen` — `modules/oem-system-admin.mod/rtd-organize-everything:71`
- `dialog` — `modules/oem-system-admin.mod/rtd-organize-everything:86`

### `modules/oem-system-admin.mod/rtd-ppa-checker`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-ppa-checker:50`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-ppa-checker:76`

### `modules/oem-system-admin.mod/rtd-restart-sound`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-restart-sound:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-restart-sound:77`

### `modules/oem-system-admin.mod/rtd-ssh-connection-list-local`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:52`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:78`
- `scan_local_net_ssh` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:132`
- `show_local_ssh_list` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:141`
- `get_remote_user` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:171`
- `configure_remote_user` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:184`
- `display_help` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:207`
- `parameter_check` — `modules/oem-system-admin.mod/rtd-ssh-connection-list-local:224`

### `modules/oem-system-admin.mod/rtd-unrar-all`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-unrar-all:51`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-unrar-all:76`
- `local_help` — `modules/oem-system-admin.mod/rtd-unrar-all:130`

### `modules/oem-system-admin.mod/rtd-xterm-sysconsole`

- `rtd::bootstrap_library` — `modules/oem-system-admin.mod/rtd-xterm-sysconsole:59`
- `rtd::bootstrap_library::ok` — `modules/oem-system-admin.mod/rtd-xterm-sysconsole:85`

### `modules/oem-system-update.mod/rtd-self-update`

- `rtd::bootstrap_library` — `modules/oem-system-update.mod/rtd-self-update:112`
- `rtd::bootstrap_library::ok` — `modules/oem-system-update.mod/rtd-self-update:138`
- `rtd::stage_powertools_update` — `modules/oem-system-update.mod/rtd-self-update:192`
- `rtd::cleanup_powertools_stage` — `modules/oem-system-update.mod/rtd-self-update:209`
- `rtd::register_updated_powertools` — `modules/oem-system-update.mod/rtd-self-update:215`
- `rtd::update_powertools_in_place` — `modules/oem-system-update.mod/rtd-self-update:226`
- `rtd::reinitialize_powertools` — `modules/oem-system-update.mod/rtd-self-update:265`
- `rtd::stage_themes_update` — `modules/oem-system-update.mod/rtd-self-update:317`
- `rtd::cleanup_themes_stage` — `modules/oem-system-update.mod/rtd-self-update:334`
- `rtd::update_themes_in_place` — `modules/oem-system-update.mod/rtd-self-update:340`
- `system::perform_powertools_update_linux` — `modules/oem-system-update.mod/rtd-self-update:374`
- `task_setup_rtd_basics` — `modules/oem-system-update.mod/rtd-self-update:420`
- `rtd_wait_for_internet_availability` — `modules/oem-system-update.mod/rtd-self-update:439`
- `do_update` — `modules/oem-system-update.mod/rtd-self-update:451`
- `oem_launch_me` — `modules/oem-system-update.mod/rtd-self-update:492`

### `modules/oem-system-update.mod/rtd-update-system`

- `script::help` — `modules/oem-system-update.mod/rtd-update-system:62`
- `script::config_notice` — `modules/oem-system-update.mod/rtd-update-system:118`
- `script::initialize_runtime` — `modules/oem-system-update.mod/rtd-update-system:123`
- `script::show_banner` — `modules/oem-system-update.mod/rtd-update-system:140`
- `main` — `modules/oem-system-update.mod/rtd-update-system:155`
- `rtd::bootstrap_library` — `modules/oem-system-update.mod/rtd-update-system:242`
- `rtd::bootstrap_library::ok` — `modules/oem-system-update.mod/rtd-update-system:268`
- `log_item` — `modules/oem-system-update.mod/rtd-update-system:322`
- `script::offer_remove_abandoned_flatpaks` — `modules/oem-system-update.mod/rtd-update-system:328`
- `update_me` — `modules/oem-system-update.mod/rtd-update-system:430`
- `config_me` — `modules/oem-system-update.mod/rtd-update-system:527`
- `setup_me` — `modules/oem-system-update.mod/rtd-update-system:538`

### `modules/oem-ventoy.mod/rtd-ventoy-usb`

- `rtd::bootstrap_library` — `modules/oem-ventoy.mod/rtd-ventoy-usb:59`
- `rtd::bootstrap_library::ok` — `modules/oem-ventoy.mod/rtd-ventoy-usb:85`
- `usage` — `modules/oem-ventoy.mod/rtd-ventoy-usb:139`
- `trace` — `modules/oem-ventoy.mod/rtd-ventoy-usb:183`
- `require_value` — `modules/oem-ventoy.mod/rtd-ventoy-usb:187`
- `set_default_dest` — `modules/oem-ventoy.mod/rtd-ventoy-usb:198`
- `require_dialog` — `modules/oem-ventoy.mod/rtd-ventoy-usb:210`
- `ui_notice` — `modules/oem-ventoy.mod/rtd-ventoy-usb:222`
- `ui_confirm` — `modules/oem-ventoy.mod/rtd-ventoy-usb:232`
- `normalize_device` — `modules/oem-ventoy.mod/rtd-ventoy-usb:246`
- `device_summary` — `modules/oem-ventoy.mod/rtd-ventoy-usb:259`
- `init_logging` — `modules/oem-ventoy.mod/rtd-ventoy-usb:293`
- `parse_args` — `modules/oem-ventoy.mod/rtd-ventoy-usb:302`
- `graphical_ventoy_frontend` — `modules/oem-ventoy.mod/rtd-ventoy-usb:386`
- `gtk_frontend_ready` — `modules/oem-ventoy.mod/rtd-ventoy-usb:400`
- `install_python_gtk_dependencies` — `modules/oem-ventoy.mod/rtd-ventoy-usb:405`
- `should_launch_gui` — `modules/oem-ventoy.mod/rtd-ventoy-usb:426`
- `launch_gui` — `modules/oem-ventoy.mod/rtd-ventoy-usb:453`
- `ui_select_action` — `modules/oem-ventoy.mod/rtd-ventoy-usb:468`
- `resolve_target_device` — `modules/oem-ventoy.mod/rtd-ventoy-usb:523`
- `build_setup_args` — `modules/oem-ventoy.mod/rtd-ventoy-usb:545`
- `build_confirm_message` — `modules/oem-ventoy.mod/rtd-ventoy-usb:560`
- `run_setup` — `modules/oem-ventoy.mod/rtd-ventoy-usb:594`
- `main` — `modules/oem-ventoy.mod/rtd-ventoy-usb:617`

### `modules/oem-ventoy.mod/ventoy-usb-gtk.py`

- `sanitize` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:59`
- `human_size` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:63`
- `removable_devices` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:76`
- `VentoyWindow` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:116`
- `main` — `modules/oem-ventoy.mod/ventoy-usb-gtk.py:578`

### `modules/rtd-ai-chat.mod/chatgpt.sh`

- `usage` — `modules/rtd-ai-chat.mod/chatgpt.sh:44`
- `handle_error` — `modules/rtd-ai-chat.mod/chatgpt.sh:97`
- `list_models` — `modules/rtd-ai-chat.mod/chatgpt.sh:107`
- `request_to_completions` — `modules/rtd-ai-chat.mod/chatgpt.sh:118`
- `request_to_image` — `modules/rtd-ai-chat.mod/chatgpt.sh:135`
- `request_to_chat` — `modules/rtd-ai-chat.mod/chatgpt.sh:150`
- `build_chat_context` — `modules/rtd-ai-chat.mod/chatgpt.sh:173`
- `escape` — `modules/rtd-ai-chat.mod/chatgpt.sh:181`
- `maintain_chat_context` — `modules/rtd-ai-chat.mod/chatgpt.sh:192`
- `build_user_chat_message` — `modules/rtd-ai-chat.mod/chatgpt.sh:210`
- `add_assistant_response_to_chat_message` — `modules/rtd-ai-chat.mod/chatgpt.sh:224`

### `modules/rtd-ai-chat.mod/rtd-ai-chat`

- `rtd::bootstrap_library` — `modules/rtd-ai-chat.mod/rtd-ai-chat:67`
- `rtd::bootstrap_library::ok` — `modules/rtd-ai-chat.mod/rtd-ai-chat:95`
- `rtd_ai_chat::usage` — `modules/rtd-ai-chat.mod/rtd-ai-chat:149`
- `rtd_ai_chat::parse_args` — `modules/rtd-ai-chat.mod/rtd-ai-chat:182`
- `rtd_ai_chat::load_configured_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:219`
- `rtd_ai_chat::save_default_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:230`
- `rtd_ai_chat::has_ollama` — `modules/rtd-ai-chat.mod/rtd-ai-chat:237`
- `rtd_ai_chat::ollama_responds` — `modules/rtd-ai-chat.mod/rtd-ai-chat:241`
- `rtd_ai_chat::install_ollama` — `modules/rtd-ai-chat.mod/rtd-ai-chat:246`
- `rtd_ai_chat::model_is_installed` — `modules/rtd-ai-chat.mod/rtd-ai-chat:272`
- `rtd_ai_chat::ensure_model` — `modules/rtd-ai-chat.mod/rtd-ai-chat:281`
- `rtd_ai_chat::resolve_chatgpt_fallback` — `modules/rtd-ai-chat.mod/rtd-ai-chat:288`
- `rtd_ai_chat::run_remote_fallback` — `modules/rtd-ai-chat.mod/rtd-ai-chat:299`
- `rtd_ai_chat::capture_stdin_prompt` — `modules/rtd-ai-chat.mod/rtd-ai-chat:319`
- `rtd_ai_chat::run_local` — `modules/rtd-ai-chat.mod/rtd-ai-chat:327`
- `rtd_ai_chat::main` — `modules/rtd-ai-chat.mod/rtd-ai-chat:356`

### `modules/rtd-check-sec.mod/rtd-check-sec`

- `version` — `modules/rtd-check-sec.mod/rtd-check-sec:110`
- `help` — `modules/rtd-check-sec.mod/rtd-check-sec:116`
- `command_exists` — `modules/rtd-check-sec.mod/rtd-check-sec:138`
- `root_privs` — `modules/rtd-check-sec.mod/rtd-check-sec:143`
- `isNumeric` — `modules/rtd-check-sec.mod/rtd-check-sec:152`
- `isString` — `modules/rtd-check-sec.mod/rtd-check-sec:157`
- `filecheck` — `modules/rtd-check-sec.mod/rtd-check-sec:162`
- `proccheck` — `modules/rtd-check-sec.mod/rtd-check-sec:216`
- `libcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:289`
- `aslrcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:304`
- `nxcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:343`
- `kernelcheck` — `modules/rtd-check-sec.mod/rtd-check-sec:352`
- `FS_libc_check` — `modules/rtd-check-sec.mod/rtd-check-sec:503`
- `FS_binary_check` — `modules/rtd-check-sec.mod/rtd-check-sec:515`
- `FS_comparison` — `modules/rtd-check-sec.mod/rtd-check-sec:528`
- `FS_summary` — `modules/rtd-check-sec.mod/rtd-check-sec:555`

### `modules/rtd-desktop-look-switcher.mod/rtd-desktop-look-switcher`

- `find_theme_manager` — `modules/rtd-desktop-look-switcher.mod/rtd-desktop-look-switcher:17`
- `show_help` — `modules/rtd-desktop-look-switcher.mod/rtd-desktop-look-switcher:27`

### `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks`

- `rtd::bootstrap_library` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:194`
- `rtd::bootstrap_library::ok` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:220`
- `checkbox_state` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:281`
- `gtk4_settings_file` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:289`
- `startup_sound_autostart_file` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:293`
- `show_gnome_session_required_notice` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:297`
- `gsettings_value_is` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:317`
- `compact_gvariant` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:327`
- `gsettings_compact_value_is` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:331`
- `gsettings_value_contains` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:341`
- `gtk4_setting_is` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:351`
- `gtk4_custom_theme_present` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:363`
- `dconf_key_unset` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:373`
- `terminal_profiles` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:380`
- `default_terminal_profile` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:384`
- `terminal_profile_schema` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:397`
- `tilix_expected_terminal_font` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:403`
- `terminal_profile_matches_defaults` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:411`
- `tilix_terminal_defaults_applied` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:425`
- `terminal_preferences_applied` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:443`
- `expected_extensions_list` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:457`
- `startup_sound_enabled` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:490`
- `overlay_folder_matches` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:498`
- `set_last_tweak_label` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:507`
- `tweak_is_applied` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:511`
- `initialize_menu_state` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:700`
- `capture_menu_selection` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:716`
- `sync_menu_state_from_selection` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:734`
- `show_gtk_menu` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:738`
- `profile_safe_name` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:779`
- `profile_path` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:786`
- `profile_exists` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:793`
- `valid_tweak_key` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:797`
- `reset_menu_selection` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:807`
- `prompt_profile_name` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:816`
- `show_profile_builder` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:832`
- `save_profile` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:865`
- `choose_profile` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:898`
- `load_profile` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:925`
- `delete_profile` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:947`
- `prompt_custom_gtk4_theme` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:961`
- `prompt_window_buttons_layout` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:989`
- `prompt_startup_sound_file` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1006`
- `run_function_checked` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1022`
- `apply_gsetting` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1034`
- `reset_gsetting` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1042`
- `reset_terminal_profile` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1049`
- `reset_tweak` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1066`
- `execute_tweak` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1209`
- `run_selected_tweaks` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1384`
- `print_status` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1480`
- `print_tweak_catalog` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1490`
- `print_profile_list` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1505`
- `apply_tweaks_cli` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1516`
- `set_tweak_state_cli` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1541`
- `apply_profile_cli` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1569`
- `gtk_frontend_ready` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1592`
- `launch_gtk_frontend` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1597`
- `main` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks:1610`

### `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks-gtk.py`

- `first_existing_path` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks-gtk.py:51`
- `Tweak` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks-gtk.py:67`
- `run_backend` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks-gtk.py:76`
- `safe_profile_name` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks-gtk.py:86`
- `TweakWindow` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks-gtk.py:90`
- `main` — `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks-gtk.py:638`

### `modules/rtd-vpn-router.mod/rtd-start-vpn-router`

- `usage` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:96`
- `rtd::bootstrap_library` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:135`
- `rtd::bootstrap_library::ok` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:161`
- `initialize_runtime_user` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:215`
- `initialize_script` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:223`
- `cleanup` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:254`
- `require_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:258`
- `install_software` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:264`
- `ensure_optional_package` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:268`
- `vendor_download_and_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:275`
- `install_systemd_service` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:281`
- `find_active_newtork_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:332`
- `derive_local_network` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:343`
- `find_active_bridge_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:358`
- `wait_for_vpn_interface` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:383`
- `setup_routing_for_vpn` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:398`
- `get_codename` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:454`
- `install_nordvpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:466`
- `ensure_mullvad_repo` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:482`
- `ensure_protonvpn_repo` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:498`
- `install_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:507`
- `detect_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:527`
- `protonvpn_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:548`
- `prompt_vpn_country` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:556`
- `connect_vpn_client` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:583`
- `check_menu_availability` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:622`
- `choose_vpn_to_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:632`
- `run_vpn` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:650`
- `ensure_monitor_tool` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:675`
- `write_monitor_readme` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:699`
- `append_monitor_log` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:719`
- `bandwidth_monitor_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:731`
- `process_monitor_command` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:741`
- `start_byobu_monitoring` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:749`
- `start_monitoring` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:769`
- `vpn_router_service_is_active` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:792`
- `monitor_existing_service_only` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:797`
- `start_existing_service_monitor` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:804`
- `err_vpn_install` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:813`
- `err_no_menu_system_available` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:823`
- `err_no_menu_system_found` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:831`
- `main` — `modules/rtd-vpn-router.mod/rtd-start-vpn-router:856`

### `modules/setup-whonix.mod/rtd-setup-whonix.sh`

- `die` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:42`
- `init_paths` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:52`
- `set_source_urls` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:58`
- `parse_args` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:67`
- `rtd::bootstrap_library` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:87`
- `rtd::bootstrap_library::ok` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:112`
- `ensure_deps` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:168`
- `add_user_groups` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:182`
- `start_default_net` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:195`
- `sanity_check` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:202`
- `main` — `modules/setup-whonix.mod/rtd-setup-whonix.sh:208`

### `modules/simple-support-tool.mod/rtd-simple-support-tool`

- `rtd::bootstrap_library` — `modules/simple-support-tool.mod/rtd-simple-support-tool:76`
- `rtd::bootstrap_library::ok` — `modules/simple-support-tool.mod/rtd-simple-support-tool:102`
- `rtd_support_widget` — `modules/simple-support-tool.mod/rtd-simple-support-tool:159`
- `rtd_support_dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:165`
- `rtd_support_select_ui` — `modules/simple-support-tool.mod/rtd-simple-support-tool:193`
- `dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:204`
- `dialog::ensure_menu_command` — `modules/simple-support-tool.mod/rtd-simple-support-tool:205`
- `rtd_ui::backend` — `modules/simple-support-tool.mod/rtd-simple-support-tool:206`
- `pause::for_input` — `modules/simple-support-tool.mod/rtd-simple-support-tool:207`
- `dialog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:217`
- `rtd_support_report` — `modules/simple-support-tool.mod/rtd-simple-support-tool:226`
- `rtd_support_execute` — `modules/simple-support-tool.mod/rtd-simple-support-tool:232`
- `rtd_support_console` — `modules/simple-support-tool.mod/rtd-simple-support-tool:242`
- `rtd_support_follow` — `modules/simple-support-tool.mod/rtd-simple-support-tool:254`
- `display_notice` — `modules/simple-support-tool.mod/rtd-simple-support-tool:284`
- `show_notice_on_fist_run` — `modules/simple-support-tool.mod/rtd-simple-support-tool:295`
- `rtd_setup_choices_cli_workstation` — `modules/simple-support-tool.mod/rtd-simple-support-tool:304`
- `rtd_support_media` — `modules/simple-support-tool.mod/rtd-simple-support-tool:363`
- `rtd::find_vm_tool` — `modules/simple-support-tool.mod/rtd-simple-support-tool:391`
- `show_manage_vm_gui` — `modules/simple-support-tool.mod/rtd-simple-support-tool:422`
- `rtd_support_summary` — `modules/simple-support-tool.mod/rtd-simple-support-tool:457`
- `rtd_support_information` — `modules/simple-support-tool.mod/rtd-simple-support-tool:469`
- `rtd_support_monitor` — `modules/simple-support-tool.mod/rtd-simple-support-tool:504`
- `rtd_support_ppa` — `modules/simple-support-tool.mod/rtd-simple-support-tool:532`
- `rtd_admin_prompt` — `modules/simple-support-tool.mod/rtd-simple-support-tool:552`
- `rtd_admin_run` — `modules/simple-support-tool.mod/rtd-simple-support-tool:560`
- `rtd_admin_select` — `modules/simple-support-tool.mod/rtd-simple-support-tool:571`
- `rtd_admin_rows` — `modules/simple-support-tool.mod/rtd-simple-support-tool:576`
- `rtd_admin_details` — `modules/simple-support-tool.mod/rtd-simple-support-tool:594`
- `rtd_admin_actions` — `modules/simple-support-tool.mod/rtd-simple-support-tool:620`
- `rtd_admin_browse` — `modules/simple-support-tool.mod/rtd-simple-support-tool:643`
- `rtd_admin_services` — `modules/simple-support-tool.mod/rtd-simple-support-tool:696`
- `rtd_admin_packages` — `modules/simple-support-tool.mod/rtd-simple-support-tool:701`
- `rtd_support_catalog` — `modules/simple-support-tool.mod/rtd-simple-support-tool:723`
- `rtd_support_dialog_menu` — `modules/simple-support-tool.mod/rtd-simple-support-tool:761`
- `rtd_support_dispatch` — `modules/simple-support-tool.mod/rtd-simple-support-tool:797`
- `show_main_menu` — `modules/simple-support-tool.mod/rtd-simple-support-tool:843`
- `rtd_support_session` — `modules/simple-support-tool.mod/rtd-simple-support-tool:864`
- `rtd_support_main` — `modules/simple-support-tool.mod/rtd-simple-support-tool:877`

### `modules/simple-support-tool.mod/support_menu.py`

- `clean` — `modules/simple-support-tool.mod/support_menu.py:47`
- `fit` — `modules/simple-support-tool.mod/support_menu.py:51`
- `move` — `modules/simple-support-tool.mod/support_menu.py:64`
- `Terminal` — `modules/simple-support-tool.mod/support_menu.py:74`
- `widget` — `modules/simple-support-tool.mod/support_menu.py:388`
- `main` — `modules/simple-support-tool.mod/support_menu.py:441`

### `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility`

- `software::vendor_download_and_install` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:112`
- `fetch_file` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:123`
- `steam::get_proton_ge_versions` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:147`
- `steam::install_proton_ge` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:162`
- `get_ge_proton` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:204`
- `steam::find_replays` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:307`
- `steam::load_replays` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:346`
- `steam::wot_manager_ui` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:384`
- `steam::install_steam` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:449`
- `steam::system::log_item` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:470`
- `rtd_say` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:519`
- `write_error` — `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility:542`

### `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility`

- `software::vendor_download_and_install` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:104`
- `fetch_file` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:115`
- `steam::get_proton_ge_versions` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:139`
- `steam::install_proton_ge` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:154`
- `get_ge_proton` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:196`
- `steam::find_replays` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:245`
- `steam::load_replays` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:269`
- `steam::wow_manager_ui` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:307`
- `steam::install_steam` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:372`
- `steam::system::log_item` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:393`
- `rtd_say` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:442`
- `write_error` — `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility:465`

### `modules/system-hardware-information.mod/rtd-system-hardware-information`

- `rtd::bootstrap_library` — `modules/system-hardware-information.mod/rtd-system-hardware-information:84`
- `rtd::bootstrap_library::ok` — `modules/system-hardware-information.mod/rtd-system-hardware-information:110`
- `show_mod_info` — `modules/system-hardware-information.mod/rtd-system-hardware-information:164`
- `run::show_UI` — `modules/system-hardware-information.mod/rtd-system-hardware-information:175`

### `modules/system-user-backup.mod/rtd-oem-backup-linux-config`

- `rtd::bootstrap_library` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:83`
- `rtd::bootstrap_library::ok` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:109`
- `log_info` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:167`
- `log_status` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:169`
- `log_warn` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:170`
- `log_error` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:171`
- `ensure_rtd_library` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:176`
- `ensure_commands` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:180`
- `ensure_backup_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:196`
- `ensure_estimate_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:200`
- `ensure_profile_dependency` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:204`
- `install_gui_dependencies` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:214`
- `fetch_remote_file` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:226`
- `resolve_gtk_frontend` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:242`
- `resolve_gui_backend` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:262`
- `usage` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:285`
- `profile_rows` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:310`
- `list_profiles` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:331`
- `expand_path` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:339`
- `add_existing_source` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:348`
- `add_common_excludes` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:359`
- `prepare_profile_sources` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:373`
- `csv_to_profiles` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:446`
- `estimate_bytes` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:459`
- `json_escape` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:477`
- `write_manifest` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:485`
- `create_backup` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:521`
- `gtk_frontend_ready` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:572`
- `launch_gui` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:577`
- `parse_args` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:591`
- `main` — `modules/system-user-backup.mod/rtd-oem-backup-linux-config:615`

### `modules/system-user-backup.mod/user-backup-gtk.py`

- `human_size` — `modules/system-user-backup.mod/user-backup-gtk.py:61`
- `run_text` — `modules/system-user-backup.mod/user-backup-gtk.py:71`
- `BackupWindow` — `modules/system-user-backup.mod/user-backup-gtk.py:80`
- `main` — `modules/system-user-backup.mod/user-backup-gtk.py:444`

### `modules/theme-manager/rtd-theme-manager`

- `die` — `modules/theme-manager/rtd-theme-manager:68`
- `warn` — `modules/theme-manager/rtd-theme-manager:70`
- `info` — `modules/theme-manager/rtd-theme-manager:71`
- `require` — `modules/theme-manager/rtd-theme-manager:72`
- `desktop_matches` — `modules/theme-manager/rtd-theme-manager:76`
- `is_kde_desktop` — `modules/theme-manager/rtd-theme-manager:82`
- `is_gnome_desktop` — `modules/theme-manager/rtd-theme-manager:86`
- `launch_native_kde_look_settings` — `modules/theme-manager/rtd-theme-manager:90`
- `apply_kde_look_and_feel` — `modules/theme-manager/rtd-theme-manager:101`
- `rtd::bootstrap_library` — `modules/theme-manager/rtd-theme-manager:105`
- `rtd::bootstrap_library::ok` — `modules/theme-manager/rtd-theme-manager:131`
- `gtk_frontend_ready` — `modules/theme-manager/rtd-theme-manager:185`
- `install_python_gtk_dependencies` — `modules/theme-manager/rtd-theme-manager:190`
- `ensure_python_gtk_frontend` — `modules/theme-manager/rtd-theme-manager:212`
- `ensure_dialog_backend` — `modules/theme-manager/rtd-theme-manager:228`
- `setting_is_writable` — `modules/theme-manager/rtd-theme-manager:262`
- `enable_extension_uuid` — `modules/theme-manager/rtd-theme-manager:266`
- `find_extension_installer` — `modules/theme-manager/rtd-theme-manager:278`
- `ensure_user_theme_extension` — `modules/theme-manager/rtd-theme-manager:288`
- `find_component_names` — `modules/theme-manager/rtd-theme-manager:313`
- `component_value_or_keep` — `modules/theme-manager/rtd-theme-manager:333`
- `dialog_info` — `modules/theme-manager/rtd-theme-manager:340`
- `dialog_list` — `modules/theme-manager/rtd-theme-manager:353`
- `pick_component` — `modules/theme-manager/rtd-theme-manager:365`
- `run_dialog_fallback` — `modules/theme-manager/rtd-theme-manager:374`
- `set_setting` — `modules/theme-manager/rtd-theme-manager:435`
- `apply_theme` — `modules/theme-manager/rtd-theme-manager:446`
- `require_profile_functions` — `modules/theme-manager/rtd-theme-manager:476`
- `apply_desktop_profile` — `modules/theme-manager/rtd-theme-manager:482`
- `show_help` — `modules/theme-manager/rtd-theme-manager:535`
- `main` — `modules/theme-manager/rtd-theme-manager:597`

### `modules/theme-manager/theme-manager-gtk.py`

- `directories` — `modules/theme-manager/theme-manager-gtk.py:115`
- `theme_names` — `modules/theme-manager/theme-manager-gtk.py:126`
- `theme_path` — `modules/theme-manager/theme-manager-gtk.py:130`
- `wallpapers` — `modules/theme-manager/theme-manager-gtk.py:138`
- `get_setting` — `modules/theme-manager/theme-manager-gtk.py:151`
- `combo` — `modules/theme-manager/theme-manager-gtk.py:166`
- `combo_value` — `modules/theme-manager/theme-manager-gtk.py:177`
- `scaled_image` — `modules/theme-manager/theme-manager-gtk.py:181`
- `ThemeManager` — `modules/theme-manager/theme-manager-gtk.py:188`

### `modules/vm-tool.mod/rtd-vm-tool`

- `rtd::bootstrap_library` — `modules/vm-tool.mod/rtd-vm-tool:138`
- `rtd::bootstrap_library::ok` — `modules/vm-tool.mod/rtd-vm-tool:164`
- `main` — `modules/vm-tool.mod/rtd-vm-tool:230`
- `vmtool::has_graphical_session` — `modules/vm-tool.mod/rtd-vm-tool:317`
- `vmtool::has_graphical_backend` — `modules/vm-tool.mod/rtd-vm-tool:323`
- `vmtool::configure_ui_mode` — `modules/vm-tool.mod/rtd-vm-tool:328`
- `vmtool::launch_gui` — `modules/vm-tool.mod/rtd-vm-tool:374`
- `launch_byobu` — `modules/vm-tool.mod/rtd-vm-tool:394`
- `vmtool::refresh_backtitle` — `modules/vm-tool.mod/rtd-vm-tool:448`
- `vmtool::settings_file` — `modules/vm-tool.mod/rtd-vm-tool:458`
- `vmtool::load_tool_settings` — `modules/vm-tool.mod/rtd-vm-tool:476`
- `vmtool::ubuntu_version_prompt_enabled` — `modules/vm-tool.mod/rtd-vm-tool:492`
- `vmtool::configure_ubuntu_version_prompt` — `modules/vm-tool.mod/rtd-vm-tool:498`
- `display_notice` — `modules/vm-tool.mod/rtd-vm-tool:541`
- `show_notice_on_fist_run` — `modules/vm-tool.mod/rtd-vm-tool:564`
- `vmtool::cleanup_after_action` — `modules/vm-tool.mod/rtd-vm-tool:609`
- `vmtool::run_server_template_action` — `modules/vm-tool.mod/rtd-vm-tool:620`
- `vmtool::run_vdi_template_action` — `modules/vm-tool.mod/rtd-vm-tool:690`
- `vmtool::run_settings_action` — `modules/vm-tool.mod/rtd-vm-tool:841`
- `vmtool::run_maintenance_action` — `modules/vm-tool.mod/rtd-vm-tool:862`
- `vmtool::run_main_action` — `modules/vm-tool.mod/rtd-vm-tool:876`
- `manage_server_vm_templates` — `modules/vm-tool.mod/rtd-vm-tool:923`
- `manage_vdi_vm_templates` — `modules/vm-tool.mod/rtd-vm-tool:957`
- `show_settings_menu` — `modules/vm-tool.mod/rtd-vm-tool:1006`
- `show_maintenance_menu` — `modules/vm-tool.mod/rtd-vm-tool:1036`
- `vmtool::gnome_boxes_target_user` — `modules/vm-tool.mod/rtd-vm-tool:1066`
- `vmtool::gnome_boxes_target_home` — `modules/vm-tool.mod/rtd-vm-tool:1076`
- `vmtool::gnome_boxes_integration_enabled` — `modules/vm-tool.mod/rtd-vm-tool:1089`
- `vmtool::toggle_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1099`
- `vmtool::install_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1108`
- `vmtool::remove_gnome_boxes_integration` — `modules/vm-tool.mod/rtd-vm-tool:1202`
- `vmtool::run_cleanup_task` — `modules/vm-tool.mod/rtd-vm-tool:1257`
- `vmtool::run_qcow_cleanup` — `modules/vm-tool.mod/rtd-vm-tool:1325`
- `vmtool::run_floppy_cleanup` — `modules/vm-tool.mod/rtd-vm-tool:1336`
- `show_manage_VM_template_menu` — `modules/vm-tool.mod/rtd-vm-tool:1347`
- `vmtool::map_role_to_server_task` — `modules/vm-tool.mod/rtd-vm-tool:1381`
- `vmtool::ensure_ansible_repo` — `modules/vm-tool.mod/rtd-vm-tool:1399`
- `vmtool::build_server_role_menu` — `modules/vm-tool.mod/rtd-vm-tool:1425`
- `vmtool::prompt_cicd_options` — `modules/vm-tool.mod/rtd-vm-tool:1459`
- `vmtool::post_clone_ansible_pull` — `modules/vm-tool.mod/rtd-vm-tool:1529`
- `vmtool::wait_for_vm_stop` — `modules/vm-tool.mod/rtd-vm-tool:1551`
- `vmtool::start_stop_vm_menu` — `modules/vm-tool.mod/rtd-vm-tool:1571`
- `vmtool::show_main_menu` — `modules/vm-tool.mod/rtd-vm-tool:1666`

### `modules/vm-tool.mod/rtd-vm-tool-gtk`

- `vmtoolgtk::gui_tool` — `modules/vm-tool.mod/rtd-vm-tool-gtk:29`
- `vmtoolgtk::find_tui_script` — `modules/vm-tool.mod/rtd-vm-tool-gtk:43`
- `vmtoolgtk::show_error` — `modules/vm-tool.mod/rtd-vm-tool-gtk:62`
- `vmtoolgtk::show_info` — `modules/vm-tool.mod/rtd-vm-tool-gtk:72`
- `vmtoolgtk::log` — `modules/vm-tool.mod/rtd-vm-tool-gtk:82`
- `vmtoolgtk::with_legacy_nounset` — `modules/vm-tool.mod/rtd-vm-tool-gtk:89`
- `vmtoolgtk::prompt_yes_no` — `modules/vm-tool.mod/rtd-vm-tool-gtk:104`
- `vmtoolgtk::entry` — `modules/vm-tool.mod/rtd-vm-tool-gtk:128`
- `vmtoolgtk::show_about` — `modules/vm-tool.mod/rtd-vm-tool-gtk:150`
- `vmtoolgtk::show_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:167`
- `vmtoolgtk::find_terminal_emulator` — `modules/vm-tool.mod/rtd-vm-tool-gtk:227`
- `vmtoolgtk::terminal_candidates` — `modules/vm-tool.mod/rtd-vm-tool-gtk:238`
- `vmtoolgtk::terminal_is_usable` — `modules/vm-tool.mod/rtd-vm-tool-gtk:255`
- `vmtoolgtk::find_terminal_font` — `modules/vm-tool.mod/rtd-vm-tool-gtk:275`
- `vmtoolgtk::parse_args` — `modules/vm-tool.mod/rtd-vm-tool-gtk:301`
- `vmtoolgtk::launch_terminal_payload` — `modules/vm-tool.mod/rtd-vm-tool-gtk:329`
- `vmtoolgtk::launch_tui_action` — `modules/vm-tool.mod/rtd-vm-tool-gtk:407`
- `vmtoolgtk::start_stop_vm_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:441`
- `vmtoolgtk::select_clone_template` — `modules/vm-tool.mod/rtd-vm-tool-gtk:529`
- `vmtoolgtk::prompt_cicd_options` — `modules/vm-tool.mod/rtd-vm-tool-gtk:590`
- `vmtoolgtk::run_clone_with_progress` — `modules/vm-tool.mod/rtd-vm-tool-gtk:696`
- `vmtoolgtk::clone_server_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:779`
- `vmtoolgtk::clone_vdi_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:792`
- `vmtoolgtk::show_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:804`
- `vmtoolgtk::show_server_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:821`
- `vmtoolgtk::show_vdi_template_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:849`
- `vmtoolgtk::show_settings_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:891`
- `vmtoolgtk::show_maintenance_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:916`
- `vmtoolgtk::show_main_menu` — `modules/vm-tool.mod/rtd-vm-tool-gtk:944`
- `vmtoolgtk::main` — `modules/vm-tool.mod/rtd-vm-tool-gtk:985`

### `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1`

- `Get-WinUtilCheckBoxes` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:42`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:47`
- `Get-WinUtilDarkMode` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:94`
- `Get-WinUtilInstallerProcess` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:110`
- `Install-WinUtilChoco` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:128`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:133`
- `Install-WinUtilProgramWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:158`
- `Install-WinUtilWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:186`
- `is` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:191`
- `Invoke-WinUtilScript` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:254`
- `Invoke-WinUtilTweaks` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:280`
- `Remove-WinUtilAPPX` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:337`
- `Set-WinUtilDNS` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:371`
- `Set-WinUtilRegistry` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:403`
- `Set-WinUtilScheduledTask` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:443`
- `Set-WinUtilService` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:483`
- `Test-WinUtilPackageManager` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:526`
- `Update-WinUtilProgramWinget` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:553`
- `Invoke-WPFButton` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:575`
- `Invoke-WPFControlPanel` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:624`
- `Invoke-WPFDarkMode` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:642`
- `Invoke-WPFFeatureInstall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:675`
- `Invoke-WPFFixesUpdate` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:731`
- `Invoke-WPFFormVariables` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:842`
- `Invoke-WPFImpex` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:879`
- `Invoke-WPFInstall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:916`
- `Invoke-WPFInstallUpgrade` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:968`
- `Invoke-WPFPanelAutologin` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:995`
- `Invoke-WPFPanelDISM` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1005`
- `Invoke-WPFPresets` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1018`
- `Invoke-WPFRunspace` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1049`
- `Invoke-WPFTab` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1122`
- `Invoke-WPFtweaksbutton` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1146`
- `Invoke-WPFUltimatePerformance` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1186`
- `Invoke-WPFundoall` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1216`
- `Invoke-WPFUpdatesdefault` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1406`
- `Invoke-WPFUpdatesdisable` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1451`
- `Invoke-WPFUpdatessecurity` — `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1:1483`

### `modules/windows.mod/_secure_windows.ps1`

- `Import-GPOs` — `modules/windows.mod/_secure_windows.ps1:161`
- `Set-SecureConfig` — `modules/windows.mod/_secure_windows.ps1:360`

### `rtd-me.sh.cmd`

- `fetch_to_stdout` — `rtd-me.sh.cmd:153`
- `ensure_linux_bootstrap_packages` — `rtd-me.sh.cmd:165`
- `gtk_bootstrap_ready` — `rtd-me.sh.cmd:187`
- `try_bootstrap_gui` — `rtd-me.sh.cmd:193`

## Complete Path Catalog

Format: `path` — kind, lines for text files, bytes. This covers every tracked or unignored repository path except this generated index itself.

### `LICENSE`

- `LICENSE` — metadata, 674 lines, 35149 bytes

### `LICENSE.md`

- `LICENSE.md` — documentation, 166 lines, 7652 bytes

### `README.md`

- `README.md` — documentation, 78 lines, 5840 bytes

### `core`

- `core/Media_files/rtd-bootstrap-gui-banner.png` — image, 709083 bytes
- `core/README.md` — documentation, 448 lines, 25357 bytes
- `core/_branding.info` — shell, 373 lines, 18376 bytes
- `core/_locations.info` — shell, 374 lines, 20446 bytes
- `core/_rtd_library` — shell, 36226 lines, 1360705 bytes
- `core/_rtd_recipies.info` — shell, 1473 lines, 72193 bytes
- `core/generate-repository-index.py` — python, 325 lines, 13490 bytes
- `core/image/README/1683618476060.png` — image, 80526 bytes
- `core/image/README/1683618508270.png` — image, 63582 bytes
- `core/image/README/1683622846033.png` — image, 166051 bytes
- `core/image/README/1683623896061.png` — image, 134725 bytes
- `core/image/README/1683625615788.png` — image, 110799 bytes
- `core/image/README/term-lib-help.png` — image, 83984 bytes
- `core/image/terminal.ico` — image, 71 lines, 7872 bytes
- `core/rtd-bootstrap-library.sh` — shell, 82 lines, 3556 bytes
- `core/rtd-bootstrap-progress-gtk.py` — python, 358 lines, 13738 bytes
- `core/rtd-login-setup.sh` — shell, 121 lines, 4989 bytes
- `core/rtd-oem-enable-config.sh` — shell, 290 lines, 11154 bytes
- `core/rtd-oem-linux-config.sh` — shell, 346 lines, 15265 bytes
- `core/rtd-oem-macos-config.sh` — shell, 597 lines, 21831 bytes
- `core/rtd-oem-windows-setup-splash.ps1` — powershell, 1018 lines, 41628 bytes
- `core/rtd-oem-windows-setup.ps1` — powershell, 2148 lines, 93936 bytes
- `core/rtd-vm-template-finalize-linux.sh` — shell, 283 lines, 11627 bytes
- `core/sigs/AudioBookConverter.sig` — signature, 1 lines, 56 bytes
- `core/sigs/RustDesk.sig` — signature, 1 lines, 46 bytes
- `core/sigs/Teamviewer.sig` — signature, 1 lines, 48 bytes
- `core/sigs/Ventoy.sig` — signature, 1 lines, 44 bytes
- `core/sigs/YUMI-2.0.9.4.exe.sig` — signature, 1 lines, 54 bytes
- `core/sigs/YUMI-UEFI-0.0.4.6.exe.sig` — signature, 1 lines, 59 bytes
- `core/sigs/YUMI-exFAT-1.0.1.5.exe.sig` — signature, 1 lines, 60 bytes
- `core/sigs/unetbootin.sig` — signature, 1 lines, 48 bytes
- `core/sigs/winimage.exe.sig` — signature, 1 lines, 50 bytes
- `core/sync-module-bootstraps.py` — python, 59 lines, 2031 bytes
- `core/tests/test_automated_kde.py` — python, 253 lines, 11658 bytes
- `core/tests/test_cloud_config.py` — python, 97 lines, 4273 bytes
- `core/tests/test_compression_recipe.py` — python, 58 lines, 2710 bytes
- `core/tests/test_debian_oem.py` — python, 89 lines, 4126 bytes
- `core/tests/test_fedora_oem.py` — python, 128 lines, 6590 bytes
- `core/tests/test_install_media_cleanup.py` — python, 102 lines, 4197 bytes
- `core/tests/test_iso_workspace_safety.py` — python, 148 lines, 6694 bytes
- `core/tests/test_library_deprecations.py` — python, 188 lines, 10913 bytes
- `core/tests/test_library_gtk_native.py` — python, 169 lines, 7550 bytes
- `core/tests/test_library_help.py` — python, 334 lines, 14696 bytes
- `core/tests/test_library_loading.py` — python, 357 lines, 15570 bytes
- `core/tests/test_library_logging.py` — python, 102 lines, 4161 bytes
- `core/tests/test_login_setup.py` — python, 124 lines, 5718 bytes
- `core/tests/test_media_resources.py` — python, 311 lines, 15965 bytes
- `core/tests/test_media_safety.py` — python, 151 lines, 8116 bytes
- `core/tests/test_module_bootstrap.py` — python, 184 lines, 9367 bytes
- `core/tests/test_native_package_policy.py` — python, 92 lines, 3857 bytes
- `core/tests/test_oem_handoff.py` — python, 100 lines, 4296 bytes
- `core/tests/test_oem_themes.py` — python, 162 lines, 7058 bytes
- `core/tests/test_operation_results.py` — python, 207 lines, 11417 bytes
- `core/tests/test_shared_workflows.py` — python, 92 lines, 4380 bytes
- `core/tests/test_support_ui.py` — python, 140 lines, 5494 bytes
- `core/tests/test_suse_bootstrap.py` — python, 152 lines, 8831 bytes
- `core/tests/test_update_dialog_native.py` — python, 85 lines, 3488 bytes
- `core/tests/test_update_results.py` — python, 233 lines, 13294 bytes
- `core/tests/test_user_guides.py` — python, 49 lines, 2023 bytes
- `core/tests/test_vdi_lifecycle.py` — python, 235 lines, 12216 bytes
- `core/tests/test_workflow_routes.py` — python, 596 lines, 30439 bytes
- `core/tests/zenity_gtk_probe.c` — c, 157 lines, 6649 bytes

### `docs`

- `docs/BACKUP_AND_MEDIA.md` — documentation, 134 lines, 11518 bytes
- `docs/DESKTOP.md` — documentation, 65 lines, 6390 bytes
- `docs/GETTING_STARTED.md` — documentation, 67 lines, 5313 bytes
- `docs/MAINTENANCE.md` — documentation, 81 lines, 8780 bytes
- `docs/MORE_TOOLS.md` — documentation, 71 lines, 9141 bytes
- `docs/RTD_LIBRARY_COMPATIBILITY.md` — documentation, 97 lines, 7271 bytes
- `docs/RTD_LIBRARY_REVIEW.md` — documentation, 768 lines, 79232 bytes
- `docs/RTD_LIBRARY_USAGE.csv` — csv, 419 lines, 95972 bytes
- `docs/TOOLS.md` — documentation, 108 lines, 8849 bytes
- `docs/TROUBLESHOOTING.md` — documentation, 55 lines, 6249 bytes
- `docs/USE_CASES.md` — documentation, 36 lines, 3637 bytes
- `docs/VIRTUAL_MACHINES.md` — documentation, 62 lines, 8277 bytes
- `docs/images/backup.png` — image, 99868 bytes
- `docs/images/bootstrap.png` — image, 361417 bytes
- `docs/images/iso-actions.png` — image, 23129 bytes
- `docs/images/self-update.png` — image, 26328 bytes

### `media_files`

- `media_files/1682710892026.png` — image, 1274684 bytes
- `media_files/20230508_145523_image.png` — image, 365592 bytes
- `media_files/DebianLogo.png` — image, 38128 bytes
- `media_files/LinuxLogo.png` — image, 132977 bytes
- `media_files/README.md` — documentation, 3 lines, 119 bytes
- `media_files/RedHatLogo.png` — image, 41038 bytes
- `media_files/Scr-13-43-45.png` — image, 75276 bytes
- `media_files/Scr11.png` — image, 106127 bytes
- `media_files/ScrLindesk01.png` — image, 222307 bytes
- `media_files/ScrLindesk02.png` — image, 239549 bytes
- `media_files/ScrRTDTerm.png` — image, 64557 bytes
- `media_files/ScrTermOEMSetup.png` — image, 69286 bytes
- `media_files/ScrTnGCombo.png` — image, 107352 bytes
- `media_files/ScrWinWSL.png` — image, 1245301 bytes
- `media_files/SuseLogo.png` — image, 61599 bytes
- `media_files/UbuntuLogo.png` — image, 58989 bytes
- `media_files/WindowsLogo.png` — image, 155935 bytes
- `media_files/header-time.jpg` — image, 132397 bytes
- `media_files/sys.ico` — image, 2104 bytes
- `media_files/sys0.ico` — image, 199251 bytes
- `media_files/sys1.ico` — image, 34731 bytes
- `media_files/sys2.ico` — image, 122960 bytes
- `media_files/sys3.ico` — image, 83096 bytes
- `media_files/sys4.ico` — image, 20070 bytes
- `media_files/sys5.ico` — image, 129854 bytes
- `media_files/sys7.ico` — image, 87729 bytes

### `modules`

- `modules/README.md` — documentation, 38 lines, 2894 bytes
- `modules/Security-tool.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/Security-tool.mod/Media_files/Screenshot.png` — image, 61455 bytes
- `modules/Security-tool.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/Security-tool.mod/README.md` — documentation, 61 lines, 2264 bytes
- `modules/Security-tool.mod/rtd-security-tool` — shell, 257 lines, 9028 bytes
- `modules/Theme-Studio/.gitignore` — file, 2 lines, 23 bytes
- `modules/Theme-Studio/Media_files/preview.png` — image, 202003 bytes
- `modules/Theme-Studio/README.md` — documentation, 112 lines, 10842 bytes
- `modules/Theme-Studio/REFERENCES.md` — documentation, 42 lines, 5339 bytes
- `modules/Theme-Studio/VALIDATION.md` — documentation, 114 lines, 7439 bytes
- `modules/Theme-Studio/catalog.json` — json, 571 lines, 11705 bytes
- `modules/Theme-Studio/rtd-theme-studio` — shell, 241 lines, 10165 bytes
- `modules/Theme-Studio/studio.py` — python, 945 lines, 51532 bytes
- `modules/Theme-Studio/studio_gtk.py` — python, 331 lines, 17963 bytes
- `modules/Theme-Studio/tests/test_launcher_dependencies.py` — python, 82 lines, 4001 bytes
- `modules/Theme-Studio/tests/test_preview_memory.py` — python, 78 lines, 3075 bytes
- `modules/gnome-shell-extension-installer.mod/LICENSE` — file, 297 lines, 16054 bytes
- `modules/gnome-shell-extension-installer.mod/README.md` — documentation, 39 lines, 1752 bytes
- `modules/gnome-shell-extension-installer.mod/rtd-gnome-shell-extension-installer` — shell, 709 lines, 25204 bytes
- `modules/light-weight-office-games.mod/Media_files/light-weight-office-games-icon.png` — image, 32447 bytes
- `modules/light-weight-office-games.mod/Media_files/light-weight-office-games-sidebar.png` — image, 282132 bytes
- `modules/light-weight-office-games.mod/Media_files/screenshot-game-selection.png` — image, 153052 bytes
- `modules/light-weight-office-games.mod/Media_files/screenshot-install-scope.png` — image, 168668 bytes
- `modules/light-weight-office-games.mod/Media_files/screenshot-welcome.png` — image, 379886 bytes
- `modules/light-weight-office-games.mod/README.md` — documentation, 75 lines, 4013 bytes
- `modules/light-weight-office-games.mod/rtd-light-weight-office-games` — shell, 835 lines, 30462 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-boot.png` — image, 30502 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-desktop.png` — image, 1615140 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-gui-banner.png` — image, 718598 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-homebrew-app-install.png` — image, 2167341 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-install-progress.png` — image, 581266 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-main-window.png` — image, 402677 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-recovery-utilities.png` — image, 541701 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-sonoma-fetch.png` — image, 199407 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-sonoma-install-progress.png` — image, 303951 bytes
- `modules/macos-kvm.mod/Media_files/macos-kvm-welcome.png` — image, 307474 bytes
- `modules/macos-kvm.mod/Media_files/terminal-rtd-mac-os.png` — image, 154801 bytes
- `modules/macos-kvm.mod/README.md` — documentation, 356 lines, 17412 bytes
- `modules/macos-kvm.mod/THIRD_PARTY.md` — documentation, 36 lines, 1205 bytes
- `modules/macos-kvm.mod/macos-kvm-gtk.py` — python, 504 lines, 20735 bytes
- `modules/macos-kvm.mod/rtd-macos-kvm` — shell, 319 lines, 12171 bytes
- `modules/macos-kvm.mod/rtd-macos-kvm-gui` — shell, 252 lines, 10478 bytes
- `modules/minecraft-server-manager.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/minecraft-server-manager.mod/Media_files/Scr1.png` — image, 273241 bytes
- `modules/minecraft-server-manager.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/minecraft-server-manager.mod/Media_files/header.png` — image, 486099 bytes
- `modules/minecraft-server-manager.mod/Media_files/sys5.ico` — image, 129854 bytes
- `modules/minecraft-server-manager.mod/README.md` — documentation, 29 lines, 1461 bytes
- `modules/minecraft-server-manager.mod/_config.yml` — yml, 1 lines, 29 bytes
- `modules/minecraft-server-manager.mod/rtd-minecraft-server` — shell, 492 lines, 16778 bytes
- `modules/nordvpn-manager.mod/LICENSE.md` — documentation, 662 lines, 34521 bytes
- `modules/nordvpn-manager.mod/Media_files/CMD.png` — image, 87578 bytes
- `modules/nordvpn-manager.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/nordvpn-manager.mod/Media_files/sys3.ico` — image, 83096 bytes
- `modules/nordvpn-manager.mod/README.md` — documentation, 27 lines, 1466 bytes
- `modules/nordvpn-manager.mod/index.md` — documentation, 20 lines, 718 bytes
- `modules/nordvpn-manager.mod/rtd-nordvpn` — shell, 291 lines, 10458 bytes
- `modules/oem-app-runner.mod/README.md` — documentation, 39 lines, 1572 bytes
- `modules/oem-app-runner.mod/apps/RustDesk.7z` — archive, 63667339 bytes
- `modules/oem-app-runner.mod/apps/Teamviewer.7z` — archive, 18932290 bytes
- `modules/oem-app-runner.mod/apps/Ventoy.7z` — archive, 18684055 bytes
- `modules/oem-app-runner.mod/apps/winimage.exe.7z` — archive, 507651 bytes
- `modules/oem-app-runner.mod/image/App-launcher.jpg` — image, 8561 bytes
- `modules/oem-app-runner.mod/image/README/1681677853031.png` — image, 51150 bytes
- `modules/oem-app-runner.mod/image/README/1681678071052.png` — image, 67537 bytes
- `modules/oem-app-runner.mod/rtd-oem-app-runner` — shell, 354 lines, 13184 bytes
- `modules/oem-bundle-manager.mod/README.md` — documentation, 66 lines, 3617 bytes
- `modules/oem-bundle-manager.mod/image/README/1679592243988.png` — image, 22623 bytes
- `modules/oem-bundle-manager.mod/image/README/install.png` — image, 184171 bytes
- `modules/oem-bundle-manager.mod/image/README/main.png` — image, 209322 bytes
- `modules/oem-bundle-manager.mod/image/README/remove.png` — image, 85736 bytes
- `modules/oem-bundle-manager.mod/image/banner.png` — image, 406373 bytes
- `modules/oem-bundle-manager.mod/image/sideimage.png` — image, 161263 bytes
- `modules/oem-bundle-manager.mod/image/software.ico` — image, 94697 bytes
- `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager` — shell, 687 lines, 24364 bytes
- `modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy` — shell, 550 lines, 19347 bytes
- `modules/oem-system-admin.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/oem-system-admin.mod/README.md` — documentation, 45 lines, 2718 bytes
- `modules/oem-system-admin.mod/rtd-7z-all-files-here` — shell, 174 lines, 7846 bytes
- `modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here` — shell, 175 lines, 7893 bytes
- `modules/oem-system-admin.mod/rtd-7z-encrypt-this` — shell, 177 lines, 7929 bytes
- `modules/oem-system-admin.mod/rtd-7z-this` — shell, 196 lines, 7849 bytes
- `modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem` — shell, 196 lines, 9139 bytes
- `modules/oem-system-admin.mod/rtd-burniso` — shell, 179 lines, 7544 bytes
- `modules/oem-system-admin.mod/rtd-clear-zombie` — shell, 166 lines, 7161 bytes
- `modules/oem-system-admin.mod/rtd-clear_iptables` — shell, 169 lines, 7156 bytes
- `modules/oem-system-admin.mod/rtd-configure-huion` — shell, 167 lines, 6936 bytes
- `modules/oem-system-admin.mod/rtd-deb-cleanup` — shell, 253 lines, 9597 bytes
- `modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs` — shell, 168 lines, 7131 bytes
- `modules/oem-system-admin.mod/rtd-get-Windows-product-key` — shell, 146 lines, 6346 bytes
- `modules/oem-system-admin.mod/rtd-internet-location` — shell, 165 lines, 7283 bytes
- `modules/oem-system-admin.mod/rtd-join-avi` — shell, 179 lines, 7470 bytes
- `modules/oem-system-admin.mod/rtd-make-bootable-cd` — shell, 336 lines, 12930 bytes
- `modules/oem-system-admin.mod/rtd-make-bootable-usb-drive` — shell, 153 lines, 6963 bytes
- `modules/oem-system-admin.mod/rtd-make-swap` — shell, 155 lines, 6955 bytes
- `modules/oem-system-admin.mod/rtd-malware-scan` — shell, 161 lines, 6902 bytes
- `modules/oem-system-admin.mod/rtd-malware-scan-HOME` — shell, 396 lines, 12485 bytes
- `modules/oem-system-admin.mod/rtd-mv` — shell, 260 lines, 10004 bytes
- `modules/oem-system-admin.mod/rtd-netuse` — shell, 626 lines, 19837 bytes
- `modules/oem-system-admin.mod/rtd-oem-old-kernel-remover` — shell, 181 lines, 7773 bytes
- `modules/oem-system-admin.mod/rtd-on-notify-wait` — shell, 178 lines, 8249 bytes
- `modules/oem-system-admin.mod/rtd-organize-everything` — shell, 155 lines, 6340 bytes
- `modules/oem-system-admin.mod/rtd-ppa-checker` — shell, 155 lines, 6792 bytes
- `modules/oem-system-admin.mod/rtd-restart-sound` — shell, 152 lines, 6856 bytes
- `modules/oem-system-admin.mod/rtd-script-menu` — shell, 78 lines, 3660 bytes
- `modules/oem-system-admin.mod/rtd-ssh-connection-list-local` — shell, 253 lines, 9980 bytes
- `modules/oem-system-admin.mod/rtd-tracker-force-update` — shell, 58 lines, 2484 bytes
- `modules/oem-system-admin.mod/rtd-unrar-all` — shell, 163 lines, 6971 bytes
- `modules/oem-system-admin.mod/rtd-xterm-sysconsole` — shell, 163 lines, 7438 bytes
- `modules/oem-system-update.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot0.png` — image, 34722 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot1.png` — image, 140870 bytes
- `modules/oem-system-update.mod/Media_files/Screenshot2.png` — image, 80243 bytes
- `modules/oem-system-update.mod/README.md` — documentation, 49 lines, 2283 bytes
- `modules/oem-system-update.mod/rtd-self-update` — shell, 534 lines, 19605 bytes
- `modules/oem-system-update.mod/rtd-update-system` — shell, 590 lines, 20667 bytes
- `modules/oem-ventoy.mod/Media_files/ScrRTDVtGui.png` — image, 86550 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-commercial.png` — image, 94671 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-oem.png` — image, 102002 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-oss.png` — image, 99409 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot-tools.png` — image, 95197 bytes
- `modules/oem-ventoy.mod/Media_files/Screenshot-Ventoy-boot.png` — image, 91725 bytes
- `modules/oem-ventoy.mod/Media_files/rtd-ventoy-background-1024x768.png` — image, 82532 bytes
- `modules/oem-ventoy.mod/README.md` — documentation, 84 lines, 4003 bytes
- `modules/oem-ventoy.mod/USAGE.md` — documentation, 129 lines, 5367 bytes
- `modules/oem-ventoy.mod/rtd-ventoy-usb` — shell, 679 lines, 22832 bytes
- `modules/oem-ventoy.mod/ventoy-usb-gtk.py` — python, 588 lines, 24358 bytes
- `modules/rtd-ai-chat.mod/README.md` — documentation, 54 lines, 1986 bytes
- `modules/rtd-ai-chat.mod/chatgpt.sh` — shell, 484 lines, 16995 bytes
- `modules/rtd-ai-chat.mod/rtd-ai-chat` — shell, 398 lines, 14738 bytes
- `modules/rtd-check-sec.mod/README.md` — documentation, 45 lines, 1267 bytes
- `modules/rtd-check-sec.mod/rtd-check-sec` — shell, 900 lines, 32353 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/SCREENSHOTS.md` — documentation, 19 lines, 699 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/ScrMacDk.jpg` — image, 195446 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/ScrMacLi.jpg` — image, 203757 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/ScrMocca.jpg` — image, 163192 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/ScrProDk.jpg` — image, 446434 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/ScrProLi.jpg` — image, 261758 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/ScrReset.jpg` — image, 170473 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/ScrWinDk.jpg` — image, 171059 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/ScrWinLi.jpg` — image, 175148 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/rtd-desktop-look-switcher.mod/Media_files/sys7.ico` — image, 87729 bytes
- `modules/rtd-desktop-look-switcher.mod/README.md` — documentation, 49 lines, 2482 bytes
- `modules/rtd-desktop-look-switcher.mod/rtd-desktop-look-switcher` — shell, 54 lines, 1439 bytes
- `modules/rtd-oem-tweaks.mod/Media_files/Screenshot.png` — image, 1039540 bytes
- `modules/rtd-oem-tweaks.mod/Media_files/rtd-oem-tweaks-banner.svg` — image, 55 lines, 3493 bytes
- `modules/rtd-oem-tweaks.mod/README.md` — documentation, 77 lines, 3118 bytes
- `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks` — shell, 1749 lines, 58229 bytes
- `modules/rtd-oem-tweaks.mod/rtd-oem-tweaks-gtk.py` — python, 648 lines, 23720 bytes
- `modules/rtd-vpn-router.mod/LICENSE.md` — documentation, 675 lines, 35142 bytes
- `modules/rtd-vpn-router.mod/Media_files/Scr1.png` — image, 271556 bytes
- `modules/rtd-vpn-router.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/rtd-vpn-router.mod/README.md` — documentation, 69 lines, 4045 bytes
- `modules/rtd-vpn-router.mod/rtd-start-vpn-router` — shell, 876 lines, 29010 bytes
- `modules/setup-whonix.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/setup-whonix.mod/Media_files/Screenshot.png` — image, 163443 bytes
- `modules/setup-whonix.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/setup-whonix.mod/README.md` — documentation, 83 lines, 4057 bytes
- `modules/setup-whonix.mod/rtd-setup-whonix.sh` — shell, 233 lines, 9635 bytes
- `modules/simple-support-tool.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/simple-support-tool.mod/Media_files/0-amalgam.png` — image, 199126 bytes
- `modules/simple-support-tool.mod/Media_files/0-startup.png` — image, 45570 bytes
- `modules/simple-support-tool.mod/Media_files/1-main_menu.png` — image, 67404 bytes
- `modules/simple-support-tool.mod/Media_files/10.png` — image, 11517 bytes
- `modules/simple-support-tool.mod/Media_files/11.png` — image, 62934 bytes
- `modules/simple-support-tool.mod/Media_files/2-notice.png` — image, 62344 bytes
- `modules/simple-support-tool.mod/Media_files/3-info.png` — image, 61683 bytes
- `modules/simple-support-tool.mod/Media_files/4-softw.png` — image, 84789 bytes
- `modules/simple-support-tool.mod/Media_files/5-vm.png` — image, 42647 bytes
- `modules/simple-support-tool.mod/Media_files/5-vm2.png` — image, 38184 bytes
- `modules/simple-support-tool.mod/Media_files/5-vm3.png` — image, 46084 bytes
- `modules/simple-support-tool.mod/Media_files/5-vm4.png` — image, 60047 bytes
- `modules/simple-support-tool.mod/Media_files/6-pass.png` — image, 39516 bytes
- `modules/simple-support-tool.mod/Media_files/7-pass.png` — image, 29476 bytes
- `modules/simple-support-tool.mod/Media_files/8-pass.png` — image, 39804 bytes
- `modules/simple-support-tool.mod/Media_files/9-iso.png` — image, 60747 bytes
- `modules/simple-support-tool.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/simple-support-tool.mod/Media_files/dialog.png` — image, 45740 bytes
- `modules/simple-support-tool.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/simple-support-tool.mod/Media_files/services.png` — image, 102580 bytes
- `modules/simple-support-tool.mod/Media_files/sys2.ico` — image, 122960 bytes
- `modules/simple-support-tool.mod/README.md` — documentation, 131 lines, 5944 bytes
- `modules/simple-support-tool.mod/rtd-simple-support-tool` — shell, 933 lines, 39982 bytes
- `modules/simple-support-tool.mod/support_menu.py` — python, 490 lines, 22604 bytes
- `modules/steam-world-of-tanks-utility.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/steam-world-of-tanks-utility.mod/README.md` — documentation, 66 lines, 2709 bytes
- `modules/steam-world-of-tanks-utility.mod/media_files/Screenshot.png` — image, 316720 bytes
- `modules/steam-world-of-tanks-utility.mod/media_files/Screenshot2.png` — image, 321092 bytes
- `modules/steam-world-of-tanks-utility.mod/media_files/Screenshot3.png` — image, 276154 bytes
- `modules/steam-world-of-tanks-utility.mod/media_files/Screenshot4.png` — image, 257192 bytes
- `modules/steam-world-of-tanks-utility.mod/media_files/swot-header-sm.png` — image, 228557 bytes
- `modules/steam-world-of-tanks-utility.mod/media_files/swot-header-sm2.png` — image, 228557 bytes
- `modules/steam-world-of-tanks-utility.mod/media_files/swot-header.png` — image, 494572 bytes
- `modules/steam-world-of-tanks-utility.mod/media_files/swot-sideimg.png` — image, 204721 bytes
- `modules/steam-world-of-tanks-utility.mod/rtd-steam-world-of-tanks-utility` — shell, 653 lines, 20978 bytes
- `modules/steam-world-of-warships-utility.mod/LICENSE.md` — documentation, 166 lines, 7652 bytes
- `modules/steam-world-of-warships-utility.mod/README.md` — documentation, 37 lines, 1825 bytes
- `modules/steam-world-of-warships-utility.mod/media_files/Screenshot2.png` — image, 243263 bytes
- `modules/steam-world-of-warships-utility.mod/media_files/Screenshot3.png` — image, 158924 bytes
- `modules/steam-world-of-warships-utility.mod/media_files/Screenshot4.png` — image, 154280 bytes
- `modules/steam-world-of-warships-utility.mod/media_files/screenshot.png` — image, 269444 bytes
- `modules/steam-world-of-warships-utility.mod/media_files/swow-header-sm.png` — image, 225690 bytes
- `modules/steam-world-of-warships-utility.mod/media_files/swow-header.png` — image, 473891 bytes
- `modules/steam-world-of-warships-utility.mod/media_files/swow-sideimg.png` — image, 111893 bytes
- `modules/steam-world-of-warships-utility.mod/rtd-steam-world-of-warships-utility` — shell, 576 lines, 18272 bytes
- `modules/system-hardware-information.mod/README.md` — documentation, 26 lines, 1282 bytes
- `modules/system-hardware-information.mod/image/README/1680304786891.png` — image, 72880 bytes
- `modules/system-hardware-information.mod/image/README/1680304828450.png` — image, 84156 bytes
- `modules/system-hardware-information.mod/image/system-information-icon-3.png` — image, 48870 bytes
- `modules/system-hardware-information.mod/rtd-system-hardware-information` — shell, 281 lines, 11157 bytes
- `modules/system-user-backup.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/system-user-backup.mod/Media_files/Screenshot-main.png` — image, 102056 bytes
- `modules/system-user-backup.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/system-user-backup.mod/Media_files/sys0.ico` — image, 199251 bytes
- `modules/system-user-backup.mod/README.md` — documentation, 145 lines, 5139 bytes
- `modules/system-user-backup.mod/rtd-oem-backup-linux-config` — shell, 636 lines, 24321 bytes
- `modules/system-user-backup.mod/user-backup-gtk.py` — python, 451 lines, 18625 bytes
- `modules/theme-manager/Media_files/main-window.png` — image, 474001 bytes
- `modules/theme-manager/Media_files/profile-crisp-day.jpg` — image, 261758 bytes
- `modules/theme-manager/Media_files/profile-crisp-evening.jpg` — image, 446434 bytes
- `modules/theme-manager/Media_files/profile-distro-reset.jpg` — image, 170473 bytes
- `modules/theme-manager/Media_files/profile-mac-bright.jpg` — image, 203757 bytes
- `modules/theme-manager/Media_files/profile-mac-dusk.jpg` — image, 195446 bytes
- `modules/theme-manager/Media_files/profile-moca-smooth.jpg` — image, 163192 bytes
- `modules/theme-manager/Media_files/profile-win10-dark.jpg` — image, 171059 bytes
- `modules/theme-manager/Media_files/profile-win10-light.jpg` — image, 175148 bytes
- `modules/theme-manager/Media_files/theme-manager-banner.png` — image, 1017812 bytes
- `modules/theme-manager/README.md` — documentation, 108 lines, 4481 bytes
- `modules/theme-manager/rtd-theme-manager` — shell, 640 lines, 23619 bytes
- `modules/theme-manager/theme-manager-gtk.py` — python, 543 lines, 22693 bytes
- `modules/vm-tool.mod/Media_files/README.md` — documentation, 3 lines, 119 bytes
- `modules/vm-tool.mod/Media_files/Screenshot From 2026-05-22 23-02-54.png` — image, 44563 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Fedora_VDI.png` — image, 1794178 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Fedora_VDI_KDE.png` — image, 1395051 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Ubuntu_VDI.png` — image, 1007668 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_Windows11_VDI.png` — image, 905506 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_rtd-vm-tool-gtk.png` — image, 65647 bytes
- `modules/vm-tool.mod/Media_files/Screenshot_rtd-vm-tool.png` — image, 52288 bytes
- `modules/vm-tool.mod/Media_files/header-time.jpg` — image, 132397 bytes
- `modules/vm-tool.mod/README.md` — documentation, 85 lines, 3465 bytes
- `modules/vm-tool.mod/rtd-vm-tool` — shell, 1724 lines, 59404 bytes
- `modules/vm-tool.mod/rtd-vm-tool-gtk` — shell, 1060 lines, 34183 bytes
- `modules/windows.mod/Media_files/Screenshot-Initial-install.png` — image, 106127 bytes
- `modules/windows.mod/Media_files/Screenshot-tweaks.png` — image, 225307 bytes
- `modules/windows.mod/README.md` — documentation, 80 lines, 3766 bytes
- `modules/windows.mod/_Chris-Titus-Post-Windows-Install-App.ps1` — powershell, 3934 lines, 158719 bytes
- `modules/windows.mod/_KMS.zip` — archive, 49411 bytes
- `modules/windows.mod/_secure_windows.ps1` — powershell, 3046 lines, 249472 bytes

### `rtd-me.sh.cmd`

- `rtd-me.sh.cmd` — shell, 532 lines, 23918 bytes

### `wallpaper`

- `wallpaper/Wayland-dark.jpg` — image, 919436 bytes
- `wallpaper/Wayland.jpg` — image, 1124200 bytes
