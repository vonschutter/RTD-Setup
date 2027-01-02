#!/usr/bin/env bash
#				-	RTD System Management Bootstrap Script      -
#
#::::::::::::::::::::::::::::::::::::::::::::: HEADER DO NOT REMOVE :::::::::::::::::::::::::::::::::::::::::::::::::::::
:<<"::CMDLITERAL"
cls
@ECHO OFF
GOTO :CMDSCRIPT
::CMDLITERAL
#::::::::::::::::::::::::::::::::::::::::::::: HEADER DO NOT REMOVE :::::::::::::::::::::::::::::::::::::::::::::::::::::
#::
#:: 						RTD Setup // Linux and Windows
#::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:: Author(s):	SLS, KLS, NB.  Buffalo Center, IA & Avarua, Cook Islands
#:: Version:      2.08
#:: Purpose:      Select and fetch RTD components; coordinate installation and recovery.
#:: Value:        One workflow for the desktop, unattended guests and updates.
#::               Live desktop installs refresh launchers as the invoking user.
#::               Retry public Git downloads without credentials, never installation steps.
#::               Let Themes reuse installed blobs before fetching changes; support older variants.
#::               A competing install on the same target exits 75 before component downloads.
#::               The target guard uses flock or Python 3; --plan never takes a lock.
#:: Usage:        Start as the user; review --plan before privileged changes.
#:: Examples:     bash rtd-me.sh.cmd --components core,themes --plan
#::               bash rtd-me.sh.cmd --auto --oem-tweaks  (opt in to GNOME preferences)
#::               bash rtd-me.sh.cmd --auto --templates  (also link the shared templates)
#::               bash rtd-me.sh.cmd --auto --components core --profile headless --handoff oem
#::               bash /opt/rtd/rtd-me.sh.cmd --login-user  (repair own X11 startup)
#::               --handoff workstation prepares a guest without factory account changes.
#::               First login runs desktop preferences as the user, software as root.
#::               --guest-user alice --guest-group sudo --first-login ubuntu-gnome
#::               uses the installed account. Only --create-user creates a missing
#::               account (locked password); never pass credentials in guest options.
#::               --handoff template --guest-user builder prepares a fresh image
#::               for a new owner. Never request it on an existing workstation.
#::               Windows guest: rtd-me.sh.cmd --auto (elevated Windows PowerShell,
#::               Minimal preset and standard apps; Workstation owns drivers and sealing).
#:: Dependencies: Bash and a native package manager. Setup installs missing Git,
#::               curl and Python 3 before fetching the selected components.
# Check the source at top level: inside a function Bash can report "bash"
# for stdin. The GUI, privilege handoff and installed copy need a real file.
if [[ $OSTYPE == linux* && ! -f ${BASH_SOURCE[0]:-} ]]; then
        (
                set -e
                dir=$(mktemp -d "${TMPDIR:-/tmp}/rtd-launch.XXXXXXXX")
                installer=$dir/rtd-me.sh.cmd
                trap 'rm -f -- "$installer"; rmdir -- "$dir"' EXIT
                
                if [[ -z ${BASH_SOURCE[0]:-} && -n ${BASH_EXECUTION_STRING:-} ]]; then
                        # bash -c "$(…)" already holds the whole download. Never relaunch
                        # an enclosing shell command (for example an eval wrapper) as root.
                        if [[ $BASH_EXECUTION_STRING != '#!/usr/bin/env bash'$'\n'* ]]; then
                                echo 'Save the installer and run: bash ./rtd-me.sh.cmd' >&2
                                exit 2
                        fi
                        printf '%s\n' "${BASH_EXECUTION_STRING%$'\n'}" > "$installer"
                elif [[ -p ${BASH_SOURCE[0]:-} || ( -z ${BASH_SOURCE[0]:-} && ! -t 0 ) ]]; then
                        # For pipes, restore the Bash/CMD header, then copy everything
                        # following this block, including the Windows worker, before acting.
                        printf '%s\n' '#!/usr/bin/env bash' ':<<"::CMDLITERAL"' cls '@ECHO OFF' \
                                'GOTO :CMDSCRIPT' '::CMDLITERAL' > "$installer"
                        if [[ -n ${BASH_SOURCE[0]:-} && ${BASH_SOURCE[0]} != /dev/stdin ]]; then
                                cat < "${BASH_SOURCE[0]}" >> "$installer"
                        else
                                cat >> "$installer"
                                # The pipe carried code, not answers to the terminal picker.
                                if { : </dev/tty; } 2>/dev/null; then exec </dev/tty; fi
                        fi
                else
                        echo 'Cannot read the installer source. Save it and run: bash ./rtd-me.sh.cmd' >&2
                        exit 2
                fi
                
                if [[ $(tail -n 1 "$installer") != RTD_BATCH_SECTION ]] || ! bash -n "$installer"; then
                        echo 'Incomplete RTD Setup download. Download rtd-me.sh.cmd again and retry.' >&2
                        exit 1
                fi
                
                bash "$installer" "$@"
        )
        exit $?
fi

if [[ $OSTYPE == linux* ]] && (return 0 2>/dev/null); then
        # Sourcing a saved installer should not change or exit the caller's shell.
        bash -- "${BASH_SOURCE[0]}" "$@"
        return $?
fi

# Keep core_rev= for existing self-updaters that check this marker before launching Setup.
# All components follow main. The install receipt records the commits actually installed.
# Linux: Bash 4.4+. Keep the Darwin bootstrap compatible with Bash 3.
core_rev=main
desktop_rev=main
themes_rev=main
# The upstream project spells its name "Tempate".
templates_repo=RTD-Tempate-Repository
owner=${_GIT_PROFILE:-vonschutter}

usage() {
        # Print the supported options and invocation syntax.
        cat <<'HELP'
Usage: bash rtd-me.sh.cmd [--auto|--interactive|--noninteractive]
       [--templates] [--oem-tweaks] [--components core,desktop,themes,templates,tweaks,workstation] [--profile auto|headless|desktop|vdi]
       [--handoff tools-only|oem|template|workstation|server-template] [--update|--repair|--rollback] [--plan]
       [--source-dir DIRECTORY] [--root DIRECTORY]
Installed copy: --login-user | --enable-xhost | --login-system [quotes-file]
Desktop login: --first-desktop (user), --first-login-workstation or
--first-login-bundle-manager (factory handoff only, root).
Guest options: --guest-user NAME [--create-user] [--guest-group GROUP]
               [--first-login SESSION [--on-clone]]
Use with --handoff workstation on a desktop or --handoff oem on a server.
The OS normally creates the account. --create-user creates it only if absent,
with a home and a locked password. Existing passwords and SSH keys are untouched.
--first-login (workstation only) enables one local graphical sign-in and opens
Software Bundles as administrator. Use a preset like ubuntu-gnome or default.
--on-clone waits for a new VM UUID. Neither option triggers factory resealing.
--handoff server-template keeps the configured account and powers off once after boot.
Template handoff: --handoff template --guest-user BUILDER [--defer-seal]
On a fresh desktop image only: prepare the native new-user wizard and power
off at first boot. With --defer-seal, the VM builder calls the installed
--seal-guest after its scripts, verifies readiness and owns shutdown.
No arguments: choose components in the desktop window or terminal.
--auto uses the saved selection or detects the desktop, without setup questions.
--interactive also shows the chooser with --root or --source-dir.
--components accepts a comma-separated selection (or all). Desktop Admin
and Theme Studio Plus! include Core. Workstation is independent and opt-in.
--templates adds shared document templates to the saved or requested set.
The templates component includes Core, not the other desktop applications.
--oem-tweaks adds GNOME usability defaults, dock and MOTD with Desktop Admin.
These preferences are opt-in, not part of the default profile or --components all.
--root builds an isolated filesystem tree without package or OEM changes.
--source-dir uses local RTD-* Git repositories instead of GitHub.
HELP
}

# Zenity fallback for desktops without GTK bindings and legacy profile runs.
viewer_pid=
viewer_theme=
viewer_markup=0
stage=

desktop_session() {
        # Check whether Setup can display a graphical interface.
        [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} && -z ${SSH_CONNECTION:-}${SSH_TTY:-} ]] &&
                [[ -n ${XDG_CURRENT_DESKTOP:-}${DESKTOP_SESSION:-} ||
                ${XDG_SESSION_TYPE:-} == x11 || ${XDG_SESSION_TYPE:-} == wayland ]]
}

