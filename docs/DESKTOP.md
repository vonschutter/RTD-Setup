# Set up software and the desktop

[Task guide](USE_CASES.md) · [Maintenance](MAINTENANCE.md) · [Troubleshooting](TROUBLESHOOTING.md)

## Configure a fresh Linux workstation

**Goal:** Install one useful group of applications, verify it, and keep track of what changed. A bundle is a recipe, not an isolated container. It may add repositories, install multiple packages or alter configuration.

1. Sign in to the desktop you intend to configure. Make a [backup](BACKUP_AND_MEDIA.md) if this is an existing installation. Run `rtd-oem-bundle-manager`. The bootstrap may already have opened it; do not start a second copy.
2. Read the counts on the main screen. Choose **Installed Bundles** to see what the manager recognizes before adding anything.

![Bundle Manager home with installation, removal and installed-bundle choices](../modules/oem-bundle-manager.mod/image/README/main.png)

3. Choose **Install Bundles**. Focus the list and type to search. Read the description, category and status; tick one relevant entry, such as a browser or office bundle available on your distribution. Merely highlighting a row may not check it.
4. Confirm the selection, review the summary and authorize the requested system changes. Keep the terminal and progress window open while packages download. Read the install summary for failures rather than relying on a progress percentage.

![Install Bundles checklist with a selected recipe and description](../modules/oem-bundle-manager.mod/image/README/install.png)

5. Reopen **Installed Bundles**. Start the installed application from the desktop as your normal user. If it is missing, check the operation result and package source. Resolve repository or authorization errors before retrying only the failed bundle.

### Remove an unwanted bundle

1. Check for shared packages and save any application data. Select **Remove Bundles**. Review the listed installed entries.
2. Check only the intended recipe. The removal path runs the recipe with its remove action. Read proposed package removals; cancel if they affect needed software.
3. Confirm, wait for the result, then check **Installed Bundles** and start a related application you need to keep. Removing a recipe does not promise to undo every setting or delete user data.

![Reviewing installed bundles for removal](../modules/oem-bundle-manager.mod/image/README/remove.png)

For one package rather than a role, see [individual package administration](MAINTENANCE.md#find-or-remove-a-package).

## Change and save GNOME tweaks

Run these commands **as the logged-in GNOME user**, not with sudo. For KDE, use Plasma's settings instead. Do not apply a GNOME tweak profile to another desktop.

1. Run `rtd-oem-tweaks --status` and note the current state of the setting you want to change. Launch `rtd-oem-tweaks`. The alternative checklist is `rtd-oem-tweaks --zenity`.
2. Open **Profiles → Save Enabled as Profile** and name the current set, for example `before-lab`. A profile records enabled tweak IDs; it is not a full desktop backup.
3. Pick one category, change a visible setting such as battery percentage or clock details, and choose **Apply Changes**. Use **Refresh Status** and check the actual desktop. Some settings require signing out and in.
4. Save the new set with a different name. To reuse it, inspect the text file in `~/.config/rtd/oem-tweak-profiles/`, copy the desired profile to the same location on the other account, then **Load Profile** and review before **Apply Profile**.
5. To revert, load and apply the earlier set. Applying a profile matches toggles to the saved set, including settings that should be off. Check the results rather than assuming it only enables new options.

![OEM Tweaks showing categories, individual controls and Apply Changes](../modules/rtd-oem-tweaks.mod/Media_files/Screenshot.png)

## Try a look and revert it

**Choose a tool:** `rtd-theme-manager` applies installed themes and desktop profiles. `rtd-desktop-look-switcher` is a compatibility entry point. `rtd-theme-studio` can also install theme families, mix components, save looks and recover changes.

1. Start `rtd-theme-studio` in your GNOME session or run `rtd-theme-studio --terminal`. Review dependency prompts. Do not run the whole program as root.
2. Before experimenting, save a named look with `rtd-theme-studio save-look before-lab` or the saved-look controls. Record the current wallpaper and whether you use a GTK 4 override.
3. Browse **Looks** and choose one preview. Review the missing families and downloads before applying. A preview is an illustration, not a live capture of your desktop.

![Theme Studio gallery, with component and recovery tabs](../modules/Theme-Studio/Media_files/preview.png)

4. Use **Customize** to change one component at a time. Try icons without changing the Shell or GTK 4 CSS first. Reopen an application to inspect it. Sandboxed applications may keep their own styles.
5. Use **Library & Recovery** or `rtd-theme-studio undo` to reverse the last appearance change. Reapply the saved combination with `rtd-theme-studio apply-look before-lab`. If an operation was interrupted, use `rtd-theme-studio recover` before applying another look.
6. A rollback does not uninstall downloaded themes. Use `rtd-theme-studio list installed`, switch away from the family, then remove only an inactive managed family. A distribution reset is not the same as restoring your own preferences.

![Theme Manager showing profiles and an appearance preview](../modules/theme-manager/Media_files/main-window.png)

### Install a GNOME Shell extension

1. Check your Shell version with `gnome-shell --version`. Run `rtd-gnome-shell-extension-installer --search` with a search term. Review the publisher, requested functionality and compatible Shell version.
2. Choose a matching result. If you only want the files, review `--no-install` in the [extension guide](../modules/gnome-shell-extension-installer.mod/README.md). Do not skip prompts on the first attempt.
3. After installation, sign out and back in if required. Inspect `gnome-extensions list` and the Extensions application. Enable one extension at a time. If the panel misbehaves, disable that extension before changing unrelated settings.

[Theme Studio reference](../modules/Theme-Studio/README.md) · [GNOME tweaks reference](../modules/rtd-oem-tweaks.mod/README.md) · [Back to tasks](USE_CASES.md)
