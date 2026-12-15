# RTD library review

Implementation update, 2026-12-15: **Stage 6 and the six-stage implementation
plan are complete**, library version `2.69`.

The [compatibility guide](RTD_LIBRARY_COMPATIBILITY.md) records **13 deprecated
APIs**, their replacement/migration modes, retained behavior, and conditions
for a later removal. All listed names remain callable through 2.x; a future
major-version review is required before removing any public name. Normal calls
stay quiet. `--deprecated [FUNCTION]` and
`library::list_deprecated_functions [FUNCTION]` expose the registry, and inline
developer documentation marks each deprecated function. The three forwarding
adapters retain exact argument, stdout, and return-status behavior. Other
legacy APIs keep their separate implementations where arguments or networking
policy differ. No registered command or public function is deleted in 2.69.

Shipped package calls in Simple Support Tool, server service/productivity
menus, and the Dropbox/VirtualBox recipes now use the existing
`software::check_native_package_dependency` API. No extra installation alias
is introduced. Already-installed requests succeed idempotently; external
`InstallSoftwareFromRepo` callers retain their historical return of 1 in that
case, reporting, and `_INSTCMD` setup. A caller scan found no shipped consumers
of its incidental `_INSTCMD`/`display_message` state. Optional native-package
policy is unchanged. Dropbox vendor failures and unsupported packaging systems
now return failure instead of being hidden by a later successful check.
VirtualBox retains distro package order, its Plasma/Qt condition, and its
vendor-repository path.

Validation: **173 core tests pass with native GTK checks enabled**, and **6
Theme Studio tests pass** with a private GTK display/D-Bus session. The **8 new
Stage 6 tests** cover registry/documentation consistency, CLI help and real
executable dispatch, invalid/unknown filters, quiet adapters and exact
arguments/statuses, preserved public/legacy-manager names, idempotent menu
calls, Dropbox failure paths, and VirtualBox distro/desktop matrices.
Pre-existing legacy package-return, required-versus-optional package, server
setup, Steam fallback, all 47 bootstrap, raw-media, update, and other workflow
checks also pass. Real GTK columns, complete-catalog selection/documentation,
Back/Cancel, and the real terminal update selector remain covered.

Bash syntax passes for 70 source files including the hybrid bootstrap's Bash
section; generator Python syntax and bootstrap drift checks pass. Error-level
ShellCheck passes for 52 changed/new Bash sources. Focused checks and a full
checkpoint suite passed during this step. The user's `_locations.info` edits
were preserved. No live package installs, downloads, media writes, or VM/network
operations were performed; those operations were simulated in fixtures.

All six stages are implemented in the repository. Any physical public-API
removal remains subject to the published compatibility boundary; disposable
VM/media acceptance testing remains separate from the automated contract
checks. The original analysis and usage CSV below are historical baseline
records, not the current caller/deprecation registry.


Implementation update, 2026-12-15: **Stage 5 is complete**, library version
`2.68`. Consolidation preserves the public entrypoints and the distinct
package, installer, desktop, and distro-specific VM/template contracts.

| Area | Shared implementation and retained contracts |
| --- | --- |
| Compression | Both public selection APIs now use `tool::_compress_selected_items` for passphrase handling, worker execution, elapsed time, and reporting. Directory filtering/confirmation remains separate from explicit-item selection. Exact arguments, cancellation, failure arrays, and worker-before-report failure precedence are retained. Reports print filenames literally. Worker scheduling is unchanged. |
| VM network discovery | `system::find_vm_bridge` is the implementation; `system::find_vm_bridge_gemini` is an adapter. Physical host bridges take precedence, followed by active and then defined libvirt networks, each preferring default. Output/status contracts remain `bridge=...`, `network=...`, and `NONE`/1. Machine-readable list queries replace localized-table parsing; no network is modified or started. |
| Logging | The resolver checks a writable cached path before inspecting callers. The writer uses Bash timestamps, local scratch variables, and retained resolved/fallback paths. Missing/unwritable files are resolved again and append failures remain visible. The error-icon typo is corrected. |
| Module bootstrap | Ten implementations across 47 Bash modules are replaced with generated copies of `core/rtd-bootstrap-library.sh`. `core/sync-module-bootstraps.py --check` detects drift. Copies remain embedded to preserve standalone execution. Extra bundle/games capabilities are explicit at their call sites. |

Bootstrap checks cover real readiness (the API introduced in 2.63), minimum
versions, required functions, local/installed/relocated layouts, and downloaded
copies. The loaded-library fast path now works. Local source failures are
preserved, syntax is checked before executing candidates, and an incompatible
local candidate is reported rather than silently replaced over the network.
Temporary downloads use checked unique paths, with no predictable-name fallback,
and are removed after success or failure. Caller main/functions/arguments,
script-directory hints, and configured GitHub profile selection are retained.

Validation: **165 core tests pass with native GTK checks enabled**, and **6
Theme Studio tests pass** with a private GTK display/D-Bus session. The **17 new
Stage 5 tests** cover both network API names and selection/failure matrices,
literal compression reports, logging resolution/recovery and scratch-state
isolation, generated-loader drift, strict local/download errors, capabilities,
version/readiness checks, and relocated/installed/standalone layouts. Existing
bootstrap subtests execute all 47 module loaders. All four actual compression
scripts also run against the fixture library with stubbed 7z/dialog commands,
covering encrypted/plain success and worker failure through the full script.
The real GTK catalog columns, selected documentation, Back/Cancel and terminal
update selector continue to pass.

Bash syntax passes for 70 source files, including the hybrid bootstrap's Bash
section; the generator's Python syntax passes. Error-level ShellCheck passes
for 52 changed/new Bash sources, and the generator reports zero drift. Focused
checks and a full checkpoint suite passed during implementation. The library
shrinks from 36,450 to 36,142 lines relative to Stage 4; embedded copies remain
intentional. A local logging-only measurement of 200 warm appends (median of
three batches, including Bash startup, using private temporary logs) improved
from approximately **3.26 seconds to 0.02 seconds**. This is not a whole-app
startup or storage-performance guarantee.

No live downloads, package changes, media writes, or VM/network operations
were performed. The user's existing `_locations.info` edits were preserved.
Remaining planned work is **Stage 6: explicit deprecation/retirement decisions
and compatibility documentation**. Distro-specific builders, distinct package
policies, and backend-specific UI widgets remain separate; this step does not
claim they are interchangeable. Earlier inventory and line-number references
below remain historical baseline data.


Implementation update, 2026-12-14: **Stage 4 is complete**, library version
`2.67`. Raw ISO writing now uses a checked disk-writer backend. It verifies a
readable nonempty source, writable removable whole disk, capacity, protected
system/boot/swap ancestry, and source-disk exclusion. Disk inspection handles
stacked devices, live-image loop backing files, and Btrfs members. Unknown
protected layouts are refused. Confirmation includes device identity, followed
by revalidation, strict unmount, checked writer/UI results, and final flush.
The USB entrypoint now forwards its optional ISO argument.

Ventoy library parsers reject missing values and unknown options promptly.
Recreate/update/sync routes retain their distinct behavior and caller
confirmation contract; unsafe devices and on-target installer payloads are
refused. Setup and the post-build single-ISO copy path clean up only mounts
and temporary directories they create, on failure and success. Borrowed mounts
and caller traps are preserved. Failed unmounts retain the mount directory for
recovery and return failure. Failed copies/flushes reach the caller.

Downloads use unique adjacent temporary files and atomic publication, retaining
complete cache reuse and the existing distro checksum/signature policy. Failed
transfers cannot become completed cache files or overwrite a prior destination;
fixed partial files are not blindly resumed. ISO copying likewise publishes
only after copy, progress-UI, and flush success, preserves old destination
files on failure, and avoids the old FIFO race and inverted-status bug.
Permissions follow the caller's umask. Same-size existing Ventoy ISOs are
compared before skipping: this costs read I/O but avoids unnecessary writes
and catches equal-size corruption.

ISO workspace cleanup now uses an operation registration and ownership marker,
rather than public path globals or a stale-directory sweep. Legacy cleanup
uses the same boundary. Extraction stages retries privately and refuses
nonempty/symlink destinations. The Debian, Ubuntu, Zorin, and Windows builders
were traced: each prepares a fresh extraction directory before configuration
injection, so the new contract fits all four existing workflows. Partial
workspace initialization also unwinds owned resources and restores TMPDIR.

Validation: **148 core tests pass with native GTK checks enabled**, including
real catalog columns, selected documentation, Back/Cancel, and the real
terminal update selector. All **6 Theme Studio tests pass** with a private GTK
display and D-Bus session. The **17 new Stage 4 tests** contain matrices for
unsafe/protected targets, capacity/source checks, cancellation/replacement,
write/UI/flush/unmount failures, all Ventoy modes, malformed arguments,
transfer/cache behavior, old-file preservation, corrupt copies, caller traps,
and ISO workspace/extraction ownership. A full checkpoint suite and focused
checks passed during implementation. Bash syntax passes for 69 source files,
including the hybrid bootstrap's Bash section; changed Stage 4 scripts have
zero error-severity ShellCheck diagnostics. The existing `_locations.info`
user edits were preserved.