setup_artwork() {
        # Locate the artwork used by the installer.
        local asset=docs/images/$1 image=$viewer_theme/$2 checksum=$3
        if [[ -r ${script%/*}/$asset ]]; then
                cp -- "${script%/*}/$asset" "$image" || return 1
        elif [[ -n $sources ]]; then
                cp -- "$sources/RTD-Setup/$asset" "$image" || return 1
        else
                # A standalone download of rtd-me.sh.cmd has no adjacent assets.
                curl -fsSL --max-time 8 "https://raw.githubusercontent.com/$owner/RTD-Setup/main/$asset" \
                        -o "$image" 2>/dev/null || return 1
        fi
        printf '%s  %s\n' "$checksum" "$image" | sha256sum --check --status || return 1
}

prepare_theme() {
        # Prepare styling for the progress window.
        local gtk=$1
        viewer_theme=$(mktemp -d /tmp/rtd-setup-ui.XXXXXXXX) || return 1
        setup_artwork runtime-data.png logo.png cb30f3fc40427a12362bd4975b5167c89bff24e353ff183b96c685936fccc153 || return 1
        if [[ $gtk == gtk-3.0 ]]; then
                setup_artwork rtd-setup.svg rtd-setup.svg f651c8c23d8aac88cca1ff04c8fcb32cc65aaafccc8337e834ff40560d813b1e ||
                        rm -f -- "$viewer_theme/rtd-setup.svg"
        fi
        mkdir "$viewer_theme/$gtk" || return 1
        cat > "$viewer_theme/$gtk/gtk.css" <<'CSS'
window { background: #ffffff; color: #18334c; }
.message-area, .heading-bin, .response-area { padding: 0; margin: 0; }
dialog > box, .message-area > .child {
    padding: 148px 32px 26px;
    background-image: url("../logo.png"),
        linear-gradient(to bottom, #f3faff, #e4f2fe 126px, #c8dff2 126px, #ffffff 127px);
    background-position: calc(50% + 14px) -49px, left top;
    background-size: 360px 240px, 100% 100%;
    background-repeat: no-repeat;
}
dialog label, .message-area > .child label {
    color: #18334c; font-size: 15px;
}
progressbar trough {
    min-height: 10px; background: #dceaf5; border: 0; border-radius: 6px;
}
progressbar progress {
    min-height: 10px; background: linear-gradient(to right, #0067bc, #00a4de);
    border: 0; border-radius: 6px;
}
CSS
        # Only public artwork and CSS are shared with the invoking desktop user.
        chmod 755 "$viewer_theme" "$viewer_theme/$gtk" &&
                chmod 644 "$viewer_theme/logo.png" "$viewer_theme/$gtk/gtk.css"
}

stop_splash() {
        # Close the splash viewer and release its resources.
        if [[ -n $viewer_pid ]]; then
                exec {viewer_fd}>&-
                wait "$viewer_pid" || :
                viewer_pid=
        fi
        if [[ -n $viewer_theme ]]; then
                rm -rf -- "$viewer_theme"
                viewer_theme=
        fi
}

desktop_identity() {
        # Resolve the original desktop user before elevation.
        if (( EUID == 0 )) && [[ ${SUDO_UID:-0} != 0 ]]; then
                [[ $SUDO_UID =~ ^[0-9]+$ && ${SUDO_GID:-} =~ ^[0-9]+$ ]] || return 1
                command -v setpriv >/dev/null || return 1
                desktop_user=(setpriv --reuid="$SUDO_UID" --regid="$SUDO_GID" --init-groups --reset-env
                        env "XDG_RUNTIME_DIR=/run/user/$SUDO_UID" "LANG=${LANG:-C.UTF-8}"
                        "XDG_CURRENT_DESKTOP=${XDG_CURRENT_DESKTOP:-${DESKTOP_SESSION:-}}"
                        ${DISPLAY+"DISPLAY=$DISPLAY"} ${WAYLAND_DISPLAY+"WAYLAND_DISPLAY=$WAYLAND_DISPLAY"}
                        ${XAUTHORITY+"XAUTHORITY=$XAUTHORITY"} ${DBUS_SESSION_BUS_ADDRESS+"DBUS_SESSION_BUS_ADDRESS=$DBUS_SESSION_BUS_ADDRESS"})
        fi
}

start_splash() {
        # Launch the progress viewer for this session.
        local version
        local -a theme=()
        command -v zenity >/dev/null || return 1
        version=$(timeout 3 "${desktop_user[@]}" zenity --version </dev/null 2>/dev/null) || return 1
        [[ $version == 3.* || $version == 4.* ]] || return 1
        if [[ $version == 4.* ]]; then viewer_markup=1; fi
        if prepare_theme "gtk-${version%%.*}.0"; then
                theme=(env "XDG_CONFIG_HOME=$viewer_theme")
        fi
        exec {viewer_fd}> >(exec "${desktop_user[@]}" "${theme[@]}" zenity --progress \
                        --title="RTD Power Tools · Setup" --width=440 --no-cancel --auto-close \
                --percentage=0 --text="Preparing installation…" >/dev/null 2>&1)
        viewer_pid=$!
        sleep 0.15
        kill -0 "$viewer_pid" 2>/dev/null
}

progress() {
        # Report a phase change to the active viewer.
        local index=$1 total=${#steps[@]} i line mark checklist="" percent heading
        # Keep redirected progress plain for the GTK reader and unattended logs.
        local lead='' reset=''
        if [[ -t 1 && -n ${TERM:-} && $TERM != dumb && -z ${NO_COLOR:-} ]]; then
                lead=$'\033[1;36m▶ '
                if (( index == total )); then lead=$'\033[1;32m✓ '; fi
                reset=$'\033[0m'
        fi
        percent=$((100 * index / total))
        line="${steps[index]:-Installation complete}"
        if (( index < total )); then
                printf '%s[%3d%%]%s Step %d of %d: %s\n' "$lead" "$percent" "$reset" "$((index + 1))" "$total" "$line"
        else
                printf '%s[100%%]%s %s\n' "$lead" "$reset" "$line"
        fi
        [[ -n $viewer_pid ]] || return 0
        heading="${profile^} installation   ·   Step $((index + 1)) of $total"
        [[ $profile == vdi ]] && heading="VDI${heading#Vdi}"
        if (( index == total )); then heading="Installation complete"; fi
        if (( viewer_markup )); then heading="<b>$heading</b>"; fi

        for i in "${!steps[@]}"; do
                line=${steps[i]}
                if (( i < index )); then
                        mark="✓"
                        if (( viewer_markup )); then mark='<span foreground="#088265"><b>✓</b></span>'; fi
                elif (( i == index )); then
                        mark="▶"
                        if (( viewer_markup )); then line="<span foreground=\"#0067bc\"><b>$line</b></span>"; fi
                else
                        mark="○"
                fi
                checklist+="\\n$mark   $line"
        done

        # Zenity consumes one label update per line, with escaped newlines.
        if ! (printf '# %s\\n%s\\n\\nOverall progress: %d%%\n%d\n' \
                        "$heading" "$checklist" "$percent" "$percent" >&"$viewer_fd") 2>/dev/null; then
                stop_splash
        fi
}

cleanup_install() {
        # Release temporary files and the progress viewer on exit.
        local rc=$?
        stop_splash
        if [[ -n $stage ]]; then rm -rf -- "$stage"; fi
        if (( rc )); then printf 'RTD installation failed (exit %s).\n' "$rc" >&2; fi
}

# The desktop and terminal pickers both feed this whitelist. The shell never
# evaluates user input or uses it as a repository name.
normalize_selection() {
        # Canonicalize the requested component set.
        local item key
        local -a items
        local has_core=0 has_desktop=0 has_themes=0 has_templates=0 has_tweaks=0 has_workstation=0
        key=${1,,}
        [[ $key != *$'\n'* && $key != ,* && $key != *, && $key != *,,* ]] || return 1
        IFS=' ,' read -ra items <<< "$key"

        for item in "${items[@]}"; do

                case $item in
                        core|1) has_core=1 ;;
                        desktop|2) has_core=1; has_desktop=1 ;;
                        themes|studio|3) has_core=1; has_themes=1 ;;
                        workstation|4) has_workstation=1 ;;
                        templates|5) has_core=1; has_templates=1 ;;
                        tweaks|oem-tweaks|6) has_core=1; has_desktop=1; has_tweaks=1 ;;
                        all) has_core=1; has_desktop=1; has_themes=1; has_templates=1; has_workstation=1 ;;
                        *) return 1 ;;
                esac

        done

        selection=
        if (( has_core )); then selection=core; fi
        if (( has_desktop )); then selection+=,desktop; fi
        if (( has_themes )); then selection+=,themes; fi
        if (( has_templates )); then selection+=,templates; fi
        if (( has_tweaks )); then selection+=,tweaks; fi
        if (( has_workstation )); then selection+=${selection:+,}workstation; fi
        [[ -n $selection ]]
}

selected() {
        # Check whether a component is in the current plan.
        [[ ,$selection, == *,"$1",* ]];
}

choose_terminal() {
        # Find a usable terminal for interactive setup.
        local answer
        cat <<'MENU'
RunTime Data  /  RTD Setup
Choose what to install

  1  Core Admin                 System maintenance and SSH tools
  2  Desktop Admin              Graphical tools and app shortcuts
  3  Theme Studio Plus!         Wallpapers, build tools and GNOME extensions
  4  Virtualization Workstation Manage local and remote virtual machines
  5  Document Templates         Shared RTD files in your Templates folder
  6  OEM usability tweaks       GNOME controls, dock and MOTD (includes Desktop Admin)

Desktop Admin, Theme Studio Plus! and Templates include Core. Workstation is independent.
Choosing a new RTD set replaces previously managed components not selected.
MENU

        while :; do
                printf 'Numbers separated by commas, all, or q to cancel [%s]: ' "$defaults"
                if ! IFS= read -r answer; then
                        echo 'No selection received. Use --auto for unattended installation.' >&2
                        return 2
                fi

                case ${answer,,} in q|quit|cancel) return 1 ;; esac

                if normalize_selection "${answer:-$defaults}"; then return 0; fi
                echo 'Please select one or more options from 1 to 6.' >&2
        done

}

# Zenity remains available on desktops without the Python GTK bindings.
choose_zenity() {
        # Choose a graphical dialog backend.
        local id result rc=0 chosen
        local -a rows=()

        for id in core desktop themes workstation templates tweaks; do
                chosen=FALSE
                if [[ ,$defaults, == *,"$id",* ]]; then chosen=TRUE; fi

                case $id in
                        core) rows+=("$chosen" core "Core Admin" "System and SSH tools") ;;
                        desktop) rows+=("$chosen" desktop "Desktop Admin" "Graphical utilities") ;;
                        themes) rows+=("$chosen" themes "Theme Studio Plus!" "Desktop and terminal looks") ;;
                        workstation) rows+=("$chosen" workstation "Virtualization Workstation" "Manage virtual machines") ;;
                        tweaks) rows+=("$chosen" tweaks "OEM usability tweaks" "GNOME controls, dock and MOTD · includes Desktop Admin") ;;
                        templates) rows+=("$chosen" templates "Document Templates" "Shared templates for every account") ;;
                esac

        done

        result=$("${desktop_user[@]}" zenity --list --checklist --title='RunTime Data · RTD Setup' \
                        --text='Choose what to install. Desktop Admin, Theme Studio Plus! and Templates include Core.' \
                        --column=Install --column=ID --column=Component --column=Description --hide-column=2 \
                --print-column=2 --separator=, --width=620 --height=410 --ok-label=Continue "${rows[@]}") || rc=$?
        (( rc == 0 )) || return "$rc"
        [[ -n $result ]] && normalize_selection "$result"
}

# Run one operation at a time. Never retry a successful activation just
# because a later, independent Workstation or verification step failed.
run_step() {
        # Report the phase while preserving the command result.
        local rc answer attempt=1
        progress "$step"

        while :; do
                if "$@" </dev/null; then
                        step=$((step + 1))
                        return 0
                else
                        rc=$?
                fi
                printf 'Failed: %s (exit %d).\n' "${steps[step]}" "$rc" >&2
                if [[ $1 == install_workstation && -n $tools ]]; then
                        echo 'The selected RTD tools are already installed. Only Workstation needs attention.' >&2
                fi
                if [[ $1 == checkout && -z $sources && $attempt -ge 3 ]]; then
                        printf 'Could not fetch or verify %s. No GitHub login is needed. Check GitHub access and the repository address, then retry.\n' "$3" >&2
                fi
                if [[ $1 == checkout && ( -z $sources || $automatic == 1 ) ]] && (( attempt < 3 )); then
                        printf 'Retrying download (%d/3)…\n' "$((attempt + 1))"
                        if [[ -z $sources ]]; then echo 'The public RTD download does not require a GitHub login.' >&2; fi
                        sleep "$attempt"
                elif (( interactive )); then
                        if (( show_gui )); then
                                stop_splash
                                "${desktop_user[@]}" zenity --question --title='RTD Setup' --ok-label=Retry --cancel-label=Stop \
                                        --text="${steps[step]} failed. Check the terminal output, correct the problem and retry." || return "$rc"
                                start_splash || { stop_splash; show_gui=0; }
                        else
                                printf 'Retry this step? [r/N]\n'
                                IFS= read -r answer || return "$rc"

                                case ${answer,,} in r|retry|y|yes) ;; *) return "$rc" ;; esac

                        fi
                else
                        if [[ -z $root ]]; then echo 'Review /var/log/rtd/setup.log, correct the error and rerun Setup.' >&2; fi
                        return "$rc"
                fi
                attempt=$((attempt + 1))
                progress "$step"
        done

}

checkout() {
        # Fetch a component checkout into staging.
        local component=$1 repo=$2 branch=$3 url directory revision refs
        local -a options=(--quiet) fetch=(git)
        directory=$stage/$component
        url="https://github.com/$owner/$repo.git"
        if [[ -n $sources ]]; then
                url="$sources/$repo"
                if [[ $component == workstation && ! -e $url && -d $sources/RTD\ Virtualization\ Workstation ]]; then
                        url="$sources/RTD Virtualization Workstation"
                fi
        else
                # GIT_TERMINAL_PROMPT alone still permits GUI askpass and credential helpers.
                fetch=(env GIT_TERMINAL_PROMPT=0 GIT_ASKPASS= git -c credential.helper=)
        fi
        # Workstation is a separate project. Prefer main, but its upstream still
        # advertises master. Never substitute a tag or another arbitrary branch.
        if [[ $component == workstation ]]; then
                refs=$("${fetch[@]}" ls-remote --symref -- "$url" HEAD refs/heads/main) || return 1
                if ! grep -q $'\trefs/heads/main$' <<< "$refs" && grep -q $'^ref: refs/heads/master\tHEAD$' <<< "$refs"; then
                        branch=master
                fi
        fi
        if (( interactive )); then options=(--progress); fi
        if [[ $component == themes ]]; then options+=(--filter=blob:none --no-checkout); fi
        printf 'Fetching %s (%s)\n' "$repo" "$branch"
        # This directory belongs only to this attempt, under the private fetch tree.
        if [[ -e $directory ]]; then rm -r -- "$directory" || return 1; fi
        "${fetch[@]}" clone "${options[@]}" --depth 1 --no-local --single-branch --no-tags --branch "$branch" \
                -- "$url" "$directory" || return 1
        revision=$(git -C "$directory" rev-parse --verify "refs/remotes/origin/$branch^{commit}") || return 1
        [[ $(git -C "$directory" rev-parse HEAD) == "$revision" ]] || return 1
        if [[ $component == themes ]]; then
                local installer=$directory/modules/installer/install.py descriptor=$directory/modules/installer/install.json
                "${fetch[@]}" -C "$directory" sparse-checkout set --no-cone \
                        '/modules/installer/install.py' '/modules/installer/install.json' || return 1
                "${fetch[@]}" -C "$directory" read-tree -mu HEAD || return 1
                git -C "$directory" diff-index --quiet "$revision" -- || return 1
                if [[ -f $descriptor && ! -L $descriptor ]] && python3 -I -c \
                        'import json,sys; sys.exit(json.load(open(sys.argv[1])).get("checkout") != "incremental")' "$descriptor"; then
                        [[ -f $installer && ! -L $installer ]] || return 1
                        python3 -I -B "$installer" --checkout "$root/opt/rtd/themes" managed || return 1
                else
                        # Local mirrors created before Themes gained its checkout phase.
                        "${fetch[@]}" -C "$directory" sparse-checkout set --no-cone '/*' '!/modules/installer/payloads/' \
                                '!/payload/*/variants/' || return 1
                fi
        fi
        if ! git -C "$directory" diff-index --quiet "$revision" --; then
                echo "Checkout verification failed: $repo ($branch)" >&2; return 1
        fi
        printf '%s: %s\n' "$repo" "$revision"
        if [[ $component == workstation ]]; then
                local file

                for file in install.sh packaging/prerequisites.sh packaging/progress.sh rtd_vw/__main__.py; do
                        [[ -f $directory/$file && ! -L $directory/$file ]] ||
                                { printf 'Incomplete Workstation checkout: %s\n' "$file" >&2; return 1; }
                done

        fi
}

install_workstation() {
        # Delegate Workstation installation to its own installer.
        local app=$root/opt/rtd-virtualization-workstation
        local menu=$root/usr/local/share/applications
        # DESTDIR must never redirect an isolated installation to the host.
        [[ $(realpath -m -- "$app") == "$app" && $(realpath -m -- "$menu") == "$menu" ]] ||
                { echo 'Refusing a redirected Workstation installation path.' >&2; return 1; }
        if [[ -d $app && -n $(find "$app" -type l -not -path '*/.venv/*' -print -quit) ]]; then
                echo "Unexpected symlink in $app. Inspect it before retrying." >&2
                return 1
        fi
        # Use the project's own prerequisite checks, package receipt and menu
        # installer. Keep its progress in the same log, not a second GUI.
        env -u DISPLAY -u WAYLAND_DISPLAY TERM=dumb DESTDIR="$root" DEBIAN_FRONTEND=noninteractive \
                bash "$stage/workstation/install.sh" || return $?
        [[ -x $app/rtd-workstation && -s $app/.rtd-files && -s $menu/rtd-vw.desktop ]] ||
                { printf 'Workstation verification failed: %s\n' "$app" >&2; return 1; }
}

# Use the actual post-transaction profile (rollback can cross profiles).
# Only the account owner touches their XDG folders. Launcher refresh also
# requires a local display, but template links work from an SSH terminal too.
refresh_desktop() {
        # Refresh user launchers outside the privileged installer.
        local library=$live/core/_rtd_library action=--refresh-desktop
        [[ -z $root && -n $tools && $handoff == tools-only && -r $live/.rtd-profile ]] || return 0
        if (( EUID == 0 )); then
                # A regular elevated worker returns to its unprivileged supervisor.
                # Direct sudo invocations can use the same identity as the splash.
                [[ ${RTD_REFRESH_PARENT:-} != 1 && ${SUDO_UID:-0} != 0 ]] || return 0
                desktop_identity && (( ${#desktop_user[@]} )) || return 0
        fi
        if grep -Fq -- '--sync-templates)' "$library"; then
                if ! "${desktop_user[@]}" bash "$library" --sync-templates; then
                        echo 'RTD installed. Check your Templates folder and retry --sync-templates as your user.' >&2
                fi
        fi
        desktop_session || return 0

        case $(<"$live/.rtd-profile") in desktop|vdi) ;; *) return 0 ;; esac

        if [[ -r $live/.rtd-components && ,$(<"$live/.rtd-components"), == *,tweaks,* ]]; then
                if ! "${desktop_user[@]}" bash "$library" --oem-tweaks; then
                        echo "GNOME preferences pending. Sign in again to retry." >&2
                fi
        fi
        # Rollback may have restored a release with only the login action.
        if ! grep -Fq -- '--refresh-desktop)' "$library"; then action=--app-folder; fi
        printf 'Refreshing desktop launchers…\n'
        if ! "${desktop_user[@]}" bash "$library" "$action"; then
                printf 'RTD installed. The desktop may keep older icons until your next login.\n' >&2
        fi
        return 0
}

verify_install() {
        # Check that the selected installation is usable.
        if [[ ! -s $live/.rtd-install.json || ! -s $live/.rtd-profile || $(<"$live/.rtd-profile") != "$profile" ||
                        ! -x $root/usr/local/bin/rtd-self-update ]]; then
                printf 'RTD registration verification failed: %s\n' "$live" >&2
                return 1
        fi
        [[ $(<"$live/.rtd-components") == "$tools" ]] || {
                echo "Installed components differ from the requested selection." >&2; return 1
        }
}

picker_gtk_ready() {
        # Probe the dependencies of the graphical picker.
        python3 -I -c 'import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk, GdkPixbuf' >/dev/null 2>&1
}

dependencies() {
        # Determine what must be available before fetching components.
        local pkg missing=()

        for pkg in git python3 curl; do
                command -v "$pkg" >/dev/null || missing+=("$pkg")
        done

        [[ -s /etc/ssl/certs/ca-certificates.crt || -s /etc/pki/tls/certs/ca-bundle.crt || -s /etc/ssl/ca-bundle.pem ]] || missing+=(ca-certificates)
        if [[ $handoff != tools-only ]]; then
                command -v sudo >/dev/null || missing+=(sudo)
        fi
        if [[ $profile != headless && $handoff == oem ]]; then
                command -v xterm >/dev/null || missing+=(xterm)
        fi
        if (( ! noninteractive )) && [[ $profile == headless ]]; then
                command -v dialog >/dev/null || missing+=(dialog)
        fi
        if (( ${#missing[@]} )); then install_packages "${missing[@]}" || return 1; fi

        for pkg in git python3 curl; do
                command -v "$pkg" >/dev/null || { echo "Missing required command: $pkg" >&2; return 1; }
        done

        if (( show_gui )) && ! command -v zenity >/dev/null; then
                install_packages zenity || printf 'Zenity unavailable; continuing in the terminal.\n' >&2
        fi
}

install_packages() {
        # Prepare missing packages with the platform package manager.
        local -x DEBIAN_FRONTEND=noninteractive
        if command -v apt-get >/dev/null; then
                # Debian netinst may still list the installation CD. Use the existing
                # installer indexes first; refresh only when resolution actually fails.
                apt-get install -y --no-remove --no-install-recommends "$@" ||
                        { apt-get update && apt-get install -y --no-remove --no-install-recommends "$@"; }
        elif command -v dnf >/dev/null; then dnf install -y "$@"
        elif command -v yum >/dev/null; then yum install -y "$@"
        elif command -v zypper >/dev/null; then
                # Minimal SUSE images may not have Git or a default Python package.
                # Ask for the interpreter file so Zypper picks the matching version.
                local pkg packages=()

                for pkg in "$@"; do

                        case $pkg in
                                git) packages+=(git-core) ;;
                                python3) packages+=(/usr/bin/python3) ;;
                                *) packages+=("$pkg") ;;
                        esac

                done

                zypper --non-interactive install -y "${packages[@]}"
        else echo "Install the following prerequisites: $*" >&2; return 1
        fi
}

# Keep the download self-contained: the GUI is just an unprivileged
# supervisor. Package changes and activation always go through Bash.
setup_window() {
        # Present the graphical component selector.
        local rc=0 image=""
        if prepare_theme gtk-3.0; then image=$viewer_theme/logo.png; fi
        python3 -I - "$script" "$image" "$defaults" "$live" "$@" <<'RTD_GTK' || rc=$?
"""Desktop supervisor for the same installer used in the terminal."""
import codecs
import os
import re
import subprocess
import sys
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk, Pango

if not Gtk.init_check()[0]:
    sys.exit(78)
script, logo, defaults, live, *args = sys.argv[1:]
css = Gtk.CssProvider()
css.load_from_data(b"""
window {background: #f5f8fc; color: #122e49; font-family: sans-serif; font-size: 14px;}
window.immersive {
    background:
        radial-gradient(ellipse at 108% -12%, transparent 42%, rgba(119,218,255,.13) 42.1%, transparent 56%),
        radial-gradient(ellipse at -8% 115%, transparent 49%, rgba(54,181,245,.16) 49.1%, transparent 63%),
        linear-gradient(125deg, #082947, #005795 56%, #0089b9);
}
#panel {background: #f5f8fc;}
.immersive #panel {border-radius: 16px; margin: 16px 0; box-shadow: 0 14px 40px rgba(0,20,45,.32);}
.immersive #mast {border-radius: 16px 16px 0 0;}
.immersive #foot {border-radius: 0 0 16px 16px;}
#mast, #foot {background: white; padding: 14px 28px;}
#mast {border-bottom: 1px solid #dfe7ef;}
#foot {border-top: 1px solid #dfe7ef;}
#brand {color: #006fbb; font-size: 22px; font-weight: bold;}
#badge {background: #edf5fd; color: #1763a0; padding: 6px 12px; border-radius: 20px; font-weight: bold; font-size: 12px;}
#body {padding: 20px 28px;}
#title {font-size: 24px; font-weight: bold; color: #102d49;}
#hint {color: #4a6379; font-size: 13px;}
#name {font-weight: bold; color: #152f48; font-size: 15px;}
#note {color: #425f78; font-size: 12px;}
button {background: #fff; color: #334d65; border: 1px solid #ccd9e5; border-radius: 8px; padding: 8px 18px; box-shadow: none; text-shadow: none;}
button:hover {background: #edf5ff; border-color: #6ea7d7;}
button:focus {outline: 2px solid #609ee4; outline-offset: 2px;}
button#mode {padding: 5px 10px; margin-left: 12px; font-size: 12px;}
button#go {background: #006ec3; border-color: #006ec3; color: white; font-weight: bold;}
button#go:hover {background: #045a9d;}
button#go:disabled {background: #8299ab; border-color: #8299ab;}
button.card {padding: 11px 15px; border-radius: 11px; border: 1px solid #d2deea; background: white;}
button.card:checked {background: #edf6ff; border-color: #69a9e3;}
button.card:hover {border-color: #0075ca; background: #e4f2ff;}
#symbol {color: #176db6; background: #dceeff; border-radius: 10px; padding: 10px;}
#tick {color: #0876c7;}
#idle {color: #8193a6;}
#done {color: #0c7861;}
#current {color: #0067bc; font-weight: bold;}
#error {color: #b13625; font-weight: bold;}
progressbar trough, progressbar progress {min-height: 10px; border: none; border-radius: 8px;}
progressbar trough {background: #dce7f1;}
progressbar progress {background: linear-gradient(to right,#0069c1,#00a6d9);}
#output, #output text {background: #12283d; color: #e4f3ff; font: 12px monospace;}
.compact #mast, .compact #foot {padding: 6px 16px;}
.compact #body {padding: 10px 16px;}
.compact button.card {padding: 6px 12px;}
""")
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

def box(parent, name="", gap=0, row=False, expand=False):
    widget = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL if row else Gtk.Orientation.VERTICAL, spacing=gap)
    widget.set_name(name)
    parent.pack_start(widget, expand, True, 0)
    return widget

def label(parent, text, name, expand=False):
    widget = Gtk.Label(label=text, xalign=0)
    widget.set_name(name)
    widget.set_line_wrap(True)
    parent.pack_start(widget, expand, True, 0)
    return widget

class Panel(Gtk.Box):
    WIDTH = 642

    # A natural width, not a minimum: narrow screens can still wrap the labels.
    def do_get_preferred_width(self):
        minimum, _ = Gtk.Box.do_get_preferred_width(self)
        return minimum, max(self.WIDTH, minimum)

class Page(Gtk.ScrolledWindow):
    # GTK's scroller normally measures unwrapped text. Request the height of
    # the wrapped cards, but still let short displays scroll between the bars.
    def do_get_preferred_height_for_width(self, width):
        minimum, natural = Gtk.ScrolledWindow.do_get_preferred_height_for_width(self, width)
        if self.get_child():
            natural = max(natural, self.get_child().get_preferred_height_for_width(width)[1])
        return minimum, natural

class Setup(Gtk.Window):
    def __init__(self):
        GLib.set_prgname("rtd-setup")
        super().__init__(title="RTD Setup")
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_default_size(Panel.WIDTH, -1)
        if logo:
            Gtk.IconTheme.get_default().prepend_search_path(os.path.dirname(logo))
        self.set_icon_name("rtd-setup")
        self.connect("delete-event", self.close_window)
        self.connect("key-press-event", self.key)
        self.connect("window-state-event", self.window_state)
        self.connect("size-allocate", self.fit_screen)
        self.child = None
        self.refresh_notice = None
        self.last_phase = None
        self.result = 0
        self.waiting = False
        self.rows = []
        self.index = 0
        self.main = Panel(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        self.main.set_name("panel")
        self.add(self.main)
        mast = box(self.main, "mast", row=True)
        try:
            art = GdkPixbuf.Pixbuf.new_from_file_at_scale(logo, 306, 204, True)
            image = Gtk.Image.new_from_pixbuf(art.new_subpixbuf(28, 64, 226, 64))
            mast.pack_start(image, False, False, 0)
        except (GLib.Error, TypeError):
            label(mast, "RunTime Data", "brand")
        self.mode = Gtk.Button()
        self.mode.set_name("mode")
        self.mode.set_valign(Gtk.Align.CENTER)
        self.mode.set_always_show_image(True)
        self.mode.connect("clicked", self.toggle_fullscreen)
        mast.pack_end(self.mode, False, False, 0)
        self.set_mode(False)
        self.badge = Gtk.Label(label="RTD Setup   /   Linux")
        self.badge.set_name("badge")
        self.badge.set_valign(Gtk.Align.CENTER)
        self.badge.set_ellipsize(Pango.EllipsizeMode.END)
        mast.pack_end(self.badge, False, False, 0)
        # Keep the header and action buttons reachable on short VM displays.
        self.viewport = Page()
        self.viewport.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.viewport.set_propagate_natural_height(True)
        self.main.pack_start(self.viewport, True, True, 0)
        self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.body.set_name("body")
        self.viewport.add(self.body)
        self.title = label(self.body, "Choose what to install", "title")
        self.hint = label(self.body, "", "hint")
        self.cards = box(self.body, gap=9)
        self.cards.set_margin_top(8)
        self.choices = {}
        for key, name, detail, icon in (
            ("core", "Core Admin", "System maintenance, troubleshooting and remote support", "utilities-terminal"),
            ("desktop", "Desktop Admin", "Graphical utilities and desktop configuration", "video-display"),
            ("themes", "Theme Studio Plus!", "Wallpapers, build tools and compatible GNOME Shell extensions", "applications-graphics"),
            ("workstation", "Virtualization Workstation", "Create and manage local and remote virtual machines", "computer"),
            ("tweaks", "OEM usability tweaks", "GNOME controls, dock and MOTD · includes Desktop Admin", "preferences-system"),
            ("templates", "Document Templates", "Shared RTD documents in your Templates folder", "folder-templates"),
        ):
            button = Gtk.ToggleButton()
            button.set_active(key in defaults.split(","))
            button.get_style_context().add_class("card")
            button.get_accessible().set_name(name)
            content = Gtk.Box(spacing=14)
            button.add(content)
            symbol = Gtk.Image.new_from_icon_name(icon + "-symbolic", Gtk.IconSize.LARGE_TOOLBAR)
            symbol.set_name("symbol")
            symbol.set_valign(Gtk.Align.CENTER)
            content.pack_start(symbol, False, False, 0)
            info = box(content, gap=3, expand=True)
            label(info, name, "name")
            label(info, detail, "hint")
            tick = Gtk.Image()
            content.pack_end(tick, False, False, 0)
            self.cards.add(button)
            self.choices[key] = (button, tick)
            button.connect("toggled", self.update_selection)
        self.note = label(self.body, "Desktop Admin, Theme Studio Plus! and Templates include Core. Workstation is separate.", "note")
        self.note.set_margin_top(6)
        self.foot = box(self.main, "foot", 10, True)
        self.status = label(self.foot, "", "hint", True)
        self.cancel = Gtk.Button(label="Cancel")
        self.cancel.connect("clicked", self.close_window)
        self.foot.add(self.cancel)
        self.go = Gtk.Button(label="Install")
        self.go.set_name("go")
        self.go.connect("clicked", self.start)
        self.foot.add(self.go)
        self.update_selection()
        self.fullscreen()
        self.show_all()

    def fit_screen(self, widget, allocation):
        style = self.get_style_context()
        self.badge.set_visible(allocation.width >= 550)
        compact_height = 820 if self.in_fullscreen or hasattr(self, "bar") else 775
        if allocation.height < compact_height or allocation.width < Panel.WIDTH:
            style.add_class("compact")
        else:
            style.remove_class("compact")

    def set_mode(self, fullscreen):
        self.in_fullscreen = fullscreen
        icon = "view-restore-symbolic" if fullscreen else "view-fullscreen-symbolic"
        action = "Exit full screen (Esc)" if fullscreen else "Full screen (F11)"
        self.mode.set_image(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.BUTTON))
        self.mode.set_label("Esc" if fullscreen else "F11")
        self.mode.set_tooltip_text(action)
        self.mode.get_accessible().set_name(action)

    def window_state(self, widget, event):
        state = event.new_window_state
        if event.changed_mask & Gdk.WindowState.FULLSCREEN:
            self.set_mode(bool(state & Gdk.WindowState.FULLSCREEN))
        style = self.get_style_context()
        immersive = state & (Gdk.WindowState.FULLSCREEN | Gdk.WindowState.MAXIMIZED)
        self.main.set_valign(Gtk.Align.CENTER if immersive else Gtk.Align.FILL)
        self.main.set_margin_start(24 if immersive else 0)
        self.main.set_margin_end(24 if immersive else 0)
        if immersive:
            style.add_class("immersive")
        else:
            style.remove_class("immersive")

    def toggle_fullscreen(self, *_):
        if self.in_fullscreen:
            self.unfullscreen()
        else:
            self.fullscreen()

    def update_selection(self, changed=None):
        core = self.choices["core"][0]
        desktop = self.choices["desktop"][0]
        tweaks = self.choices["tweaks"][0]
        if changed == tweaks and tweaks.get_active():
            desktop.set_active(True)
        elif changed == desktop and not desktop.get_active():
            tweaks.set_active(False)
        if changed == core and not core.get_active():
            for key in ("desktop", "themes", "templates", "tweaks"):
                self.choices[key][0].set_active(False)
        elif changed is not None and changed.get_active() and any(
                changed is self.choices[key][0] for key in ("desktop", "themes", "templates", "tweaks")):
            core.set_active(True)
        self.parts = []
        for key, (button, tick) in self.choices.items():
            active = button.get_active()
            if active:
                self.parts.append(key)
            tick.set_from_icon_name("object-select-symbolic" if active else "list-add-symbolic", Gtk.IconSize.LARGE_TOOLBAR)
            tick.set_name("tick" if active else "idle")
        self.go.set_sensitive(bool(self.parts))
        self.status.set_text(f"{len(self.parts)} of {len(self.choices)} selected")
        removed = set(defaults.split(",")) - set(self.parts)
        if "core" in self.parts and removed and os.path.isfile(os.path.join(live, ".rtd-install.json")):
            self.hint.set_text("Unselected RTD components will be removed. Workstation is independent.")
        else:
            self.hint.set_text("Select the tools you want on this computer.")

    def key(self, widget, event):
        if event.keyval == Gdk.KEY_F11:
            self.toggle_fullscreen()
            return True
        if event.keyval == Gdk.KEY_Escape:
            self.unfullscreen()
            return True
        return False

    def close_window(self, *_):
        if self.child is not None:
            self.hide()
            if self.waiting:
                self.reply(b"n\n")
        else:
            Gtk.main_quit()
        return True

    def reply(self, answer):
        self.waiting = False
        try:
            self.child.stdin.write(answer)
            self.child.stdin.flush()
        except BrokenPipeError:
            pass

    def start(self, *_):
        if self.child is not None:
            if self.waiting:
                self.go.hide()
                self.cancel.set_label("Hide")
                self.reply(b"r\n")
            return
        if not hasattr(self, "bar"):
            self.viewport.get_vadjustment().set_value(0)
            self.cards.destroy()
            self.note.destroy()
            self.bar = Gtk.ProgressBar()
            self.bar.set_margin_top(6)
            self.body.add(self.bar)
            self.list = box(self.body, gap=6)
            self.list.set_margin_top(6)
            heading = label(self.body, "Installation log", "name")
            heading.set_margin_top(8)
            scroll = Gtk.ScrolledWindow()
            # A long Git log line must not raise the window's minimum width.
            scroll.set_policy(Gtk.PolicyType.EXTERNAL, Gtk.PolicyType.AUTOMATIC)
            scroll.set_min_content_height(146)
            self.body.pack_start(scroll, True, True, 0)
            self.log = Gtk.TextView(editable=False, cursor_visible=False, wrap_mode=Gtk.WrapMode.WORD_CHAR,
                                    left_margin=12, right_margin=12, top_margin=9, bottom_margin=9)
            self.log.set_name("output")
            scroll.add(self.log)
            # Follow new lines immediately, including the error above Retry.
            scroll.get_vadjustment().connect("changed", lambda a: a.set_value(a.get_upper() - a.get_page_size()))
            self.body.show_all()
        self.title.set_text("Preparing installation")
        self.hint.set_text("If the terminal asks for your password, press Esc to leave full screen.")
        self.go.hide()
        self.cancel.set_label("Hide")
        self.status.set_text("Starting…")
        self.decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self.partial = ""
        command = ["bash", script, *args, "--components", ",".join(self.parts)]
        if "--interactive" not in args:
            command.append("--interactive")
        try:
            self.child = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                          stderr=subprocess.STDOUT, env=dict(os.environ, RTD_BOOTSTRAP_NO_GUI="1",
                                                                            RTD_SETUP_STREAM="1"))
        except OSError as error:
            self.result = 1
            self.line(str(error))
            self.failure()
            self.cancel.set_label("Close")
            self.go.set_label("Try again")
            self.go.show()
            return
        GLib.io_add_watch(self.child.stdout, GLib.IO_IN | GLib.IO_HUP | GLib.IO_ERR, self.receive)

    def receive(self, channel, condition):
        data = os.read(channel.fileno(), 16384)
        if data:
            # Git redraws progress with CR, while the installer uses LF.
            lines = re.split(r"[\r\n]", self.partial + self.decoder.decode(data))
            self.partial = lines.pop()
            for line in lines:
                if line:
                    self.line(line)
            return True
        if self.partial:
            self.line(self.partial)
        self.result = self.child.wait()
        self.child = None
        self.waiting = False
        if not self.get_visible():
            Gtk.main_quit()
            return False
        self.cancel.set_label("Close")
        if self.result:
            self.failure()
            if not self.rows:
                self.go.set_label("Try again")
                self.go.show()
        else:
            self.title.set_text("Installation complete")
            self.hint.set_text(self.refresh_notice or "Your selected tools are ready.")
            self.status.set_text("100%   ·   Finished")
            self.cancel.set_label("Done")
        return False

    def failure(self):
        if self.result == 75 and not self.rows:
            self.title.set_text("Another RTD installation is running")
            self.hint.set_text("Let that installation finish. Try again only if you still need these changes.")
            self.status.set_text("Installation already in progress")
            return
        self.title.set_text("Installation paused" if self.waiting else "Installation stopped")
        self.hint.set_text("Check the log below and correct the problem before retrying.")
        self.status.set_text(f"Step {self.index + 1} failed" if self.rows else "Could not start")
        if self.index < len(self.rows):
            row, name = self.rows[self.index]
            row.set_name("error")
            row.set_text("✕    " + name)

    def line(self, line):
        if line == "Refreshing desktop launchers…":
            self.hint.set_text(line)
            self.status.set_text("Updating application icons")
        elif line.startswith("RTD installed. The desktop may keep older icons"):
            self.refresh_notice = line
        if line.startswith("RTD_STEPS:"):
            self.rows = [(label(self.list, name, "idle"), name) for name in line[10:].split("|")]
            self.list.show_all()
            return
        if line == "Retry this step? [r/N]":
            self.waiting = True
            self.failure()
            if not self.get_visible():
                self.reply(b"n\n")
                return
            self.cancel.set_label("Stop")
            self.go.set_label("Retry step")
            self.go.show()
            return
        try:
            print(line, flush=True)
        except BrokenPipeError:
            # A closed terminal must not interrupt an active installation.
            sys.stdout = open(os.devnull, "w")
        match = re.match(r"^\[\s*(\d+)%\] (?:Step \d+ of \d+: )?(.*)$", line)
        if match and self.rows:
            percent, current = match.groups()
            names = [name for row, name in self.rows]
            if current in names or current == "Installation complete":
                self.index = names.index(current) if current in names else len(names)
                self.bar.set_fraction(int(percent) / 100)
                self.title.set_text("Installing your tools")
                self.hint.set_text(current)
                self.status.set_text(f"{percent}%   ·   Step {min(self.index + 1, len(names))} of {len(names)}")
                for i, (row, name) in enumerate(self.rows):
                    style, mark = (("done", "✓") if i < self.index else
                                   ("current", "▶") if i == self.index else ("idle", "○"))
                    row.set_name(style)
                    row.set_text(mark + "    " + name)
        if line.startswith(("RTD_STEP:", "Cloning into ")):
            return
        buf = self.log.get_buffer()
        # Git uses carriage returns to update one line per transfer phase.
        phase = re.match(r"^(?:remote: )?([A-Za-z ]+):\s+\d+%", line)
        if phase and phase[1] == self.last_phase:
            buf.delete(buf.get_iter_at_line(buf.get_line_count() - 2), buf.get_end_iter())
        self.last_phase = phase[1] if phase else None
        buf.insert(buf.get_end_iter(), line[:1000] + "\n")
        if buf.get_line_count() > 300:
            buf.delete(buf.get_start_iter(), buf.get_iter_at_line(50))

app = Setup()
Gtk.main()
sys.exit(app.result)
RTD_GTK
        stop_splash
        return "$rc"
}

# The caller opens descriptor 9 for this target. flock attaches the lock to
# the open file description, so it remains held by Bash after the probe exits.
try_setup_lock() {
        # Attempt to lock the chosen installation target.
        local rc=0
        if command -v flock >/dev/null; then
                flock -n -E 75 9 || rc=$?
        else
                python3 -I -c '
import fcntl, sys
try:
    fcntl.flock(9, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    sys.exit(75)
' || rc=$?
        fi
        if (( rc == 75 )); then
                echo "Another RTD installation or update is already running for $root/opt/rtd." >&2
                echo "This request stopped before downloading components. Let the other run finish; retry only if still needed." >&2
        elif (( rc )); then
                echo "Could not check the RTD installation lock in $state. Check directory access and retry." >&2
        fi
        return "$rc"
}

guard_setup() {
        # Exclude overlapping installations before downloads start.
        try_setup_lock || return $?
        # Older Setup and direct registration use only Core's publication lock.
        # Probe it briefly, without holding it when we launch Core ourselves.
        if [[ -f $state/deploy.lock ]]; then
                try_setup_lock 9<"$state/deploy.lock" || return $?
        fi
        # Keep the outer lock in Bash only. A launcher, service or background
        # process spawned by an installer must not keep Setup locked on exit.
        run_selected_setup 9>&-
}

validate_guest_options() {
        # The same validation protects plans, installations and direct repair calls.
        # Only simple identifiers may reach account tools or a systemd unit.
        local profile=$1 handoff=$2 user=$3 group=$4 create=$5 session=$6 clone=$7 deferred=${8:-0}
        if [[ $handoff == server-template && $profile != headless ]]; then return 2; fi

        if [[ $handoff == template ]]; then
                [[ $profile == desktop || $profile == vdi ]] || return 2
                [[ -z $group && -z $session && $create == 0 && $clone == 0 && $deferred =~ ^[01]$ ]] || return 2
                [[ -n $user || $deferred == 0 ]] || return 2
                [[ -z $user || ( $user =~ ^[a-z][a-z0-9_-]{0,30}$ && $user != root ) ]] || return 2
                return 0
        fi

        [[ $deferred == 0 ]] || return 2
        [[ $create =~ ^[01]$ && $clone =~ ^[01]$ ]] || return 2
        if [[ -z $user ]]; then
                [[ -z $group && -z $session && $create == 0 && $clone == 0 ]] || return 2
                return 0
        fi

        case "$profile:$handoff" in
                headless:oem) [[ -z $session ]] || return 2 ;;
                desktop:workstation|vdi:workstation) ;;
                *) return 2 ;;
        esac

        [[ $user =~ ^[a-z][a-z0-9_-]{0,30}$ && $user != root ]] || return 2
        [[ -z $group || ( $group =~ ^[a-z][a-z0-9_-]{0,30}$ && $group != root ) ]] || return 2
        [[ -z $session || $session =~ ^[a-z0-9][a-z0-9-]{0,63}$ ]] || return 2
        [[ $clone == 0 || -n $session ]] || return 2
}

