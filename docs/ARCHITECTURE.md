# RTD Setup architecture

[Start here](../README.md) · [Installation options](GETTING_STARTED.md) · [Core architecture](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/ARCHITECTURE.md)

Setup answers two questions: **which components does this machine need**, and **how can the new installation replace the old one safely?** Tools-only installs leave appearance alone. Explicit guest handoffs use Core’s Base CLI recipe, Desktop’s wallpaper pair and the installed Setup’s first-login actions. Workstation sends the requested account and session options and checks the guest receipt. Setup loads Core’s Bash library to prepare the account, register the login action and verify the active local seat. This does not require the Workstation application inside the guest. The same [installer](../rtd-me.sh.cmd) handles a checkout, streamed input and a self-update.

Setup owns its [window icon](../docs/images/rtd-setup.svg). Downloaded launches use the same checksum-verified artwork as a checkout. Application icons come from their respective modules, not the installer or a system icon pack. [RTD icon guide](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/ICON_DESIGN.md)

## 1. From selection to installation

After selection and authorization, Setup takes a nonblocking lock on the target’s `var/lib/rtd/setup.lock` before component downloads. It also checks for a deployment already in progress from an older installer. A competing run exits 75 without touching the active transaction. Previews never take the lock. Core separately holds `deploy.lock` around publication, recovery and direct registration. Both locks are released by closing the descriptors, not by deleting files.

```mermaid
flowchart TD
    Start["Installer or rtd-self-update"] --> Input{"How is the choice made?"}
    Input -->|Interactive| Picker["GTK, terminal or Zenity picker"]
    Input -->|Automatic| Saved["Saved selection or desktop detection"]
    Input -->|Explicit| Flags["Profile or component list"]
    Picker --> Plan["Resolve selection and dependencies"]
    Saved --> Plan
    Flags --> Plan
    Plan -->|Plan only| Preview["Report selection and stop"]
    Plan -->|Install| Admin["Administrator worker"]
    Admin --> Tools["Fetch selected main branches into staging"]
    Tools --> Core["Core: read selected component plans"]
    Core --> Desktop["Desktop: declarative layout and commands"]
    Core --> Themes["Themes: shared asset installer"]
    Core --> Templates["Templates: tracked documents only"]
    Core -->|Core only| Publish["Core: activate, register and verify"]
    Desktop --> Publish
    Themes --> Publish
    Templates --> Publish
    Tools -->|Workstation selected| VM["Workstation runs its own installer"]
    Publish --> Handoff{"Guest handoff?"}
    Handoff -->|Tools only| Done["Ready for use"]
    Handoff -->|Workstation| Login["Complete guest account and optional one-time login"]
    Handoff -->|OEM or template| Guest["Configure first login or template finalization"]
```

- **Try it first:** run `bash rtd-me.sh.cmd --plan`. A plan does not fetch components or change the machine. The desktop interface passes choices to the worker, not arbitrary terminal commands.
- **Core** provides the shared commands. **Desktop Admin** and **Theme Studio** each need Core but not one another. A fresh desktop or VDI profile normally includes all three. Headless selects Core alone.
- **Document Templates** adds a data-only checkout to either profile. Core publishes tracked files from `Templates/` under `/opt/rtd/templates` and registers a per-user XDG login action. Setup calls that same action as the original user after a live tools-only installation, including over SSH. Neither an isolated build nor a privileged worker edits a user's home. See [Document Templates](GETTING_STARTED.md#document-templates).
- **OEM usability tweaks** is a saved Desktop feature, not a Git source. Core verifies GMenu on live GNOME desktops, provisions the dock when requested and journals the XDG login entry. Setup and the login entry call the same per-account action. Redirected roots never touch host settings. Neither this feature nor automatic OEM setup selects a terminal style.
- **Workstation** is optional and independent. If selected alongside Core, it installs after Core verifies. A Workstation failure does not roll back an already verified Core installation.
- **Updates** follow the selected projects' current branches. Setup checks the Git objects, branch and checkout. Recorded revisions identify installed content; they are not pins. Workstation supports its existing default branch. The repositories are trusted software sources, not a sandbox.

## 2. What happens during an update?

```mermaid
sequenceDiagram
    participant UI as User or automation
    participant S as Setup
    participant C as Core installer
    participant T as Selected component
    participant Disk as Local filesystem
    UI->>S: Select components or keep saved selection
    S->>Disk: Read saved profile and components
    S->>S: Check prerequisites and fetch selected sources
    S->>C: Pass staged trees, selection and profile
    loop Each selected add-on
        C->>T: Read install.json from the verified checkout
        opt Component has a staging installer
            T->>T: Resolve live prerequisites and prepare assets privately
        end
        T-->>C: Layout, required commands and registrations
    end
    C->>Disk: Check receipt, local edits and registration conflicts
    C->>Disk: Prepare candidate and recovery journal
    alt Activation succeeds
        C->>Disk: Publish tree and verify all public entries
        C->>Disk: Retain the previous tree and journal
        C-->>S: Registration complete
        S->>Disk: Verify receipt and selection, then perform requested handoff
        opt Local desktop or VDI session
            S->>UI: Ask the Core library to refresh launchers as the signed-in user
        end
        S-->>UI: Report completion
    else Activation fails
        C->>Disk: Restore prior tree and registered entries
        C-->>UI: Report the failed operation
    end
```