Device, transfer, installer, and mount operations were simulated in temporary
test fixtures. No live network downloads, disk writes, package installs, or VM
operations were performed; these checks do not replace acceptance testing on
disposable physical media. Remaining planned work starts with **Stage 5:
broader consolidation**, followed by deprecation work. Earlier inventory and
line-number references below remain historical baseline data.


Implementation update, 2026-12-14: **Stage 3 is complete**, library version
`2.66`. Compression and task reporting preserve operation failures and exact
arguments. Compression cancellation returns to the caller, directory-enumeration
failure is checked, and empty encryption passphrases are rejected. All four
compression entrypoint routes are covered, including a real worker with stubbed
7z jobs that partially fail.

The three update interfaces now use checked native/channel backends. A failed
native prerequisite stops that transaction; other channels still run and an
aggregate failure survives logs, progress dialogs, history, reboot handling,
and the updater's optional cleanup offer. Duplicate APT/PackageKit transaction
passes were removed. Manager preference and each interface's historical
Zypper policy are preserved, as are absent-store skips and best-effort
extra-repository configuration. Unattended reboot deferral and the finalizer's
update-warning/bundle-and-reseal requirements remain intact.

Legacy package-call audit:

| Callers | Stage 3 decision |
| --- | --- |
| Steam recipe's conditional install | Use the existing strict namespaced dependency helper, which treats an existing install as success. Vendor fallback runs only after native failure. Removal never enters an install path. |
| Support tool's required dialog dependency | Verify installation before selecting dialog as the UI backend. |
| Support/server package menus; Dropbox and VirtualBox recipes | Retain `InstallSoftwareFromRepo` and its historical already-installed return of `1`. These are ordinary calls/loops rather than fallback conditionals; do not silently normalize their contract. |
| Legacy installation adapter | Retain compatibility, but verify a new installation before displaying success. |
| Optional native requests | Preserve best-effort `software::add_native_package`; required callers continue using `software::check_native_package_dependency`. |

Validation: **131 core tests** pass with the real GTK tests enabled; **6 Theme
Studio tests** pass with a private GTK display/D-Bus session. The 23 new Stage 3
tests cover manager/mode matrices and failed prerequisites, missing channels,
argument fidelity, worker/report/pipeline failures, initialization failures,
Steam routes, updater cleanup, and finalizer warning policy. A real terminal
`dialog` test uses a PTY to select all channels, display a failed result, and
quit while retaining that failure. Bash syntax passes for 69 source files,
including the hybrid bootstrap's Bash section; changed Stage 3 sources have
zero error-severity ShellCheck diagnostics. No live package upgrades, media
writes, installation, or VM operations were performed. Existing `_locations.info`
user edits were preserved.

The remaining planned work starts with **Stage 4: media/download safety**,
followed by broader consolidation and deprecation work. Original function
counts and usage inventory below remain historical baseline data.


Correction to the GTK follow-up, 2026-12-14: **version 2.65** fixes the column
shift introduced by 2.64. Zenity 4 retained the bare `--` as the first data
cell, so descriptions, numbers, and names moved into the wrong columns. The
picker now passes static row arguments without that separator and uses harmless
leading display padding for descriptions beginning with a dash. Numbers and
selectable function names are unchanged. Static rows also avoid the extra-row
and slow-loading behavior observed while testing Zenity's streamed-input path.

Revalidation now includes actual GTK widgets on a private Broadway display,
rather than only option parsing and mocked selections. The native tests verify
all passed row values, the complete catalog's model count, rendered column
values, selected-function documentation, Back, and Cancel. Special cases cover
dash-prefixed text, a literal `--` description, Unicode, quotes, and pipes.
All **108 core tests pass with native GTK checks enabled**, including all 47
module-bootstrap subtests. All **6 Theme Studio tests pass** with a private GTK
display and D-Bus session; their initial headless/sandbox failures were resolved
by providing those services. Bash syntax checks pass for 68 files and the
hybrid bootstrap's Bash portion; error-severity ShellCheck diagnostics are zero.
No live installation, autologin, package, media, or VM changes were performed.
Native test instructions are in [core documentation](../core/README.md), with
[real GTK regressions](../core/tests/test_library_gtk_native.py) and a
[test-only widget probe](../core/tests/zenity_gtk_probe.c).

Follow-up fix, 2026-12-14: **version 2.64** fixes GTK developer-help startup.
A dash-prefixed function description was being interpreted as a Zenity option.
The picker now places `--` before its row data. A regression test reproduces the
original error with the real Zenity 4.2.1 parser and confirms that the corrected
arguments reach GTK display initialization. This test runs without a display;
it does not exercise window interaction. All **106 core tests pass**; the two
stale-version guard tests also pass with the current version derived from the
library. The earlier mocked-UI checks did not cover this parser failure.

Implementation update, 2026-12-14: **Stage 2 is complete**, library version
`2.63`. Dependency lookup and execution are separate, source/download failures
are preserved, and all required configuration must load before readiness is
exported. Sourcing preserves caller arguments and `main`; explicit library
commands use `library::main`. Developer help uses a content-validated,
atomically written description cache and a fresh live function inventory.
Terminal/Zenity selection and YAD refresh/cleanup are covered, including help
from temporary downloads after their files have been removed. Explicit
`--clean` preserves caller settings, and `--selfcheck` propagates checker
failures. The legacy `set +u` behavior is retained and documented.

All **105 core tests pass**, including the previous 66 tests and 39 Stage 2
checks, with subtests for all **47 shipped module bootstrap functions**.
Syntax checks passed for 68 Bash files and the hybrid bootstrap's Bash portion;
ShellCheck found zero error-severity diagnostics in the changed Stage 2 scripts.
A local timing check of help-list generation took about 0.09 seconds cold and
0.04 seconds warm, excluding library initialization; this is a single local
measurement, not an end-to-end startup benchmark. Tests use isolated files and
mocked downloads/UI commands; no live installations, privilege changes, or VM
operations were performed. Stages **3–6 remain pending**. See the
[loading/help contract](../core/README.md), [loader tests](../core/tests/test_library_loading.py),
and [help tests](../core/tests/test_library_help.py).

Implementation update, 2026-12-14: **Stage 1 is complete.** The broken hardening,
Plex, PPA, Preseed cancellation, Whonix image-discovery, and Minecraft setup
routes have been repaired. Minecraft generation now copies the maintained
standalone module through the existing `--write FILE` interface. Regression
coverage includes cancellation, failures, account/home selection, repeated
setup, generated-script checks, and existing VM skip/refresh behavior. All
**66 core tests pass** (48 existing plus 18 new route tests). Shell syntax
checks pass; error-severity ShellCheck diagnostics are zero. No live package,
autologin, VM, or media operations were performed. This records the earlier Stage 1 checkpoint; Stage 2 status is shown above.

The review and usage CSV below remain snapshots of the original baseline;
their source line numbers and reachability counts have not been regenerated
after these repairs. See [core documentation](../core/README.md) for the updated
Minecraft setup contract and [route tests](../core/tests/test_workflow_routes.py)
for executable coverage.

## Historical baseline

Review date: 2026-12-13. Baseline: commit `8b2f760`, library version `2.62`, plus the existing working-tree change to `core/_locations.info`. The following is the original pre-implementation analysis; no runtime code had changed at that checkpoint. The pre-existing edit was left intact.

The library should be consolidated incrementally, with compatibility wrappers. There are useful retirement candidates, but deleting everything without an entrypoint reference would be unsafe. More urgent than reducing function count are existing error-propagation bugs and broken menu/recipe targets.

## Scope and usage map

The review covers `core/_rtd_library` (37,175 lines), Linux bootstrap/configuration/finalization, module entrypoints, `_rtd_recipies.info`, registration metadata, Python GUI delegates, and generated installer/launcher scripts. Windows and native macOS setup do not source the Linux library. The macOS-KVM tools run on Linux and do use it.

The inventory contains **418 top-level function definitions, including the library CLI's `main`**. Bash itself was used to read function declarations from a definition-only copy, excluding initialization and dispatch. This avoids treating functions inside the Minecraft generated-script heredoc as live library definitions. Nested helpers defined when their containing function runs are reviewed through that containing function, rather than counted as separate top-level APIs.

There are **54 entrypoint scripts that source the library or delegate loading it**, plus the recipe file. Those sources reference **223 library symbols**. Following literal function references and callback names through the library, with CLI and initialization roots included, reaches **344 functions** and leaves **74 without an entrypoint path**. Of the 74, **57 have neither a reference from those external consumers nor another library function**. These are conservative reference counts, not runtime call counts: capability checks, quoted callback names, and generated-script references are included; comment-only references and tests are excluded. Every recipe is treated as potentially selectable because bundle names are constructed dynamically.