linux_install() {
        # Stage the Linux components and coordinate installation.
        local guest_user="" guest_group="" create_user=0 guest_session="" on_clone=0 defer_seal=0
        local root="" sources="" profile=auto handoff=tools-only mode=install noninteractive=0 plan=0
        local script live state arg show_gui=0 defer_splash=0 step=0 automatic=0 interactive=0
        local requested="" selection="" defaults="" tools="" saved="" gui=0 rc=0 add_templates=0 add_tweaks=0
        local -a steps=("Check system requirements") original=("$@") flags=() desktop_user=()
        script=$(readlink -e -- "${BASH_SOURCE[0]}")
        if (( $# == 0 )); then interactive=1; fi

        while (( $# )); do
                arg=$1; shift

                case $arg in
                        --profile) profile=${1:?missing profile}; shift ;;
                        --root) root=$(realpath -m -- "${1:?missing target}"); shift
                                [[ $root != / ]] || { echo 'Do not use --root for a live installation.' >&2; return 2; } ;;
                        --source-dir) sources=$(realpath -e -- "${1:?missing directory}"); shift ;;
                        --auto) automatic=1; noninteractive=1 ;;
                        --interactive) interactive=1 ;;
                        --templates) add_templates=1 ;;
                        --oem-tweaks) add_tweaks=1 ;;
                        --components) requested=${1:?missing component list}; shift ;;
                        --noninteractive) noninteractive=1 ;;
                        --guest-user) guest_user=${1:?missing guest username}; shift ;;
                        --guest-group) guest_group=${1:?missing guest group}; shift ;;
                        --create-user) create_user=1 ;;
                        --first-login) guest_session=${1:?missing session preset}; shift ;;
                        --on-clone) on_clone=1 ;;
                        --defer-seal) defer_seal=1 ;;
                        --handoff) handoff=${1:?missing handoff}; shift; noninteractive=1 ;;
                        --update|--repair|--rollback)
                                [[ $mode == install ]] || { usage; return 2; }
                                mode=${arg#--}; noninteractive=1 ;;
                        --plan) plan=1 ;;
                        *) usage >&2; return 2 ;;
                esac

        done

        case $profile in auto|headless|desktop|vdi) ;; *) usage >&2; return 2 ;; esac

        case $handoff in tools-only|oem|template|workstation|server-template) ;; *) usage >&2; return 2 ;; esac

        if (( interactive && noninteractive )) ||
                        [[ $handoff != tools-only && ( $mode != install || ( -n $root && $plan == 0 ) ) ]] ||
                [[ $mode == rollback && ( -n $requested || $add_templates == 1 || $add_tweaks == 1 ) ]]; then usage >&2; return 2; fi
        live=$root/opt/rtd
        state=$root/var/lib/rtd
        local requested_profile=$profile
        if [[ $profile == auto ]]; then
                if [[ -s $live/.rtd-profile ]]; then
                        profile=$(<"$live/.rtd-profile")
                        if [[ -s $live/.rtd-components && $handoff == tools-only && $mode != rollback ]]; then
                                saved=$(<"$live/.rtd-components")

                                case "$profile:$saved" in
                                        headless:core|headless:core,templates) ;;
                                        desktop:core,templates|vdi:core,templates) ;;
                                        desktop:*,tweaks|vdi:*,tweaks)

                                                case ${saved%,tweaks} in
                                                        core,desktop|core,desktop,themes|core,desktop,templates|core,desktop,themes,templates) ;;
                                                        *) echo "Invalid saved components. Specify --profile explicitly." >&2; return 2 ;;
                                                esac

                                        ;;
                                        desktop:*|vdi:*)

                                                case ${saved%,templates} in
                                                        core,desktop|core,themes|core,desktop,themes) ;;
                                                        *) echo "Invalid saved components. Specify --profile explicitly." >&2; return 2 ;;
                                                esac

                                        ;;
                                        *) echo "Invalid saved components. Specify --profile explicitly." >&2; return 2 ;;
                                esac

                        fi
                elif { [[ -z $root ]] && desktop_session; } ||
                                compgen -G "$root/usr/share/wayland-sessions/*.desktop" >/dev/null ||
                                compgen -G "$root/usr/share/xsessions/*.desktop" >/dev/null; then
                        profile=desktop
                else profile=headless
                fi
        fi

        case $profile in
                headless) defaults=${saved:-core} ;;
                desktop|vdi) defaults=${saved:-core,desktop,themes} ;;
                *) usage >&2; return 2 ;;
        esac

        if [[ $profile == headless && $handoff == template ]]; then echo "Use the OEM server handoff for headless builds" >&2; return 2; fi
        if [[ ${RTD_BOOTSTRAP_NO_GUI:-0} != 1 ]] && desktop_session; then
                gui=1
                desktop_identity || gui=0
        fi

        # Additive flags preselect cards. A re-launched picker already carries
        # the final selection, including any cards the user has unchecked.
        local extras=""
        if (( add_templates )); then extras+=,templates; fi
        if (( add_tweaks )); then extras+=,tweaks; fi
        if [[ -n $extras ]]; then
                if [[ -n $requested ]]; then
                        if (( ! interactive )); then requested+=$extras; fi
                else
                        normalize_selection "$defaults$extras"
                        defaults=$selection
                        selection=""
                fi
        fi
        if [[ -n $requested ]]; then
                normalize_selection "$requested" || { echo 'Invalid component selection.' >&2; usage >&2; return 2; }
        elif (( interactive )); then
                # The unprivileged window owns selection and supervises this same
                # script with explicit components. No sudo or changes until Install.
                if (( gui && ! plan && EUID != 0 )) && picker_gtk_ready; then
                        setup_window "${original[@]}" || rc=$?
                        if (( rc != 78 )); then return "$rc"; fi
                        echo 'GTK display unavailable; trying the fallback picker.' >&2
                fi
                if (( gui && ! plan )) && command -v zenity >/dev/null; then
                        rc=0
                        choose_zenity || rc=$?
                        if (( rc == 1 )); then echo 'Installation cancelled.'; return 0; fi
                        if (( rc != 0 )); then gui=0; fi
                fi
                if [[ -z $selection ]]; then
                        rc=0
                        choose_terminal || rc=$?
                        if (( rc == 1 )); then echo 'Installation cancelled.'; return 0; fi
                        if (( rc != 0 )); then return "$rc"; fi
                fi
                if (( ! ${#original[@]} )); then original+=(--interactive); fi
                original+=(--components "$selection")
        else
                selection=$defaults
        fi

        tools=${selection%,workstation}
        if [[ $tools == workstation ]]; then tools=""; fi
        if [[ -n $requested || $interactive == 1 || $add_tweaks == 1 ]]; then
                if [[ $tools == core || ( $tools == core,templates && $profile == headless ) ]]; then
                        profile=headless
                elif [[ $profile != vdi ]]; then
                        profile=desktop
                fi
                if [[ $requested_profile != auto && $requested_profile != "$profile" && $interactive == 0 ]]; then
                        echo 'Selected components conflict with --profile.' >&2; return 2
                fi
        fi
        local -a guest_options=("$guest_user" "$guest_group" "$create_user" "$guest_session" "$on_clone" "$defer_seal")
        validate_guest_options "$profile" "$handoff" "${guest_options[@]}" || { usage >&2; return 2; }

        # Unattended media supplies both the profile and its explicit components.
        # Desktop owns the minimum wallpaper pair. Full Themes is optional.
        if [[ $handoff != tools-only ]]; then
                local guest_tools=${tools%,tweaks}

                case "$profile:${guest_tools%,templates}:$handoff" in
                        headless:core:oem|headless:core:server-template|desktop:core,desktop:*|vdi:core,desktop:*|desktop:core,desktop,themes:*|vdi:core,desktop,themes:*) ;;
                        *) echo 'OEM handoff requires Core for a server or Core and Desktop for a desktop.' >&2; return 2 ;;
                esac

        fi
        # A custom set may lack the bundle manager or theme assets used by
        # the legacy OEM menus. Only explicit full profiles enter those menus.
        if [[ -n $root || -n $requested || $interactive == 1 || $tools == *,templates || $tools == *,tweaks ||
                        $tools == core,desktop || $tools == core,themes ]]; then
                noninteractive=1
        fi
        if [[ -n $tools ]]; then printf 'RTD %s: %s (%s, %s)\n' "$mode" "$live" "$profile" "$handoff"; fi
        if selected workstation; then printf 'Workstation: %s/opt/rtd-virtualization-workstation\n' "$root"; fi
        if (( plan )); then
                if [[ -n $guest_user ]]; then
                        printf 'Guest account: %s (group: %s, create if missing: %s)\n' "$guest_user" "${guest_group:-unchanged}" "$create_user"
                fi

                if [[ $handoff == template ]]; then
                        echo "OEM delivery: native new-user setup (deferred seal: $defer_seal)"
                fi

                if [[ -n $guest_session ]]; then
                        printf 'One graphical login: %s (wait for clone: %s)\n' "$guest_session" "$on_clone"
                fi

                if [[ $mode != rollback ]]; then
                        if selected core; then echo "RTD-Core-Admin-Tools $core_rev"; fi
                        if selected desktop; then echo "RTD-Desktop-Admin-Tools $desktop_rev"; fi
                        if selected themes; then echo "RTD-Themes $themes_rev"; fi
                        if selected tweaks; then echo "OEM usability: GNOME controls, dock and MOTD (no terminal styling)"; fi
                        if selected templates; then echo "$templates_repo main"; fi
                        if selected workstation; then echo "RTD-Virtualization-Workstation (main or upstream default)"; fi
                fi
                return 0
        fi
        if [[ -z $root && $EUID != 0 ]]; then
                if [[ ${RTD_SETUP_STREAM:-0} == 1 ]] && ! { : </dev/tty; } 2>/dev/null && command -v pkexec >/dev/null; then
                        # Polkit starts in a different directory and clears the environment.
                        if [[ -n $sources ]]; then original+=(--source-dir "$sources"); fi
                        pkexec /bin/bash "$script" "${original[@]}" || return $?
                else
                        RTD_REFRESH_PARENT=1 sudo --preserve-env=RTD_REFRESH_PARENT,DISPLAY,WAYLAND_DISPLAY,XAUTHORITY,XDG_RUNTIME_DIR,DBUS_SESSION_BUS_ADDRESS,XDG_CURRENT_DESKTOP,DESKTOP_SESSION,XDG_SESSION_TYPE,SSH_CONNECTION,SSH_TTY,RTD_BOOTSTRAP_NO_GUI,RTD_SETUP_STREAM,_GIT_PROFILE -H bash "$script" "${original[@]}" || return $?
                fi
                refresh_desktop
                return 0
        fi
        if [[ -z $root && -z ${HOME:-} ]]; then export HOME=/root; fi
        if (( noninteractive )); then export RTD_NONINTERACTIVE=1 DEBIAN_FRONTEND=noninteractive; fi
        export GIT_TERMINAL_PROMPT=0
        # Plan, selection, and the unprivileged GUI never own the target lock.
        if ! command -v flock >/dev/null && ! command -v python3 >/dev/null; then
                # A minimal live system needs Python for the deployment engine anyway.
                if [[ -n $root ]]; then echo "RTD Setup requires Python 3 on the test host." >&2; return 1; fi
                dependencies || return 1
        fi
        mkdir -p "$state"
        if [[ -L $state/setup.lock || -L $state/deploy.lock ]]; then
                echo "Refusing a redirected installation lock in $state." >&2
                return 1
        fi
        guard_setup 9>>"$state/setup.lock"
}

