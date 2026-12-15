# RTD library compatibility and retirement policy

Version **2.69** deprecates the 13 names below. They remain callable throughout
**2.x**, with their existing arguments, output, state, and return contracts.
Normal calls and library loading emit no deprecation notices, so command
substitutions and unattended scripts retain their output streams.

No public function or registered command is removed in 2.69. Removing a public
name requires a separately announced future major-version boundary, a fresh
caller audit, migration tests, and synchronized documentation/registration
changes. Version 3.0 is the earliest possible review boundary, not a scheduled
removal. Missing entrypoint references alone are insufficient evidence for
removing a public function.

Inspect the current registry with:

```bash
bash core/_rtd_library --deprecated
bash core/_rtd_library --deprecated InstallSoftwareFromRepo
```

After sourcing the library, `library::list_deprecated_functions [NAME]` emits a
TSV header and records: `Function`, `Replacement`, `Since`, `Migration`.
It returns 0 for matches, 1 for an unknown name, and 2 for invalid arguments.
The direct library executable also emits its usual initialization output;
use the function when consuming just the registry as data.

## Migration decisions

`adapter` means the old name already forwards arguments and status to its
replacement. `manual` means the replacement is a migration destination with
different arguments, behavior, or result semantics. `legacy-helper` identifies
an implementation used by the retained old networking chain.

| Deprecated name | Migration destination | Decision |
| --- | --- | --- |
| `system::find_vm_bridge_gemini` | `system::find_vm_bridge` | Keep the quiet forwarding adapter. Preserve `bridge=...`, `network=...`, `NONE`, and return status. |
| `system::download_and_manipulate_iso_debian` | `oem::task::auto_install_iso_debian` | Keep the quiet forwarding adapter and exact arguments/status. |
| `rtd_oem_ubuntu_auto_install_iso_builder` | `oem::task::auto_install_iso_ubuntu` | Keep the quiet forwarding adapter and exact arguments/status. |
| `InstallSoftwareFromRepo` | `software::check_native_package_dependency` | Migrate callers deliberately: the old name returns 1 for an already-installed package; the replacement returns 0. Both reject an unsuccessful installation. Preserve the old name's reporting and `_INSTCMD` setup for external callers. |
| `display_software_installation_choices_gtk` | `software::display_bundle_install_choices_gtk` | Retain the old checklist implementation. Move new callers to the maintained bundle UI; account for recipe naming and the completed-bundle ledger. The old handler has a known `recipe_...` versus `recipe:_...` dispatch mismatch and is not recommended for new use. |
| `software::add_software_task` | `term::task_exec_list_output` or a directly guarded command | Retain the legacy reporter for its old menu and external callers. Migrate logging and terminal presentation explicitly; argument and command-status preservation remain required. |
| `system::create_iso_image_debian` | `oem::task::iso::repack_iso` | Retain the assembler. Migrate its globals, boot metadata, output path, and post-build actions explicitly. The maintained repacker accepts the ISO tree, output path, and optional source ISO; it is not an alias for the old option parser. |
| `system::find_download_ubuntu_iso` | `ubuntu::download_iso` | Retain the release-selection wrapper. New callers must select their release/media type, provide the directory/options, and account for the `iso` result and prompt/state behavior. |
| `system::create_physical_media_from_ubuntu_iso` | `oem::task::auto_install_iso_ubuntu` | Retain the separate builder. Its supplied-ISO, user/meta-data, verification, and output options require an explicit migration. It is not the raw USB writer. |
| `rtd_oem_turn_on_gui_network_management` | `system::prepare_ubuntu_desktop_networking` where applicable | Retain the old cross-distro service-changing entrypoint. Review distro, desktop/server role, and live-network policy before changing a caller. |
| `system::_turn_on_gui_network_management` | `system::prepare_ubuntu_desktop_networking` where applicable | Retain the old implementation. The Ubuntu helper prepares configuration by default and has an explicit `--apply` mode; it is not an automatic equivalent of stopping/restarting legacy services. |
| `system::_enable_service` | Caller-specific service policy | Retain with the old networking chain; no general replacement is declared. |
| `system::_disable_service` | Caller-specific service policy | Retain with the old networking chain; no general replacement is declared. |

## Shipped caller changes

Simple Support Tool, the server service/productivity menus, and the Dropbox
and VirtualBox recipes now use the existing namespaced verification helper.
No extra installation API is introduced. Existing installations succeed
idempotently, missing dependencies are verified after installation, and
optional `software::add_native_package` requests keep their best-effort
contract. The Steam fallback and required dialog dependency had already been
migrated in earlier stages.

The Dropbox recipe checks vendor installation before checking its native
integration package and reports unsupported packaging systems as failure.
The VirtualBox recipe keeps its distro-specific package lists, Plasma/Qt
choice, and vendor-repository sequence. The service/productivity menus keep
their selections and return-to-menu behavior.

## Retained capabilities

The active `software::display_bundle_install_choices_gtk` and
`software::display_bundle_removal_choices_gtk` functions remain available for
the shipped/registered `rtd-oem-bundle-manager-legacy` command. Neither is the
deprecated old checklist named above; registrations and launchers remain intact.

`template::minecraft_server_launcher` remains an active adapter to the maintained
standalone Minecraft module. Package requests, dependency verification, and
command-to-package resolution keep their distinct policies. Distro-specific
VM builders, installer templates, desktop settings, and UI-specific widgets
remain separate APIs.

Unreached KDE, SSH, rsync, encryption, VM backup, Agama, and other utilities are
retained as distinct capabilities. The original usage CSV remains historical
baseline evidence, rather than a deletion list or proof about external users.

## Conditions for a later removal

Before removing a retained API:

1. Announce a concrete major-version boundary and migration guidance.
2. Recheck direct/indirect callers, dynamic recipe/callback dispatch, generated
   scripts, GUI delegates, registrations, and downstream integrations.
3. Test replacement arguments, stdout/stderr, status, globals, cancellation,
   cleanup, and policy differences. Keep an adapter where contracts still differ.
4. Update examples, documentation, registrations, launchers, and generated
   commands together; preserve independently runnable module bootstraps.
5. Perform disposable VM/media acceptance tests when runtime policy or device
   operations change. Fixture tests establish routing and failure contracts,
   not live package availability or full hardware compatibility.