The [complete function inventory](RTD_LIBRARY_USAGE.csv) gives each definition's line, external consumer paths, referring library functions, and reachability classification. The entrypoint appendix below gives the reverse mapping. Symbol references alone do not prove that a branch works; the workflow findings below address that distinction.

Public documentation explicitly supports interactive sourcing and direct function use. Consequently, absence from repository entrypoint paths is evidence for deprecation review, not proof that no downstream consumer exists. In particular, do not delete helpers simply because their **direct** entrypoint count is zero: `system::find_vm_bridge`, for example, is used by eight VM builders.

## Existing robustness findings

### 1. High: dependency loading can report success after source failure

Evidence: `_rtd_library:3733–3878`, `dependency::search_local`, `dependency::file`, and `library::apply_rtd_defaults:36735`.

The local loader unconditionally returns zero after `source`. The downloaded-file loader executes `rm` after `source` and returns the cleanup status. Both isolated reproductions sourced a file containing `return 37`; both reported status **0**. Defaults initialization also logs failed dependency loads and continues, after which `library::check_status` marks the library loaded.

Effect: a broken branding, locations, or recipe file can leave partially initialized state while entrypoint bootstrap checks find the two sentinel functions and accept the load. Downloads that fail can also leave temporary files. `dependency::file FILE MIN_VERSION` checks the version on its already-loaded fast path, but does not enforce that minimum after loading a local or downloaded file.

Recommendation: preserve and propagate source status, clean up on every exit, validate the requested version and capabilities after every load, and mark initialization complete only after required dependencies succeed. Define which configuration files are optional before making defaults initialization strict. This affects essentially every library consumer.

### 2. High: some reachable menu and recipe actions call nonexistent functions

| Workflow and evidence | Broken target | Required correction |
| --- | --- | --- |
| Security Tool → Ubuntu hardening; `_rtd_library:19771–19779` | `security::install_clamav`, `security::install_rkhunter`, `security::install_auditd`, `security::install_fail2ban` | Map to the existing `security::configure_*` functions after checking intended install/configure behavior. |
| Bundle managers → Media/Streaming Servers; `_rtd_recipies.info:513` | `software::from_snapcraft` | Use `software::from_snapcraft.io`; preserve removal argument handling. |
| Linux OEM server setup → Minecraft; `_rtd_library:24070` | `system::minecraft_server_launcher` | Select a supported launcher implementation; `template::minecraft_server_launcher` requires `--write FILE` and cannot be substituted by renaming alone. |
| Same Minecraft setup branch; `_rtd_library:24077–24092` | `toggle_oem_auto_login` without its namespace; hardcoded account `tangarora` | Use the configured target user and the namespaced helper, with checked results. |
| Simple Support Tool → PPA report on Pop!_OS; module line 786 | `oftware::rtd_ppa_checker` | Correct the missing `s`. |
| Preseed generation → cancel configuration prompt; `_rtd_library:8797` | `dialog::yesno` | Use an existing yes/no API and preserve cancellation semantics. |
| Whonix → image discovery fallback; `_rtd_library:32508` | `whonix::_need_root` | Replace with the intended privilege mechanism or implement the missing helper. The entrypoint already requires root, so verify whether this fallback is needed. |

An isolated hardening-menu run selecting options 2, 3, 4, and 7 produced four `command not found` failures. The other rows are supported by static target resolution. These are existing failures, not hypothetical refactor regressions.

The generated Minecraft launcher also calls `find_active_newtork_interface` at line 35787, while its generated definition is `find_active_network_interface`. The separate module entrypoint uses the correctly spelled name. Reconcile this divergence before retaining or retiring the generator.

`system::os_pretty_name` is also referenced but undefined in the finalizer and bundle-manager dashboard. Both have fallbacks, so this degrades displayed information rather than stopping the workflow. VM GTK ↔ TUI function references are supplied by sourcing the counterpart script; they should not be misclassified as missing library APIs.

### 3. High: raw ISO writing has weaker validation than the Ventoy path

Evidence: `create_physical_media_from_iso:16158–16304`; callers are `rtd-make-bootable-usb-drive` and the shared ISO post-build menu.

The helper accepts a free-text destination after listing removable drives, does not revalidate it as an eligible whole disk, does not check the source file or capacity before writing, and uses unquoted `dd if=${target_iso} of=${USBTargetDevice}`. A path containing spaces splits into multiple operands. The `dd | dialog` pipeline and subsequent `clear` conceal the writer's status. Mounted target partitions are not explicitly unmounted here. The drive-description loop also relies on an uninitialized/shared `i`.

Recommendation: retain the public helper while moving its implementation to a dedicated validated disk-writer backend. Validate source, target, root/system-disk exclusion, capacity, mounted descendants, confirmation, write status, and final flush. Reuse device inspection concepts from Ventoy, but do not merge raw ISO writing with Ventoy installation: their disk layouts and user intent differ. No device writes were performed during this review.

### 4. Medium: compression wrappers discard worker failures

Evidence: `tool::compress_all_items_here:18413`, `tool::compress_provided_items:18548`; four `rtd-7z-*` entrypoints.

The worker correctly populates success/failure arrays and returns failure. Both wrappers deliberately enter an empty successful branch or continue after failure, then return the report/UI status. A stubbed worker returning 23 with one failed item produced a failure message but final status **0** from `compress_provided_items --noprompt`.

Recommendation: preserve worker status through report generation. Extract shared prompting/reporting into helpers, retaining the two item-selection entrypoints. Specify whether `--encrypt --noprompt` should be supported: it currently still opens a password dialog. Keep passphrase cancellation distinct from archive failure and retain filenames as array elements.

### 5. Medium: update implementations duplicate work and lose failures

Evidence: `software::update_system_txt:21617–21701`, `software::update_all_ui:21703`, `software::update_system:23648`, plus `rtd-update-system`, Simple Support Tool, and VM finalization.

The text updater repeats APT upgrade/full-upgrade/autoremove sequences and repeats the PackageKit update. It proceeds after a failed native-update subshell and returns the final reboot-offer status. A stubbed DNF upgrade returning 42 still yielded updater status **0** when subsequent reporting/reboot checks succeeded. The interactive implementation pipes output through a progress dialog and later shows completion without aggregating selected channel failures. Zypper policy is duplicated between implementations and includes both `up` and `dup` in the text path; these should be an explicit distribution policy, rather than deduplicated blindly.

Recommendation: introduce one checked backend per update channel and keep UI/text wrappers. Aggregate results explicitly across native packages, Snap, and Flatpak. Preserve noninteractive reboot deferral. The finalizer currently treats updates as best effort, but requires bundle and reseal success before shutdown; make any change to that policy explicit. Do not equate stricter update reporting with authorization to stop all finalization after every optional-channel failure.

### 6. Medium: malformed option values can hang instead of failing

Evidence: `oem::ventoy::setup_usb:17720`, including `--device` parsing. With nounset disabled, an omitted value leads to `shift 2` failing while the argument remains in the loop. An isolated `setup_usb --device` run exceeded a 0.3-second timeout without reaching device operations.

Recommendation: validate the presence and type of every value before shifting and reject unknown options. Apply the same review to repeated parsers in media, VM, desktop, and downloader helpers. Do not globally enable `set -e` as a substitute: Bash suppresses it in several conditional-call contexts used by these scripts.

### 7. Medium: developer-help caching is incorrect and expensive

Evidence: `library::__load_desc_cache:36360`, `library::__get_function_description:36453`, `library::list_loaded_internal_functions:36557`.

* The warm-cache condition `${#__RTD_DEVHELP_LIST[@]:-0}` is invalid Bash substitution. A second-call reproduction reports `bad substitution` and status 1. `bash -n` and ShellCheck's error-only pass do not catch this runtime expansion.
* Cache records use colons to separate function names from descriptions, but names themselves contain `::`. Saving and reloading `system::log_item` produces key `system` and value `:log_item:...`.
* Source lookup and cache identity use `$0`, which points to the entrypoint when sourced, rather than the library. Documentation extraction can therefore scan the wrong file and cache against the wrong modification time.
* `awk` receives a function name containing `()` as an unescaped regular expression. It does not reliably match the literal declaration, relying on the header-table fallback.
* Description lookup runs in `$(...)` per function. In-memory cache mutations disappear with the subshell, and each miss scans source and rewrites disk cache. The existing header map is built but not used for a direct fallback lookup.

Recommendation: capture the library source path once, parse the catalog/documentation in one pass, use a delimiter/encoding compatible with namespaced symbols, write cache atomically once, and validate both cold and warm cache paths. Keep CLI flags and output formats stable for their consumers. The CLI's undocumented YAD viewer uses a fixed `/tmp/yad_doc.txt` and `pkill yad`, which can interfere with other viewers; use a private temporary directory and tracked child PIDs.