run_selected_setup() {
        # Run the plan selected by the user or unattended options.
        mkdir -p "$root/var/log/rtd" "$root/opt"
        if [[ -z $root ]]; then
                exec > >(tee -a /var/log/rtd/setup.log) 2>&1
        fi
        if [[ $mode == rollback ]]; then
                local engine=$live/core/rtd_install.py
                [[ -f $engine ]] || engine=$root/opt/.rtd-pending/tree/core/rtd_install.py
                python3 -I "$engine" --root "${root:-/}" --rollback || return $?
                refresh_desktop
                return
        fi

        if selected core; then steps+=("Download Core Admin"); fi
        if selected desktop; then steps+=("Download Desktop Admin"); fi
        if selected themes; then steps+=("Download Theme Studio Plus! and themes"); fi
        if selected templates; then steps+=("Download document templates"); fi
        if selected workstation; then steps+=("Download Virtualization Workstation"); fi
        if [[ -n $tools ]]; then steps+=("Prepare selected components, install and register RTD tools" "Verify installation"); fi
        if selected workstation; then steps+=("Install and verify Workstation"); fi
        if [[ $handoff != tools-only ]]; then steps+=("Configure $handoff handoff"); fi
        trap cleanup_install EXIT
        if (( gui && (interactive || ! noninteractive) )) && [[ $profile != headless || $interactive == 1 ]]; then
                show_gui=1
                if command -v zenity >/dev/null && command -v curl >/dev/null; then
                        start_splash || { stop_splash; show_gui=0; }
                else
                        defer_splash=1
                fi
        fi
        if (( interactive )) && [[ ${RTD_SETUP_STREAM:-0} == 1 || ( -n ${PKEXEC_UID:-} && ! -t 0 ) ]]; then
                (IFS='|'; printf 'RTD_STEPS:%s\n' "${steps[*]}")
        fi
        printf 'RTD_STEP:admin:done\n'
        run_step prepare_target
        printf 'RTD_STEP:deps:done\n'
        if (( defer_splash )); then
                start_splash || { stop_splash; show_gui=0; }
        fi
        if selected core; then run_step checkout core RTD-Core-Admin-Tools "$core_rev"; fi
        if selected desktop; then run_step checkout desktop RTD-Desktop-Admin-Tools "$desktop_rev"; fi
        if selected themes; then run_step checkout themes RTD-Themes "$themes_rev"; fi
        if selected templates; then run_step checkout templates "$templates_repo" main; fi
        if selected workstation; then run_step checkout workstation RTD-Virtualization-Workstation main; fi
        printf 'RTD_STEP:clone:done\n'
        if [[ -n $tools ]]; then
                if [[ $mode == repair ]]; then flags+=(--repair); fi
                flags+=(--components "$tools")
                run_step python3 -I "$stage/core/core/rtd_install.py" --root "${root:-/}" --profile "$profile" \
                        --stage "$stage" --installer "$stage/rtd-me.sh.cmd" "${flags[@]}"
                run_step verify_install
        fi
        if selected workstation; then
                run_step install_workstation
        fi
        printf 'RTD_STEP:stage2:start\n'
        if [[ -z $root && -n $tools ]]; then
                rm -f -- "$state/components-ready"
                if [[ $handoff != tools-only ]]; then
                        run_step bash "$live/rtd-me.sh.cmd" --prepare-guest "$profile" "$handoff" "${guest_options[@]}"
                elif (( ! noninteractive )) && [[ -t 0 ]]; then
                        if (( show_gui )); then stop_splash; else unset DISPLAY WAYLAND_DISPLAY; fi
                        RTD_PROFILE=$profile bash "$live/core/rtd-oem-linux-config.sh"
                fi
                mkdir -p "$state"
                printf '%s\n' "$profile" > "$state/components-ready"
        fi
        refresh_desktop
        printf 'RTD_STEP:complete:done\n'
        progress "${#steps[@]}"
}

