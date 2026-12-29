# RTD Setup architecture

[Start here](../README.md) · [Installation options](GETTING_STARTED.md) · [Core architecture](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/ARCHITECTURE.md)

Setup answers two questions: **which components does this machine need**, and **how can the new installation replace the old one safely?** It does not choose the user's desktop appearance. The same [installer](../rtd-me.sh.cmd) handles a checkout, streamed input and a self-update.

## 1. From selection to installation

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
    Tools --> Core["Core installer: compose, register and verify"]
    Tools -->|Workstation selected| VM["Workstation runs its own installer"]
    Core --> Handoff{"Guest handoff?"}
    Handoff -->|Tools only| Done["Ready for use"]
    Handoff -->|OEM or template| Guest["Configure first login or template finalization"]
```

- **Try it first:** run `bash rtd-me.sh.cmd --plan`. A plan does not fetch components or change the machine. The desktop interface passes choices to the worker, not arbitrary terminal commands.
- **Core** provides the shared commands. **Desktop Admin** and **Theme Studio** each need Core but not one another. A fresh desktop or VDI profile normally includes all three. Headless selects Core alone.
- **Workstation** is optional and independent. If selected alongside Core, it installs after Core verifies. A Workstation failure does not roll back an already verified Core installation.
- **Updates** follow the selected projects' current branches. Setup checks the Git objects, branch and checkout. Recorded revisions identify installed content; they are not pins. Workstation supports its existing default branch. The repositories are trusted software sources, not a sandbox.

## 2. What happens during an update?

```mermaid
sequenceDiagram
    participant UI as User or automation
    participant S as Setup
    participant C as Core installer
    participant Disk as Local filesystem
    UI->>S: Select components or keep saved selection
    S->>Disk: Read saved profile and components
    S->>S: Check prerequisites and fetch selected sources
    opt Theme Studio selected on a live system
        S->>S: Prepare tools and compatible Shell extensions
    end
    S->>C: Pass staged trees and selected profile
    C->>Disk: Check receipt, local edits and registration conflicts
    C->>Disk: Prepare candidate and recovery journal
    alt Activation succeeds
        C->>Disk: Publish tree, commands, menus and wallpaper catalog
        C->>Disk: Retain the previous tree and journal
        C-->>S: Registration complete
        S->>Disk: Verify selected tools, then perform requested handoff
        S-->>UI: Report completion
    else Activation fails
        C->>Disk: Restore prior tree and registered entries
        C-->>UI: Report the failed operation
    end
```

| What to inspect | Meaning |
|---|---|
| `/opt/rtd/.rtd-components` | Saved Core, Desktop and Themes selection. Changing it can remove previously selected components. |
| `/opt/rtd/.rtd-profile` | Headless, desktop or VDI behavior. |
| `/opt/rtd/.rtd-install.json` | Component revisions, file hashes and registered paths. Back up intentional changes before repair. |
| `/opt/.rtd-pending` | Activation journal used for recovery. Do not remove it manually. |
| `/opt/.rtd-previous` | The previous tree and registration state. Use `--rollback`, not a manual directory swap. |
| `/var/lib/rtd/components-ready` | Completion marker for the guest workflow. It does not certify that a user finished desktop configuration. |

Rollback restores managed files and registrations. It does **not** uninstall operating-system packages, undo system extension provisioning, change accounts or undo application choices. A redirected `--root` build writes its target tree and registrations only; it does not provision the host's packages, extensions or first login.

## 3. Theme Studio: installation versus activation

```mermaid
flowchart TD
    Input["Themes checkout"] --> Tools["Check GTK, archive readers, compilers and font tools"]
    Tools --> Shell{"GNOME Shell installed?"}
    Shell -->|Yes| Check["Check UUID, Shell version and settings schema"]
    Check -->|Missing| Native["Try a distribution package"]
    Native -->|Still missing| Website["Stage a matching GNOME Extensions release"]
    Website --> Verify["Check archive, compile schemas, verify settings"]
    Check -->|Already compatible| Register["Register launcher and bundled backgrounds"]
    Native -->|Verified| Register
    Verify -->|Verified| Register
    Verify -->|Unavailable| Retry["Report deferred extension; Studio retries on Apply"]
    Retry --> Register
    Shell -->|No| Register
    Register --> Login["User session: choose a look in Studio"]
    Login --> Apply["Enable only the needed layout and apply user settings"]
```

The [shared provisioner](https://github.com/vonschutter/RTD-Themes/blob/main/modules/Theme-Studio/install_support.py) prepares User Themes, Dash to Panel and Dash to Dock. A missing compatible online release does not strand a VM installer. The desktop can retry the missing extension when you choose a look. A missing required build tool is reported before Core replaces its tree. Packages and extensions are system prerequisites, not part of the selected appearance.

The [wallpaper renderer](https://github.com/vonschutter/RTD-Themes/blob/main/modules/Theme-Studio/wallpaper_catalog.py) describes the installed files to GNOME. Core registers the catalog and the shared backgrounds link with the same journal as its shortcuts. For the visual checks, see [Verify Theme Studio](GETTING_STARTED.md#verify-theme-studio-after-installation).