### 8. Medium: sourcing changes caller state and generic task execution hides errors

Evidence: library initialization line 717 (`set +u`), CLI `main` definition line 36902, dispatch line 37174 (`main $*`), and `software::add_software_task:22103`.

Loading disables the caller's nounset option globally, installs a generic `main`, and dispatches if source arguments are nonempty. Dispatch with `$*` splits arguments and expands globs. Most copied loaders pass an empty source argument deliberately; several older direct source paths do not. `rtd-macos-kvm`, theme-manager, and VM GTK explicitly manage stricter shell options, so restoring/changing options requires consumer review.

The generic task helper invokes `${*}` and reports failure with a successful `printf`. An isolated `false` task returns **0**; a single argument `one item` reaches a stub command as **two arguments**.

Recommendation: namespace the library CLI function, use quoted `"$@"`, and separate execution from sourcing while keeping documented CLI behavior. Decide and document the shell-option contract before changing it. Retire the unused generic task helper with its deprecated menu caller, or preserve arguments and command status if keeping it.

### 9. Medium: package helper contracts must remain distinct

Evidence: `software::add_native_package:22478`, `software::check_native_package_dependency:23196`, `InstallSoftwareFromRepo:22344`, core README, and existing native-package policy tests.

`add_native_package` intentionally returns success for best-effort unavailable/failed requests. The dependency checker verifies installed state and returns failure for required packages. They must not be merged into a single ambiguous success contract.

`InstallSoftwareFromRepo` returns 1 for an already-installed package, and can report success after a best-effort install did not install anything. It is still used by recipes, Simple Support Tool, and server menus. The Steam recipe at `_rtd_recipies.info:748` enters its vendor-download branch when this wrapper returns success, so normalizing its return codes without checking this caller changes behavior.

Recommendation: introduce a namespaced install/report wrapper with a defined result, migrate each caller, and retain an adapter for the legacy name. Audit recipe success separately: a sequence of best-effort installers can return zero despite partial installation. A completion marker currently means recipe success, not proof that every requested application exists.

### 10. Medium: temporary resource ownership needs clearer cleanup

Evidence: `oem::ventoy::setup_usb:17832–17861` and `system::cleanup_and_finish:12632`.

After mounting a partition, Ventoy setup has several `|| return 1` exits before its unmount/rmdir block. An error in copying, theme installation, or branding can leave a mount and temporary directory behind. The generic ISO cleanup uses mutable global directories, including `$script_dir/custom`, instead of a manifest of resources created by that operation.

Recommendation: establish per-operation resource ownership and cleanup on failure/cancellation, preserving pre-existing mounts and files. Avoid a library-global EXIT trap that would overwrite an entrypoint's trap; use a scoped worker/subshell or save and restore traps where state must persist.

## Consolidation and retirement decisions

| Functions or group | Disposition | Compatibility requirement |
| --- | --- | --- |
| `system::find_vm_bridge_gemini` and `system::find_vm_bridge` | Consolidate on the latter's public name; the former has no traced caller. The alternate implementation's one-query approach is worth incorporating. | Preserve `bridge=...`, `network=...`, and `NONE` output and statuses; test physical bridge, active default, other active network, defined-only network, and no network. Use stable `--name`/machine-readable data rather than locale-dependent table parsing. |
| `system::download_and_manipulate_iso_debian`, `rtd_oem_ubuntu_auto_install_iso_builder` | Deprecate existing forwarding aliases. Both already delegate to `oem::task::auto_install_iso_*`. | Keep one-line wrappers for downstream scripts and interactive users until an announced removal boundary; no repository entrypoint migration is needed. |
| `display_software_installation_choices_gtk` and `software::add_software_task` | Strong retirement candidates as an unused deprecated chain. The menu constructs `recipe_...`, inconsistent with `recipe:_...`. | Remove together only after public API deprecation; do not remove the two active `software::display_bundle_*_choices_gtk` functions. |
| `system::create_iso_image_debian` | Retire obsolete assembler after deprecation; active OEM tasks use the shared repacker. | Preserve legacy parameters through a deliberate adapter if external support is required; do not alias it directly because it depends on globals and different boot metadata. Its `rc=$(post_build_menu ...)` also mistakes UI output for status. |
| `system::create_physical_media_from_ubuntu_iso`, `system::find_download_ubuntu_iso` | Consolidate overlapping ISO download/build internals with current Ubuntu resolver/build pipeline; no traced entrypoint path. | Preserve interactive release selection, supplied-ISO behavior, signature policy, output globals, and post-build actions if retained as public wrappers. |
| `rtd_oem_turn_on_gui_network_management`, `system::_turn_on_gui_network_management`, `_enable_service`, `_disable_service` | Review as an obsolete networking chain. Current registration uses `system::prepare_ubuntu_desktop_networking`. | Do not blindly alias: current preparation intentionally avoids altering server networking live; old code has different service-changing behavior. |
| `tool::compress_all_items_here`, `tool::compress_provided_items` | Retain public APIs; extract their common confirmation, encryption, timing, reporting, and status handling. | Preserve directory scan versus explicit item selection, hidden-file/archive filtering, spaces, cancellation, and failure arrays. |
| `software::update_system`, `software::update_system_txt`, `software::update_all_ui` | Merge channel implementations; retain text/UI/legacy entry APIs. | Preserve unattended behavior, distro policy, channel selection, reports, and reboot decisions; fix result aggregation first. |
| `software::add_native_package`, `software::check_native_package_dependency`, `dependency::command_exists` | Keep separate contracts; share lower-level package-manager detection and request resolution. | Best-effort package requests, required package verification, and command-to-package resolution are different operations. |
| `InstallSoftwareFromRepo` | Migrate to a namespaced adapter after auditing callers. | Already-installed status and the Steam recipe's branch behavior require explicit migration, not search-and-replace. |
| `rtd_ui::*`, `dialog::*`, `zenity::*`, `yad::*` | Gradually converge common UI behavior behind `rtd_ui`; retain adapters where used. | Backend-specific result formats, selection streams, stderr/stdout, and cancel/ESC codes are part of the API. Progress and transfer widgets are not equivalent to simple message dialogs. |
| `software::display_bundle_install_choices_gtk`, `software::display_bundle_removal_choices_gtk` | Keep while `rtd-oem-bundle-manager-legacy` remains shipped/registered. Share recipe execution/ledger logic with current manager. | Preserve `--remove`, completed-bundle records, retry behavior, and legacy GUI launchers. |
| `kvm::make_vm_now_from_*` | Retain distro-specific entrypoints; extract genuinely shared validation, disk creation, VM definition/waiting, and metadata writing. | Keep cloud-init, Preseed, Kickstart, AutoYaST, Windows unattended XML, boot media, and OEM handoff distinct. |
| `system::generate_cloudconfig` / `template::cloud_config`, `system::make_preseed_cfg` / `template::preseed_cfg::*`, analogous Kickstart/AutoYaST pairs | Keep wrapper/template separation; share escaping and validation where applicable. | They perform option/state preparation versus content rendering. Similar names are not evidence of duplicate responsibilities. |
| `template::minecraft_server_launcher` and module Minecraft implementation | Reconcile or retire generator only after repairing the server-setup workflow. | Current caller's misspelled namespace makes it appear unreferenced; that is a broken integration, not proof the feature is unnecessary. |
| Unreached KDE, SSH, rsync, disk encryption, VM backup, Agama, and miscellaneous utilities | Product/API decision required; retain pending that decision. | These are distinct capabilities, often documented for direct use. Absence of a shipped menu route is not an equivalence or obsolescence finding. |

47 module scripts contain their own `rtd::bootstrap_library` definition. Consolidate their behavior and generate/synchronize the small fallback loader, or install a stable bootstrap file beside entrypoints while retaining standalone download support. A loader cannot depend on the full library it is supposed to locate. In the common copied implementation, `loaded_version` is declared empty and tested before `ok` initializes it, so its early loaded-library shortcut never succeeds. Avoid replacing all loaders before standardizing failure/version/capability checks and testing relocated, installed, and standalone execution.

## Efficiency priorities