prepare_target() {
        # Prepare the destination for the selected installation.
        if [[ -z $root ]]; then dependencies || return 1; fi
        if [[ -z $stage ]]; then stage=$(mktemp -d "$root/opt/.rtd-fetch.XXXXXXXX") || return 1; fi
        cp -- "$script" "$stage/rtd-me.sh.cmd"
}

if [[ ${1:-} == --help || ${1:-} == -h ]]; then usage; exit 0; fi
if [[ $OSTYPE == darwin* ]]; then
        set -e
        base="https://raw.githubusercontent.com/$owner/RTD-Desktop-Admin-Tools/$desktop_rev"
        worker=$(mktemp)
        trap 'rm -f -- "$worker"' EXIT
        curl -fsSL "$base/core/rtd-oem-macos-config.sh" -o "$worker"
        # The native macOS worker already uses unattended defaults.
        if [[ ${1:-} == --auto ]]; then shift; fi
        RTD_MACOS_SETUP_RAW_URL="$base" bash "$worker" "$@"
        exit $?
fi
if [[ $OSTYPE != linux* || ${BASH_VERSINFO[0]} -lt 4 || ( ${BASH_VERSINFO[0]} == 4 && ${BASH_VERSINFO[1]} -lt 4 ) ]]; then
        echo "RTD Linux requires Bash 4.4 or newer." >&2
        exit 1