| What to inspect | Meaning |
|---|---|
| `/opt/rtd/.rtd-components` | Saved Core, Desktop, Themes, Templates and optional tweaks selection. Changing it can remove previously selected components. |
| `/opt/rtd/.rtd-profile` | Headless, desktop or VDI behavior. |
| `/opt/rtd/.rtd-install.json` | Component revisions, file and asset hashes, and the saved registration plan. Back up intentional changes before repair. |
| `/opt/.rtd-pending` | Activation journal used for recovery. Do not remove it manually. |
| `/opt/.rtd-previous` | The previous tree and registration state. Use `--rollback`, not a manual directory swap. |
| `/var/lib/rtd/components-ready` | Completion marker for the guest workflow. It does not certify that a user finished desktop configuration. |

Rollback restores managed files and registrations. It does **not** uninstall operating-system packages, undo system extension provisioning, change accounts or undo application choices. A redirected `--root` build writes its target tree and registrations only; it does not provision the host's packages, extensions or first login.

[Desktop refresh](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/DEPLOYMENT.md#refreshing-live-launchers) happens after successful publication. Setup uses the resulting profile even after rollback. It skips SSH, test roots, guest handoffs and sessions without a graphical user. A desktop that defers the refresh does not invalidate the installation.

## 3. Theme Studio: installation versus activation

```mermaid
flowchart TD
    Managed["Setup: verified checkout"] --> Input["Themes installer"]
    Standalone["Standalone: verified checkout"] --> Input
    Input -->|Live| Tools["Check GTK, compilers and font tools"]
    Input -->|Redirected root| Register
    Tools --> Shell{"GNOME Shell installed?"}
    Shell -->|Yes| Check["Check UUID, Shell version and settings schema"]
    Check -->|Missing| Native["Try a distribution package"]
    Native -->|Still missing| Website["Stage a matching GNOME Extensions release"]
    Website --> Verify["Check archive, compile schemas, verify settings"]
    Check -->|Already compatible| Register["Verify and extract icon packs; render launcher and backgrounds"]
    Native -->|Verified| Register
    Verify -->|Verified| Register
    Verify -->|Unavailable| Retry["Report deferred extension; Studio retries on Apply"]
    Retry --> Register
    Shell -->|No| Register
    Register -->|Managed| Core["Core journal and activation"]
    Register -->|Standalone| Local["Themes receipt and activation"]
    Core --> Login["User session: choose a look in Studio"]
    Local --> Login
    Login --> Apply["Enable only the needed layout and apply user settings"]
```

Both modes put Studio in `/opt/rtd/themes/modules/Theme-Studio/` and generated icons, sounds and their receipt in `/opt/rtd/themes/assets/`. The command and desktop launcher point to the same module. Setup manages updates and rollback when Themes is part of an RTD installation.

Setup never maintains a second list of application packages or calls the standalone bootstrap. Core uses the [component contract](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/DEPLOYMENT.md#component-installation-interface); the [Themes installer](https://github.com/vonschutter/RTD-Themes/blob/main/modules/installer/install.py) owns the same preparation for both modes. The [shared provisioner](https://github.com/vonschutter/RTD-Themes/blob/main/modules/Theme-Studio/install_support.py) prepares Pillow, User Themes, Dash to Panel, Dash to Dock and Apps Menu. A missing compatible online release does not strand a VM installer. The desktop can retry the missing extension when you choose a look. A missing required build tool is reported before Core replaces its tree. Packages and extensions are system prerequisites, not part of the selected appearance.

For Themes, Setup requests the installer and descriptor first. If incremental checkout is declared, the component indexes matching local files in disposable Git storage before requesting missing objects. Older local mirrors retain their sparse checkout path. The current [renderer](https://github.com/vonschutter/RTD-Themes/blob/main/modules/Theme-Studio/wallpaper_render.py) fits offline originals to the selected display.

The [wallpaper catalog](https://github.com/vonschutter/RTD-Themes/blob/main/modules/Theme-Studio/wallpaper_catalog.py) describes the installed files to GNOME. Core registers the catalog, backgrounds link, Plasma links and generated icon themes with the same journal as its shortcuts. For the visual checks, see [Verify Theme Studio](GETTING_STARTED.md#verify-theme-studio-after-installation).