1. **Batch package transactions within a manager and request type.** Native requests currently run individual installed/availability checks and one package-manager transaction per package; dependencies may repeat these checks. Preserve best-effort behavior by falling back to individual requests when a batch fails. Separate packages, DNF groups, and Zypper patterns. Cache capability and distribution detection per process; invalidate repository/install-state caches after changes.
2. **Remove redundant update transactions after establishing policy.** The duplicated APT/PackageKit work is more consequential than shaving a few Bash statements. Retain the package manager's own lock/metadata semantics.
3. **Fix help generation to parse once and save once.** Correctness fixes in finding 7 also remove repeated whole-file reads, process launches, and cache rewrites. Avoid a new cache that can become stale when recipes or plugins add functions.
4. **Make logging cheap after initialization.** `system::log_item` always calls `determine_logfile` in a subshell and launches `date`; even the cached-path check occurs after basename/source inspection. Use the existing writable `_LOGFILE` directly, resolve again on failure, and consider Bash's built-in timestamp formatting. Keep logs reliable before defaults initialization and across privilege re-exec. Fix the `log_ico`/`log_icon` typo and make scratch variables local while touching this code.
5. **Use a rolling compression worker pool if throughput justifies it.** The worker already bounds process count and per-process threading, which is good. It currently waits for an entire batch before scheduling the next, so one large archive can leave slots idle. A rolling pool must preserve item/PID mapping, failure reporting, Bash 4.4 support, and memory limits.
6. **Split the monolith for ownership and selective loading only after measuring startup.** A definition-only load measured about 33 ms median across ten local runs, including Bash process startup. This excludes real initialization, configuration loading, filesystem work, and network fallback; it is not an end-to-end startup benchmark. Lazy loading may help small tools but creates compatibility risks for `declare -F` checks, recipe discovery, and directly sourced public functions. Keep the existing `_rtd_library` façade until those contracts are covered.

## Workflow walkthrough and preservation requirements

Every source/delegating entrypoint is listed in the appendix. The following table groups their operational paths, including alternate UI and generated-script paths. “Reviewed” means source-level control/data-flow review plus the stated automated checks; it does not mean a live installation or device operation was executed.

| Workflow | Path through library and delegates | Preservation requirements / current gaps |
| --- | --- | --- |
| Linux initial bootstrap | `rtd-me.sh.cmd` → library → `oem::register_all_tools` → `rtd-oem-linux-config.sh`; registration consumes locations metadata. | Preserve install paths, registration/launcher metadata, and second-stage args. Check every stage's status before emitting completion; the outer `tee` pipeline can hide failures without explicit pipeline status handling. |
| Automated OEM registration | generated installer commands → `rtd-oem-enable-config.sh` → local library → networking preparation, tools/launchers, sudo/login setup → finalizer registration. | Preserve noninteractive operation and desktop environment across elevation. Do not change server networking live. Existing tests cover generated bootstrap and networking invariants. |
| VM finalization / first-user handoff | installed guest → finalizer → best-effort update → bundle manager `--noninteractive` → reseal `--prepare-only` → ready marker/status → shutdown. | Required bundle/reseal failure must keep the machine available for diagnosis and retain retry marker. GNOME/GDM, Ubuntu graphical OEM wizard, Fedora, and SUSE paths differ. Existing tests cover these contracts, but not every real guest boot. |
| VM template construction | VM TUI server/VDI selection → one of eight distro builders → configuration/template functions → disk/ISO/virt-install → definition/start waits → metadata. | Preserve `--wait=-1`, detached installer lifetime across launcher hangup, installer reboot/disk boot, and removal of persistent install media without disrupting the live installer. Retain every existing TUI action and its GTK counterpart. |
| VM GTK / clone / CI/CD / maintenance | GTK sources TUI helpers; clone calls may run locally, construction/settings/maintenance launch terminal payloads; template clone → customization / optional Ansible pull. | Do not rename underscore-prefixed clone helpers used by GTK. Preserve embedded-action mode, shell quoting, metadata category/labels, libvirt connection, dry-run, and failure display. Cleanup currently records `$?` after `!`, displaying 0 instead of the failed command's actual status (`rtd-vm-tool:1274–1278`). |
| macOS guests on Linux | macOS-KVM CLI/GTK → dependency/install-image helpers → boot assets/system disk → VM definition; GUI delegates to CLI. | Preserve modern versus legacy installer routes, host requirements, writable per-VM firmware state, paths with spaces, and operation statuses. These helpers are unrelated to native macOS setup. |
| Whonix | CLI → context/version/bundle discovery → verified download → extraction/staging → networks → VM definitions/extra workstation. | Preserve verification, existing-version skip/refresh, image ownership, and network idempotency. Repair the missing discovery fallback helper before moving code. |
| Automatic installation ISOs | Simple Support Tool → Debian/Ubuntu/Zorin/Windows OEM task → resolver/verification → extraction/injection → repack → post-build USB/Ventoy/QEMU menu. | Preserve supplied/cached ISO behavior, signatures, BIOS/UEFI boot entries, output path/global state, and cleanup ownership. Raw USB writing requires finding 3's fixes. |
| Ventoy GUI and CLI | GTK → `rtd-ventoy-usb` → select/confirm device → `setup_usb` → recreate/update/sync-only → copy/classify ISOs/theme/config. | Recreate may wipe; update must preserve data; sync-only must not install Ventoy. Preserve caller-confirmation contract, partition style/reserved space, and mount ownership. Missing-value parser and failure cleanup need correction. |
| Bundle managers and recipes | current/legacy GUI or default-install CLI → dynamic `recipe:_...` dispatch → package channels → completed ledger. | Preserve recipe discovery and all recipes, including dynamically selected ones, `--remove`, retry, and default flags. Do not replace required checks with best-effort installation. Existing tests verify selected recipe policies, not all package availability. |
| System update / self update | update tool → text/UI channel helper; self-update → repository replacement and re-registration. | Keep optional channels and reboot policy explicit; retain registration APIs. Update result aggregation and repeated transactions need correction. Bootstrap/update failures must not be hidden by later reporting. |
| Desktop themes/tweaks | GTK → theme-manager or tweaks backend → explicitly mapped GNOME functions; KDE theme-manager opens native settings, while recipes call selected KDE library APIs; look-switcher delegates to theme-manager. | Keep user-session execution, GNOME profile names, Qt5/Qt6 differences, extension schemas, shell reload behavior, and settings scope. “Private” GNOME helpers are called by the tweaks module and cannot be removed as internal-only. |
| Theme Studio | launcher → `rtd_ui` prompts/admin/dependency checks → Python application; extension repair is separate. | Preserve setup flow and package names per distro. Studio's Python `main` and local `dialog` helpers in unrelated scripts are not library calls. |
| Compression and administration | four 7z commands → two compression wrappers → worker; other admin tools → targeted system/security helpers or local commands after bootstrap. | Preserve each CLI's arguments and exit status; no blanket merge of distinct commands. Many wrappers load the library only for bootstrap/logging, which suggests a future smaller core. |
| Support/security menus | support/security entrypoint → selected library callback → system report, malware/hardening, update, ISO, package task. | Enumerate all menu targets, cancellation and return-to-menu paths. Fix the hardening, PPA, Preseed-cancel, and Minecraft target errors above. |
| Backup, hardware dashboard, application runner, games, Steam utilities, VPN router, AI chat | Python frontends where present → Bash backend → dependency/admin/logging helpers → module-local operation. | Preserve dependency failure handling and GUI↔CLI arguments. Backup encryption/cancellation, app verification, and router configuration remain module-specific; consolidating bootstrap must not change them. |
| Standalone/native commands | native Windows/macOS setup; check-sec, NordVPN, Minecraft module, organize-everything, extension installer, script picker, and other local tools. | No direct library load in these standalone paths; several carry local copies of dialog cleanup. `rtd-script-menu` has an unused library filename setting and dispatches other commands; it is not itself a library consumer. Renaming invoked tools can still break delegates/registration. |

## Change sequence and acceptance checks

1. Fix existing missing targets and failure/argument propagation with focused regression checks. Capture existing intended success, cancellation, and optional-failure behavior before changing return codes.
2. Stabilize the loader contract: local/installed/relocated/downloaded library; unavailable network; corrupt dependency; source failure; version too old; stale exported variables; second source; partially loaded library; and Bash 4.4 gating. Verify `--help` and normal arguments do not accidentally dispatch the library CLI while sourcing.
3. Consolidate duplicate implementations behind their existing public names. Check every external consumer in the inventory and the full downstream caller chain for each changed function, including literal callback tables, recipes, and generated scripts. Use adapters where args, globals, outputs, or statuses differ.
4. Run route-level mocked checks that assert selected targets, argument vectors, required-call order, failure propagation, cancellation, stdout/stderr, and cleanup. Snapshot generated Preseed/Kickstart/AutoYaST/cloud-init/Windows config and validate it structurally. Exercise both cold and warm help caches.
5. Run isolated VM/media acceptance tests before claiming end-to-end compatibility: Ubuntu GNOME/Kubuntu, Debian GNOME/non-GNOME, Fedora GNOME/KDE, SUSE, Windows, macOS guest paths, Whonix, template clone/CI-CD, and Ventoy recreate/update/sync-only on disposable media. Include privilege re-exec and headless GUI fallback. Verify bundle failures and reseal failures never trigger ready/shutdown.
6. Deprecate unused public names; update help catalog, README examples, registrations, launchers, recipes, and generated commands together. Remove aliases only at an explicit compatibility boundary. Do not combine deletion, loader redesign, package policy changes, and VM refactoring in one patch.

## Checks performed and limits