fi
# Use only the library shipped beside this installed copy. Run these actions
# outside the installer lock: the picker can later request additional components.
installed_action() {
        local BASE_DIR CORE_DIR CONFIG_DIR TEMPLATE_WORKFLOW_CONFIG
        local TLA_LOWERCASE=rtd TEMPLATE_AUTOFINALIZE_MARKER=/var/lib/rtd/template-autofinalize
        BASE_DIR=$(dirname "$(readlink -f -- "${BASH_SOURCE[0]}")")
        CORE_DIR=$BASE_DIR/core
        CONFIG_DIR=$BASE_DIR/config
        TEMPLATE_WORKFLOW_CONFIG=$CONFIG_DIR/vm-template-workflow.json
        local _OEM_DIR=$BASE_DIR _LOGFILE=/var/log/rtd/setup.log
        source "$CORE_DIR/_rtd_library" "" || return 1
        library::is_ready || return 1

        case $1 in
                --login-user) rtd_login::configure_xhost "$HOME/.bashrc" repair ;;
                --enable-xhost) rtd_login::configure_xhost "$HOME/.bashrc" enable ;;
                --login-system) rtd_login::system_greeting "${2:-}" ;;
                --first-desktop) oem::guest_wallpaper ;;
                --guest-boot) rtd_login::guest_boot "${@:2}" ;;
                --guest-cleanup) rtd_login::guest_cleanup "${@:2}" ;;
                --guest-session) rtd_login::guest_session "${@:2}" ;;
                --finish-server-template) rtd_oem_enable::server_template finish ;;
                --seal-guest)
                        (( EUID == 0 )) || return 1
                        exec /bin/bash "$CORE_DIR/rtd-oem-linux-config.sh" --run-finalization
                ;;
                --prepare-guest)
                        (( EUID == 0 )) || return 1

                        case "${2:-}:${3:-}" in
                                headless:oem|headless:server-template|desktop:oem|desktop:template|desktop:workstation|vdi:oem|vdi:template|vdi:workstation) ;;
                                *) usage >&2; return 2 ;;
                        esac

                        local -a options=("${4:-}" "${5:-}" "${6:-0}" "${7:-}" "${8:-0}" "${9:-0}")
                        validate_guest_options "$2" "$3" "${options[@]}" || { usage >&2; return 2; }
                        export RTD_NONINTERACTIVE=1 DEBIAN_FRONTEND=noninteractive
                        _CONFIG_DIR=$CONFIG_DIR
                        mkdir -p "$CONFIG_DIR" "$_LOG_DIR" || return 1
                        _LOGFILE=$_LOG_DIR/setup.log
                        oem::minimum_software || { write_error "Base CLI installation failed; check $_LOGFILE and the guest repositories."; return 1; }

                        if [[ $2 != headless ]]; then
                                software::ensure_capability gtk3-python settings-client || return 1
                                [[ -r $BASE_DIR/wallpaper/Wayland.jpg && -r $BASE_DIR/wallpaper/Wayland-dark.jpg ]] || {
                                        write_error "Missing Desktop wallpaper pair. Repair the Desktop component."
                                        return 1
                                }
                        fi

                        # A delivery image must never autologin as its temporary builder.
                        rtd_oem_enable::run "$2" "$3" "${4:-}" "${9:-0}" || return 1
                        if [[ $3 != template && -n ${4:-} ]]; then
                                rtd_login::stage_guest "${options[@]:0:5}" || return 1
                        fi
                ;;
                --first-login-oem)
                        (( EUID != 0 )) || return 1
                        oem::guest_wallpaper || write_warning "Could not apply the RTD wallpaper."
                        exec sudo -n --preserve-env=DISPLAY,DBUS_SESSION_BUS_ADDRESS,XAUTHORITY,XDG_RUNTIME_DIR,WAYLAND_DISPLAY \
                                -H /bin/bash "$CORE_DIR/rtd-oem-linux-config.sh" --oem-login
                ;;
                --first-login-workstation|--first-login-bundle-manager)
                        (( EUID == 0 )) || return 1
                        export RTD_FIRST_LOGIN=1
                        oem::guest_software || return 1

                        if [[ $1 == --first-login-workstation ]]; then
                                exec /bin/bash "$BASE_DIR/modules/oem-bundle-manager.mod/rtd-oem-bundle-manager"
                        fi

                        exec /bin/bash "$CORE_DIR/rtd-oem-linux-config.sh" "$1"
                ;;
        esac
}