* `python3 -m unittest discover -s core/tests -v`: **48 tests passed**. These cover OEM handoff, Debian/Fedora/SUSE generation, KDE behavior, cloud configuration, package policy, compression recipe, install-media handling, and VM finalization/watcher lifetime.
* `bash -n`: **68 Linux Bash files passed**. Full-file checking of hybrid `rtd-me.sh.cmd` encounters the intentional Windows CMD section; its Bash portion, up to the Windows label after the unconditional exit, passed separately.
* `shellcheck -S error -f json core/_rtd_library`: **zero error-severity diagnostics**. This is not a warning-free lint result and did not reveal the runtime cache expansion problem.
* Isolated, stubbed reproductions confirmed local/downloaded source-status loss, compression-status loss, update-status loss, malformed Ventoy argument looping, warm help-cache expansion failure, namespaced cache-key corruption, hardening callbacks, and generic-task argument/status loss. No package installations, privilege prompts, network downloads, disk writes, reseals, or real VM deployments were performed.

At the original audit checkpoint, no proposed runtime refactor had been implemented. That baseline identified compatibility requirements and existing failures. The implementation updates above record subsequent changes and validation; automated tests establish the stated contracts rather than a blanket guarantee for every real system.

## Entry-point symbol references

These are exact library-symbol references outside comment-only lines, including checks and callback strings. The recipe row represents dynamically selectable bundles. A zero direct reference count does not imply zero transitive dependencies. See the CSV for the reverse function-to-consumer mapping.

**[core/_rtd_recipies.info](../core/_rtd_recipies.info)**

`InstallSoftwareFromRepo`, `dependency::command_exists`, `dialog`, `gnome::set_ui_common_tweaks_for_user`, `kde::set_font_preferences`, `kde::set_global_look_and_feel`, `kde::set_icon_theme`, `kde::set_wallpaper`, `oem::check_boot_splash_screen_enable`, `oem::deploy_themes`, `oem::register_wallpapers_for_gnome`, `oem::remove_non_western_latin_fonts`, `oem::rtd_tools_make_launchers`, `security::enable_firewall`, `software::add_gnome_extensions`, `software::add_native_package`, `software::check_native_package_dependency`, `software::ensure_restricted_codecs`, `software::from_flathub.org`, `software::from_snapcraft.io`, `software::is_native_package_installed`, `software::remove_native_software_package`, `software::vendor_download_and_install`, `system::distribution_type`, `system::run_command_in_gnome_user_session`, `system::tune_system_power_profile`, `tool::up_2_date`, `write_error`, `write_information`, `write_status`, `write_warning`

**[core/rtd-oem-enable-config.sh](../core/rtd-oem-enable-config.sh)**

`dependency::command_exists`, `oem::register_all_tools`, `oem::rtd_tools_make_launchers`, `system::add_or_remove_login_script`, `system::distribution_type`, `system::ensure_directory_exists`, `system::log_item`, `system::prepare_ubuntu_desktop_networking`, `system::set_oem_elevated_privilege_gui`, `system::toggle_oem_auto_elevated_privilege`, `system::toggle_oem_auto_login`, `term::configure_tty_console_font`, `write_error`, `write_information`, `write_status`

**[core/rtd-oem-linux-config.sh](../core/rtd-oem-linux-config.sh)**

`dialog`, `oem::deploy_themes`, `oem::rtd_reset_default_environment_config`, `oem::setup_choices_server`, `software::check_native_package_dependency`, `system::distribution_type`, `system::log_item`, `system::rtd_oem_reseal`, `system::rtd_oem_reseal::_complete_gdm_first_user`, `system::rtd_oem_reseal::_install_guest_additions`, `system::rtd_oem_reseal::_virtualization_context`, `system::wait_for_internet_availability`, `ubuntu::enable_plymouth_theme`, `write_error`, `write_information`, `write_warning`

**[core/rtd-vm-template-finalize-linux.sh](../core/rtd-vm-template-finalize-linux.sh)**

`software::update_system_txt`, `system::add_or_remove_login_script`, `system::distribution_type`, `system::rtd_oem_reseal`, `system::rtd_oem_reseal::_finalize_shutdown`, `system::rtd_oem_reseal::_virtualization_context`, `system::set_oem_elevated_privilege_gui`, `system::toggle_oem_auto_elevated_privilege`, `system::toggle_oem_auto_login`

**[modules/Security-tool.mod/rtd-security-tool](../modules/Security-tool.mod/rtd-security-tool)**

`dialog`, `library::apply_rtd_defaults`, `security::change_disk_pass`, `security::check_if_password_pOwned`, `security::configure_auditd`, `security::configure_clamav`, `security::configure_fail2ban`, `security::configure_rkhunter`, `security::enable_firewall`, `security::harden_ubuntu`, `security::install_AIDE`, `security::scan_for_malware`, `security::secure_password_policy`, `security::sysctl_hardening`, `system::log_item`

**[modules/Theme-Studio/rtd-theme-studio](../modules/Theme-Studio/rtd-theme-studio)**

`rtd_ui::backend`, `rtd_ui::message`, `rtd_ui::yes_no`, `security::ensure_admin`, `software::check_native_package_dependency`, `software::is_native_package_available`, `software::is_native_package_installed`, `system::distribution_type`, `write_warning`

**[modules/light-weight-office-games.mod/rtd-light-weight-office-games](../modules/light-weight-office-games.mod/rtd-light-weight-office-games)**

`dialog`, `security::ensure_admin`, `software::check_native_package_dependency`, `software::ensure_flatpak_package_managment`, `software::from_flathub.org`, `system::determine_logfile`, `system::log_item`, `write_error`, `write_information`, `write_warning`

**[modules/macos-kvm.mod/rtd-macos-kvm](../modules/macos-kvm.mod/rtd-macos-kvm)**

`macoskvm::define_vm`, `macoskvm::ensure_installer_dependencies`, `macoskvm::ensure_system_disk`, `macoskvm::ensure_vm_dependencies`, `macoskvm::fetch_installer_image`, `macoskvm::prepare_host`, `macoskvm::stage_boot_assets`, `security::ensure_admin`, `write_error`, `write_information`, `write_status`, `write_warning`

**[modules/macos-kvm.mod/rtd-macos-kvm-gui](../modules/macos-kvm.mod/rtd-macos-kvm-gui)**

`software::check_native_package_dependency`, `system::distribution_type`

**[modules/oem-app-runner.mod/rtd-oem-app-runner](../modules/oem-app-runner.mod/rtd-oem-app-runner)**

`dialog`, `library::apply_rtd_defaults`, `pause::for_input`, `security::ensure_admin`, `software::check_native_package_dependency`, `system::log_item`, `write_error`, `write_information`, `write_warning`

**[modules/oem-bundle-manager.mod/rtd-oem-bundle-manager](../modules/oem-bundle-manager.mod/rtd-oem-bundle-manager)**

`security::ensure_admin`, `software::add_native_package`, `software::check_native_package_dependency`, `software::list_bundles`, `system::distribution_type`, `system::log_item`, `system::preserve_graphical_session_environment`

**[modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy](../modules/oem-bundle-manager.mod/rtd-oem-bundle-manager-legacy)**

`dialog`, `library::apply_rtd_defaults`, `security::ensure_admin`, `software::add_native_package`, `software::display_bundle_install_choices_gtk`, `software::display_bundle_removal_choices_gtk`, `system::log_item`, `system::preserve_graphical_session_environment`, `system::wait_for_internet_availability`, `write_error`, `write_warning`, `yad::display_file`, `yad::display_info`, `zenity::display_file`, `zenity::display_info`

**[modules/oem-system-admin.mod/rtd-7z-all-files-here](../modules/oem-system-admin.mod/rtd-7z-all-files-here)**

`library::apply_rtd_defaults`, `system::log_item`, `tool::compress_all_items_here`, `write_error`

**[modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here](../modules/oem-system-admin.mod/rtd-7z-encrypt-all-files-here)**

`library::apply_rtd_defaults`, `system::log_item`, `tool::compress_all_items_here`, `write_error`

**[modules/oem-system-admin.mod/rtd-7z-encrypt-this](../modules/oem-system-admin.mod/rtd-7z-encrypt-this)**

`dialog`, `library::apply_rtd_defaults`, `system::log_item`, `tool::compress_provided_items`

**[modules/oem-system-admin.mod/rtd-7z-this](../modules/oem-system-admin.mod/rtd-7z-this)**

`dialog`, `library::apply_rtd_defaults`, `system::log_item`, `tool::compress_provided_items`

**[modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem](../modules/oem-system-admin.mod/rtd-add-ubuntu-to-landscape-onprem)**

`dialog`, `dialog::display_result`, `library::apply_rtd_defaults`, `security::ensure_admin`, `software::check_native_package_dependency`, `system::log_item`, `write_error`, `write_information`, `write_status`

**[modules/oem-system-admin.mod/rtd-burniso](../modules/oem-system-admin.mod/rtd-burniso)**

`library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::log_item`, `write_error`, `write_information`

**[modules/oem-system-admin.mod/rtd-clear-zombie](../modules/oem-system-admin.mod/rtd-clear-zombie)**

`dialog::display_result`, `library::apply_rtd_defaults`, `security::ensure_admin`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-clear_iptables](../modules/oem-system-admin.mod/rtd-clear_iptables)**

`library::apply_rtd_defaults`, `security::ensure_admin`, `system::log_item`, `write_error`, `write_information`

**[modules/oem-system-admin.mod/rtd-configure-huion](../modules/oem-system-admin.mod/rtd-configure-huion)**

`library::apply_rtd_defaults`, `security::ensure_admin`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-deb-cleanup](../modules/oem-system-admin.mod/rtd-deb-cleanup)**

`dialog::display_result`, `library::apply_rtd_defaults`, `security::ensure_admin`, `software::check_native_package_dependency`, `system::log_item`, `write_error`

**[modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs](../modules/oem-system-admin.mod/rtd-dropbox-on-ecryptfs)**

`library::apply_rtd_defaults`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-get-Windows-product-key](../modules/oem-system-admin.mod/rtd-get-Windows-product-key)**

`library::apply_rtd_defaults`, `system::get_Windows_Product_Key`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-internet-location](../modules/oem-system-admin.mod/rtd-internet-location)**

`dependency::command_exists`, `dialog`, `dialog::display_result`, `library::apply_rtd_defaults`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-join-avi](../modules/oem-system-admin.mod/rtd-join-avi)**

`library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::log_item`, `write_error`

**[modules/oem-system-admin.mod/rtd-make-bootable-cd](../modules/oem-system-admin.mod/rtd-make-bootable-cd)**

`dialog`, `dialog::prompt_yes_no`, `library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::log_item`, `write_error`

**[modules/oem-system-admin.mod/rtd-make-bootable-usb-drive](../modules/oem-system-admin.mod/rtd-make-bootable-usb-drive)**

`create_physical_media_from_iso`, `library::apply_rtd_defaults`, `system::log_item`, `write_error`

**[modules/oem-system-admin.mod/rtd-make-swap](../modules/oem-system-admin.mod/rtd-make-swap)**

`library::apply_rtd_defaults`, `security::ensure_admin`, `system::create_swapfile`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-malware-scan](../modules/oem-system-admin.mod/rtd-malware-scan)**

`library::apply_rtd_defaults`, `security::scan_for_malware`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-malware-scan-HOME](../modules/oem-system-admin.mod/rtd-malware-scan-HOME)**

`dialog`, `library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::log_item`, `write_error`, `write_information`, `write_warning`

**[modules/oem-system-admin.mod/rtd-mv](../modules/oem-system-admin.mod/rtd-mv)**

`dialog`, `library::apply_rtd_defaults`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-netuse](../modules/oem-system-admin.mod/rtd-netuse)**

`dialog`, `library::apply_rtd_defaults`, `system::log_item`, `write_error`, `write_information`, `write_warning`

**[modules/oem-system-admin.mod/rtd-oem-old-kernel-remover](../modules/oem-system-admin.mod/rtd-oem-old-kernel-remover)**

`library::apply_rtd_defaults`, `system::log_item`, `system::remove_old_kernel`, `write_status`

**[modules/oem-system-admin.mod/rtd-on-notify-wait](../modules/oem-system-admin.mod/rtd-on-notify-wait)**

`library::apply_rtd_defaults`, `system::io_on_notify_wait`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-organize-everything](../modules/oem-system-admin.mod/rtd-organize-everything)**

`dialog`, `dialog::clear_screen`

**[modules/oem-system-admin.mod/rtd-ppa-checker](../modules/oem-system-admin.mod/rtd-ppa-checker)**

`library::apply_rtd_defaults`, `security::ensure_admin`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-restart-sound](../modules/oem-system-admin.mod/rtd-restart-sound)**

`library::apply_rtd_defaults`, `system::log_item`, `system::restart_sound`, `write_error`, `write_warning`

**[modules/oem-system-admin.mod/rtd-ssh-connection-list-local](../modules/oem-system-admin.mod/rtd-ssh-connection-list-local)**

`dialog`, `library::apply_rtd_defaults`, `system::log_item`, `write_information`

**[modules/oem-system-admin.mod/rtd-unrar-all](../modules/oem-system-admin.mod/rtd-unrar-all)**

`library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::log_item`

**[modules/oem-system-admin.mod/rtd-xterm-sysconsole](../modules/oem-system-admin.mod/rtd-xterm-sysconsole)**

`library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::log_item`

**[modules/oem-system-update.mod/rtd-self-update](../modules/oem-system-update.mod/rtd-self-update)**

`dialog`, `library::apply_rtd_defaults`, `oem::register_all_tools`, `oem::rtd_tools_make_launchers`, `security::ensure_admin`, `software::check_native_package_dependency`, `system::log_item`, `write_error`, `write_information`, `write_warning`

**[modules/oem-system-update.mod/rtd-update-system](../modules/oem-system-update.mod/rtd-update-system)**

`dialog`, `library::apply_rtd_defaults`, `pause::for_input`, `security::ensure_admin`, `software::ensure_flatpak_package_managment`, `software::ensure_snap_package_managment`, `software::flatpak_list_eol_apps`, `software::from_flathub.org`, `software::show_updates_installed_today`, `software::update_all_ui`, `software::update_system_txt`, `system::distribution_type`, `system::log_item`, `write_error`, `write_information`, `write_status`, `write_warning`

**[modules/oem-ventoy.mod/rtd-ventoy-usb](../modules/oem-ventoy.mod/rtd-ventoy-usb)**

`dependency::desktop`, `dialog`, `library::apply_rtd_defaults`, `oem::ventoy::select_usb_device`, `oem::ventoy::setup_usb`, `software::check_native_package_dependency`, `system::determine_logfile`, `system::distribution_type`, `system::log_item`, `write_error`, `write_information`, `write_status`, `write_warning`

**[modules/rtd-ai-chat.mod/rtd-ai-chat](../modules/rtd-ai-chat.mod/rtd-ai-chat)**

`library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::log_item`

**[modules/rtd-oem-tweaks.mod/rtd-oem-tweaks](../modules/rtd-oem-tweaks.mod/rtd-oem-tweaks)**

`dependency::current_desktop`, `dependency::desktop`, `dependency::os_linux`, `gnome::_apply_gtk4_theme`, `gnome::_apply_terminal_preferences`, `gnome::_reload_shell_theme`, `gnome::_reset_ui_theme_settings`, `gnome::configure_dash_to_dock`, `gnome::configure_dash_to_panel`, `gnome::ensure_window_buttons_visible`, `gnome::organize_overlay_menu`, `gnome::set_basic_extensions_enabled`, `gnome::set_startup_sound`, `gnome::set_tilix_ui_tweaks_for_user`, `library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::distribution_type`, `system::log_item`, `write_error`, `write_warning`

**[modules/rtd-vpn-router.mod/rtd-start-vpn-router](../modules/rtd-vpn-router.mod/rtd-start-vpn-router)**

`dialog`, `library::apply_rtd_defaults`, `software::check_native_package_dependency`, `software::vendor_download_and_install`, `system::log_item`

**[modules/setup-whonix.mod/rtd-setup-whonix.sh](../modules/setup-whonix.mod/rtd-setup-whonix.sh)**

`library::apply_rtd_defaults`, `security::ensure_admin`, `software::check_native_package_dependency`, `system::log_item`, `whonix::define_vms`, `whonix::discover_bundle`, `whonix::download_bundle`, `whonix::ensure_networks_defined`, `whonix::ensure_networks_running`, `whonix::extract_archive`, `whonix::maybe_skip_install`, `whonix::prepare_workdir`, `whonix::stage_images`, `write_error`, `write_status`, `write_warning`

**[modules/simple-support-tool.mod/rtd-simple-support-tool](../modules/simple-support-tool.mod/rtd-simple-support-tool)**

`InstallSoftwareFromRepo`, `dialog`, `dialog::build_backtitle`, `dialog::display_error`, `dialog::display_result`, `library::apply_rtd_defaults`, `network::whats_my_ipinfo`, `oem::distro_release_upgrade`, `oem::task::auto_install_iso_debian`, `oem::task::auto_install_iso_ubuntu`, `oem::task::auto_install_iso_windows`, `oem::task::auto_install_iso_zorin`, `pause::for_input`, `security::change_disk_pass`, `security::check_if_password_pOwned`, `security::ensure_admin`, `software::check_native_package_dependency`, `software::rtd_ppa_checker`, `software::update_all_ui`, `software::update_system`, `system::check_file_limits`, `system::generate_report_disk_space_used_by_directory`, `system::get_Windows_Product_Key`, `system::log_item`, `write_warning`

**[modules/system-hardware-information.mod/rtd-system-hardware-information](../modules/system-hardware-information.mod/rtd-system-hardware-information)**

`library::apply_rtd_defaults`, `software::check_native_package_dependency`, `system::log_item`, `write_error`