case ${1:-} in
        --login-user|--enable-xhost|--login-system|--prepare-guest|--finish-server-template|--seal-guest|--first-desktop|--guest-boot|--guest-cleanup|--guest-session|--first-login-oem|--first-login-workstation|--first-login-bundle-manager)
                installed_action "$@"
                exit $?
        ;;
esac

set -eo pipefail
linux_install "$@"
exit $?

: <<'RTD_BATCH_SECTION'
:CMDSCRIPT
:: Workstation already installed the guest agent and will seal only after
:: user jobs. Run Core directly, never the interactive splash or its timer.
@if /i "%~1"=="--auto" goto RTD_UNATTENDED
@title			-	RTD System System Management Bootstrap Script      -
::
::
::					Windows CMD Shell Script Section
::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
:: Variables and Assignments
:: Passed From CONSOLE!
::		%0 		-> %Scriptname%
:: 		Common TS
::		%DEBUG% 	-> 1 value to turn on tracing
::		%ECHO% 		-> On Value to turn on echo
::		%RET% 		-> Argument Passing Value
::
:: 	Please list command files to be run here in the following format:
::
:: 	:TITLE
:: 	Description of the purpose of called command file.
:: 	call <path>\command.cmd or command...
::
::
:: The preferred method of coding NT Shell well is per the Tim Hill Windows NT Shell Scripting book, ISBN: 1-57878-047-7
:: This is to ensure a secure and controlled way to execute components in the script. This may be an old way
:: but it is reliable and it works in all versions of Windows starting with Windows NT. However, newer more powerful
:: scripting languages are available. These should be used where appropriate in the stage 2 of this process.
:: This bootstrap script is intended for compatibility and this section therefore focuses on Windows CMD as this
:: works in all earlier 32 and 64 bit versions of Windows.
::
:: Example 1
::
:: for %%d in (%_dependencies%) do (call :VfyPath %%d)
::	if not {%RET%}=={0} (set _ERRMSG="An unrecoverable error has occured..." & call :DispErr !
::			) else (
::			goto MAIN)
:: endlocal & goto eof
::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::