**[modules/system-user-backup.mod/rtd-oem-backup-linux-config](../modules/system-user-backup.mod/rtd-oem-backup-linux-config)**

`dependency::command_exists`, `software::check_native_package_dependency`, `system::distribution_type`, `system::log_item`, `write_error`, `write_information`, `write_status`, `write_warning`

**[modules/theme-manager/rtd-theme-manager](../modules/theme-manager/rtd-theme-manager)**

`dependency::desktop`, `dialog`, `gnome::set_ui_corporate_crisp_tweaks_for_user`, `gnome::set_ui_mac_tweaks_for_user`, `gnome::set_ui_moca_tweaks_for_user`, `gnome::set_ui_win10_tweaks_for_user`, `security::ensure_admin`, `software::check_native_package_dependency`, `system::distribution_type`

**[modules/vm-tool.mod/rtd-vm-tool](../modules/vm-tool.mod/rtd-vm-tool)**

`dependency::command_exists`, `dialog`, `dialog::build_backtitle`, `kvm::cicd::configure_vm_with_ansible_pull`, `kvm::cleanup_unused_qcow_images`, `kvm::cleanup_virtual_floppy_images`, `kvm::clone_server_template_vm`, `kvm::clone_vdi_template_vm`, `kvm::get_vm_config_preferences`, `kvm::get_vm_size_preferences`, `kvm::make_vm_now_from_debian_org`, `kvm::make_vm_now_from_fedora_org`, `kvm::make_vm_now_from_kali_org`, `kvm::make_vm_now_from_microsoft`, `kvm::make_vm_now_from_opensuse_org`, `kvm::make_vm_now_from_redhat_com`, `kvm::make_vm_now_from_ubuntu_com`, `kvm::make_vm_now_from_zorin`, `kvm::wait_for_domain_start`, `library::apply_rtd_defaults`, `rtd_ui::checklist`, `rtd_ui::input`, `rtd_ui::menu`, `rtd_ui::message`, `rtd_ui::text_file`, `rtd_ui::yes_no`, `security::ensure_admin`, `software::check_native_package_dependency`, `system::cleanup_and_finish`, `system::log_item`, `system::update_config`, `write_error`, `write_information`, `write_status`, `write_warning`

**[modules/vm-tool.mod/rtd-vm-tool-gtk](../modules/vm-tool.mod/rtd-vm-tool-gtk)**

`dialog`, `kvm::clone_server_template_vm`, `kvm::clone_template_vm::_display_template_label`, `kvm::clone_vdi_template_vm`, `kvm::wait_for_domain_start`, `security::ensure_admin`, `write_warning`

**[rtd-me.sh.cmd](../rtd-me.sh.cmd)**

`oem::register_all_tools`

## Functions without a traced entrypoint path

These 74 functions include indirect members of unreferenced groups; consult the retirement table before considering removal.

- `add_gnome3_favorite_app` — library line 15504; no other library referrer.
- `desktop::apply_user_tweaks` — library line 3557; no other library referrer.
- `desktop::enable_firefox_pip_global` — library line 14597; no other library referrer.
- `dialog::check_menu_availability` — library line 805; referenced by `display_gui`.
- `dialog::copy_file_progress` — library line 1369; no other library referrer.
- `dialog::display_cmd_output` — library line 1341; no other library referrer.
- `disk::reencrypt_device` — library line 19316; no other library referrer.
- `display_gui` — library line 781; no other library referrer.
- `display_software_installation_choices_gtk` — library line 23726; no other library referrer.
- `github::clone_repo_user` — library line 12684; no other library referrer.
- `github::list_all_user_repositories` — library line 12708; no other library referrer.
- `gnome::set_better_font_smoothing_for_user` — library line 13810; no other library referrer.
- `gnome::set_power_configuraton_for_user` — library line 13780; no other library referrer.
- `kde::_default_desktop_theme` — library line 15647; no other library referrer.
- `kde::_desktop_theme_exists` — library line 15633; referenced by `kde::_default_desktop_theme`.
- `kde::_list_desktop_themes` — library line 15617; referenced by `kde::_desktop_theme_exists`, `kde::_default_desktop_theme`.
- `kde::apply_window_rules` — library line 16036; referenced by `desktop::apply_user_tweaks`.
- `kde::set_color_scheme` — library line 15797; referenced by `desktop::apply_user_tweaks`.
- `kde::set_cursor_theme` — library line 15896; no other library referrer.
- `kde::set_layout_panel` — library line 15952; no other library referrer.
- `kde::set_startup_apps` — library line 16102; no other library referrer.
- `kde::tune_fonts_antialias` — library line 15998; referenced by `desktop::apply_user_tweaks`.
- `kvm::backup_all_running_vm` — library line 31031; no other library referrer.
- `kvm::mount_local_folder_to_guest` — library line 28733; no other library referrer.
- `mint::get_mint_lmde_iso` — library line 28264; no other library referrer.
- `network::check_inet_access` — library line 2698; no other library referrer.
- `network::rsync_download` — library line 3062; no other library referrer.
- `network::rsync_upload` — library line 2938; no other library referrer.
- `network::whats_my_external_ip` — library line 2872; no other library referrer.
- `oem::task::iso::extract_efi_boot_image` — library line 6966; no other library referrer.
- `oem::task::iso::resolve_opensuse_iso` — library line 24722; referenced by `opensuse::download_iso`.
- `oem::task::iso::verify_opensuse_iso` — library line 24916; referenced by `opensuse::download_iso`.
- `oem::ventoy::create_ext4_data_partition` — library line 17142; no other library referrer.
- `opensuse::download_iso` — library line 24995; no other library referrer.
- `pause::a_given_time` — library line 36082; no other library referrer.
- `rtd_oem_turn_on_gui_network_management` — library line 15118; no other library referrer.
- `rtd_oem_ubuntu_auto_install_iso_builder` — library line 17885; no other library referrer.
- `security::encrypt_disk_with_luks` — library line 19187; no other library referrer.
- `software::add_software_task` — library line 22103; referenced by `display_software_installation_choices_gtk`.
- `software::ensure_gnome_software_store_available` — library line 20755; no other library referrer.
- `software::native_management_availability_check` — library line 22641; no other library referrer.
- `software::package_kit::add_package` — library line 20607; no other library referrer.
- `software::package_kit::remove_package` — library line 20664; no other library referrer.
- `ssh::ensure_key_installed_on_remote` — library line 19102; referenced by `network::rsync_upload`.
- `ssh::ensure_user_ssh_key` — library line 19036; referenced by `ssh::ensure_key_installed_on_remote`.
- `system::_disable_service` — library line 15210; referenced by `system::_turn_on_gui_network_management`.
- `system::_enable_service` — library line 15139; referenced by `system::_turn_on_gui_network_management`.
- `system::_turn_on_gui_network_management` — library line 15390; referenced by `rtd_oem_turn_on_gui_network_management`.
- `system::create_iso_image_debian` — library line 8325; no other library referrer.
- `system::create_physical_media_from_ubuntu_iso` — library line 18003; no other library referrer.
- `system::display_spinner` — library line 10561; no other library referrer.
- `system::download_and_manipulate_iso_debian` — library line 8320; no other library referrer.
- `system::find_download_ubuntu_iso` — library line 17956; no other library referrer.
- `system::find_vm_bridge_gemini` — library line 10009; no other library referrer.
- `system::keyboard_set_layout` — library line 9509; no other library referrer.
- `system::make_system_recovery_partition` — library line 11447; no other library referrer.
- `system::oem_autounlock_disk` — library line 10340; no other library referrer.
- `system::optimize_harddrive` — library line 12525; referenced by `system::optimize_startup`.
- `system::optimize_startup` — library line 12606; no other library referrer.
- `system::process_vm_opt_args` — library line 17890; no other library referrer.
- `system::rtd_oem_find_live_release` — library line 12373; no other library referrer.
- `template::Agama_json` — library line 34561; no other library referrer.
- `template::minecraft_server_launcher` — library line 35315; no other library referrer.
- `template::preseed_cfg::expert_recipe` — library line 33026; no other library referrer.
- `term::err_no_menu_system_found` — library line 2617; referenced by `dialog::check_menu_availability`.
- `tool::recompress_all_items_in_folder` — library line 18672; no other library referrer.
- `tool::recompress_provided_items` — library line 18751; no other library referrer.
- `tool::test_iso_boot_media` — library line 18858; referenced by `system::create_iso_image_debian`.
- `ubuntu::get_latest_release_version` — library line 25413; no other library referrer.
- `util::validate_heredoc_tabs_only` — library line 10770; no other library referrer.
- `yad::display_cmd_output` — library line 1829; no other library referrer.
- `yad::display_progressbar_pulsating` — library line 1881; no other library referrer.
- `yad::display_url` — library line 2029; no other library referrer.
- `zenity::display_url` — library line 1992; no other library referrer.