:INIT
	:::::::::::::::::::::::::::::::::::::::::::::::::::
	::	Script startup components; tasks that always
	::	need to be done when the initializes.
	::
        @echo off
	echo Welcome to %COMSPEC%
	echo This is a windows script!
	setlocal &  pushd %~dp0
	:: %debug%

:SETINGS
	::::::::::::::::::::::::::::::::::::::::::::::::::::::
	::  ***             Settings               ***      ::
	::::::::::::::::::::::::::::::::::::::::::::::::::::::
	::

	:: gather some info... (BETA)
	setlocal EnableDelayedExpansion
	set "ScriptName=%~nx0"
	set "ScriptPath=%~dp0"
	set "_tla=%ScriptName:~0,3%"
	set "lowercase=abcdefghijklmnopqrstuvwxyz"
	set "uppercase=ABCDEFGHIJKLMNOPQRSTUVWXYZ"
	set "Result="
	for /L %%i in (0,1,2) do (
		set "char=!_tla:~%%i,1!"
		for /L %%j in (0,1,25) do (
			if "!char!"=="!lowercase:~%%j,1!" set "char=!uppercase:~%%j,1!"
		)
		set "Result=!Result!!char!"
	)
	set _TLA=%Result%
	set _TLA=RTD
	set TEMP=C:\%_TLA%\temp
	set LOG_DIR=C:\%_TLA%\log
	set CACHE_DIR=C:\%_TLA%\cache
	set CORE_DIR=C:\%_TLA%\core
	set _STAGE2LOC=https://raw.githubusercontent.com/vonschutter/RTD-Desktop-Admin-Tools/main/core/
	set _STAGE2FILE=rtd-oem-windows-setup-splash.ps1
	md %TEMP%
	md %LOG_DIR%
        md %CACHE_DIR%
	md %CORE_DIR%

	@title "Stage 2 file is located at: %_STAGE2LOC%\%_STAGE2FILE%"

        set >>%LOG_DIR%\%_TLA%.log
        ver >>%LOG_DIR%\%_TLA%.log
    
:GetInterestingThigsToDoOnThisSystem
	:: Given that Microsoft Windows has been detected and the CMD shell portion of this script is executed,
	:: the second stage script must be downloaded from an online location. Depending on the version of windows
	:: there are different methods available to get and run remote files. All versions of windows do not necessarily
	:: support power-shell scripting. Therefore the base of this activity is coded in simple command CMD.EXE shell scripting
	::
	:: Table of evaluating version of windows and calling the appropriate action given the version of windows found.
	:: In this case it is easier to manage a straight table than a for loop or array:

	:: DOS Based versions of Windows:
	:: ver | find "4.0" > nul && goto CMD1 	rem Windows 95
	:: ver | find "4.10" > nul && goto CMD1 rem Windows 98
	:: ver | find "4.90" > nul && goto CMD1	rem Windows ME

	:: Windows 32 and 64 Bit versions:
	ver | find "NT 4.0" > nul && call :CMD1 Windows NT 4.0
	ver | find "5.0" > nul && call :CMD1 Windows 2000
	ver | find "5.1" > nul && call :CMD1 Windows XP
	ver | find "5.2" > nul && call :CMD1 Windows XP 64 Bit
	ver | find "6.0" > nul && call :DispErr Vista is not supported!!!
	ver | find "6.1" > nul && call :PS1 Windows 7
	ver | find "6.2" > nul && call :PS2 Windows 8
	ver | find "6.3" > nul && call :PS2 Windows 8
	ver | find "6.3" > nul && call :PS2 Windows 8
	ver | find "10.0" > nul && call :PS2 Windows 10 or newer

	:: Windows Server OS Versions:
	ver | find "NT 6.2" > nul && call :PS2 Windows Server 2012
	ver | find "NT 6.3" > nul && call :PS2 Windows Server 2012 R2
	ver | find "NT 10.0" > nul && call :PS2 Windows Server 2016 and up...

	goto end


:PS1
	:: Procedure to get the second stage in Windows 7. Windows 7, by default has a different version of
	:: PowerShell installed. Therefore a slightly different syntax must be used.
	:: get stage 2 and run it...
	@title Found %* >>%LOG_DIR%\rtd.log
	echo Please wait...
	if exist A:\autounattend.xml copy /y A:\*.* %CORE_DIR%\
	if exist %CORE_DIR%\%_STAGE2FILE% (
		echo File found locally...
		powershell -ExecutionPolicy UnRestricted -File %CORE_DIR%\%_STAGE2FILE% -AutoStart
		) else (
		echo Fetching %_STAGE2FILE% from the internet...
		powershell -Command "$stage2Url='%_STAGE2LOC%/%_STAGE2FILE%?rtd_cache_bust=' + [DateTime]::UtcNow.Ticks; (New-Object Net.WebClient).DownloadFile($stage2Url, '%CACHE_DIR%\%_STAGE2FILE%')"
		powershell -ExecutionPolicy UnRestricted -File %CACHE_DIR%\%_STAGE2FILE% -AutoStart
	)

	if exist %CORE_DIR%\_Chris-Titus-Post-Windows-Install-App.ps1 (
		@title "CMD: _Chris-Titus-Post-Windows-Install-App.ps1 File found locally..."
		powershell -ExecutionPolicy UnRestricted -File %CORE_DIR%\_Chris-Titus-Post-Windows-Install-App.ps1
		) else (
		@title "CMD: Fetching _Chris-Titus-Post-Windows-Install-App.ps1 from the internet..."
		powershell -Command "iwr -useb https://raw.githubusercontent.com/ChrisTitusTech/winutil/main/winutil.ps1 | iex"
	)
	goto end


:PS2
	:: Procedure to get the second stage configuration script in all version of windows after 7.
	:: These version of windows have a more modern version of PowerShell.
	:: get stage 2 and run it...
	echo Found %*
	if exist A:\autounattend.xml copy /y A:\*.* %CORE_DIR%\
	if exist %CORE_DIR%\%_STAGE2FILE% (
		@title "CMD: %_STAGE2FILE% File found locally..."
		powershell -ExecutionPolicy UnRestricted -File %CORE_DIR%\%_STAGE2FILE% -AutoStart
		) else (
		@title "CMD: Fetching %_STAGE2FILE% from the internet..."
		powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $stage2Url='%_STAGE2LOC%/%_STAGE2FILE%?rtd_cache_bust=' + [DateTime]::UtcNow.Ticks; Invoke-WebRequest -Uri $stage2Url -Headers @{'Cache-Control'='no-cache, no-store';'Pragma'='no-cache'} -OutFile '%CACHE_DIR%\%_STAGE2FILE%'"
		powershell -ExecutionPolicy UnRestricted -File %CACHE_DIR%\%_STAGE2FILE% -AutoStart
	)

	goto end

:CMD1
	:: Pre windows 7 instruction go here (except vista)...
	:: Windows NT, XP, and 2000 etc. do not have powershell and must find a different way to
	:: fetch a script over the internet and execute it.

	echo Detected %* ...
	echo executing PRE Windows 7 instructions...
	:: Assuming wget is in the path...
	wget -O %TEMP%\%_STAGE2FILE% %_STAGE2LOC%/%_STAGE2FILE%
	powershell -ExecutionPolicy UnRestricted -File %TEMP%\%_STAGE2FILE%

	goto end
endlocal

::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::                                          ::::::::::::::::::::::
::::::::::::::            ERROR handling Below          ::::::::::::::::::::::
::::::::::::::                                          ::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::



:DispErr
	set _ERRMSG=%*
	@title %0 -- !!%_ERRMSG%!!
	echo :::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
	echo :::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
	echo ::                            Message                                          ::
	echo :::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
	echo.
	echo.
	echo        %_ERRMSG%
	echo        Presently I know what to do for Linux, and Windows 7 and beyond...
	echo.
	echo ::                                                                             ::
	echo :::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
	echo :::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
	pause
goto end

:RTD_UNATTENDED
@echo off
setlocal
set "worker=%SystemDrive%\RTD\core\rtd-oem-windows-setup.ps1"
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Administrator required' }; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; New-Item -ItemType Directory -Force (Split-Path $env:worker) | Out-Null; Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/vonschutter/RTD-Core-Admin-Tools/main/core/rtd-oem-windows-setup.ps1' -OutFile $env:worker; if (!(Get-Item $env:worker).Length) { throw 'Empty RTD worker' }"
if errorlevel 1 exit /b 1
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File "%worker%" -Preset Minimal -SkipGuestTools -SkipSysprep
exit /b %errorlevel%

:end
RTD_BATCH_SECTION
