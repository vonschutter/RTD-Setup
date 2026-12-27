#!/usr/bin/env bash
#				-	RTD System System Managment Bootstrap Script      -
#
#::::::::::::::::::::::::::::::::::::::::::::: HEADER DO NOT REMOVE :::::::::::::::::::::::::::::::::::::::::::::::::::::
:<<"::CMDLITERAL"
cls
@ECHO OFF
GOTO :CMDSCRIPT
::CMDLITERAL
#::::::::::::::::::::::::::::::::::::::::::::: HEADER DO NOT REMOVE :::::::::::::::::::::::::::::::::::::::::::::::::::::
#::
#:: 						Shell Script Section
#::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:: Author(s):	SLS, KLS, NB.  Buffalo Center, IA & Avarua, Cook Islands
# Keep core_rev= for existing self-updaters that check this marker before launching Setup.
# All components follow main. The install receipt records the commits actually installed.
# Linux: Bash 4.4+. Keep the Darwin bootstrap compatible with Bash 3.
core_rev=main
desktop_rev=main
themes_rev=main
owner=${_GIT_PROFILE:-vonschutter}

usage() {
    cat <<'HELP'
Usage: bash rtd-me.sh.cmd [--profile auto|headless|desktop|vdi] [--noninteractive]
       [--handoff tools-only|oem|template] [--update|--repair|--rollback] [--plan]
       [--source-dir DIRECTORY] [--root DIRECTORY]
Auto preserves a recorded profile or detects installed desktop sessions.
--root builds an isolated filesystem tree without package or OEM changes.
--source-dir uses local RTD-* Git repositories instead of GitHub.
HELP
}

# A presentation-only observer: closing the window must not interrupt Git,
# package installation, or the activation transaction.
viewer_pid=
viewer_theme=
viewer_markup=0
stage=
desktop_session() {
    [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} && -z ${SSH_CONNECTION:-}${SSH_TTY:-} ]] &&
        [[ -n ${XDG_CURRENT_DESKTOP:-}${DESKTOP_SESSION:-} ||
           ${XDG_SESSION_TYPE:-} == x11 || ${XDG_SESSION_TYPE:-} == wayland ]]
}

prepare_theme() {
    local gtk=$1 asset=docs/images/runtime-data.png image
    local checksum=cb30f3fc40427a12362bd4975b5167c89bff24e353ff183b96c685936fccc153
    viewer_theme=$(mktemp -d /tmp/rtd-setup-ui.XXXXXXXX) || return 1
    image=$viewer_theme/logo.png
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
        chmod 644 "$image" "$viewer_theme/$gtk/gtk.css"
}

stop_splash() {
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

start_splash() {
    local version
    local -a desktop=() theme=()
    command -v zenity >/dev/null || return 1
    if (( EUID == 0 )) && [[ ${SUDO_UID:-0} != 0 ]]; then
        [[ $SUDO_UID =~ ^[0-9]+$ && ${SUDO_GID:-} =~ ^[0-9]+$ ]] || return 1
        command -v setpriv >/dev/null || return 1
        desktop=(setpriv --reuid="$SUDO_UID" --regid="$SUDO_GID" --init-groups --reset-env
            env "XDG_RUNTIME_DIR=/run/user/$SUDO_UID" "LANG=${LANG:-C.UTF-8}"
            ${DISPLAY+"DISPLAY=$DISPLAY"} ${WAYLAND_DISPLAY+"WAYLAND_DISPLAY=$WAYLAND_DISPLAY"}
            ${XAUTHORITY+"XAUTHORITY=$XAUTHORITY"} ${DBUS_SESSION_BUS_ADDRESS+"DBUS_SESSION_BUS_ADDRESS=$DBUS_SESSION_BUS_ADDRESS"})
    fi
    version=$(timeout 3 "${desktop[@]}" zenity --version </dev/null 2>/dev/null) || return 1
    [[ $version == 3.* || $version == 4.* ]] || return 1
    if [[ $version == 4.* ]]; then viewer_markup=1; fi
    if prepare_theme "gtk-${version%%.*}.0"; then
        theme=(env "XDG_CONFIG_HOME=$viewer_theme")
    fi
    exec {viewer_fd}> >(exec "${desktop[@]}" "${theme[@]}" zenity --progress \
        --title="RTD Power Tools · Setup" --width=440 --no-cancel --auto-close \
        --percentage=0 --text="Preparing installation…" >/dev/null 2>&1)
    viewer_pid=$!
    sleep 0.15
    kill -0 "$viewer_pid" 2>/dev/null
}

progress() {
    local index=$1 total=${#steps[@]} i line mark checklist="" percent heading
    percent=$((100 * index / total))
    line="${steps[index]:-Installation complete}"
    printf '[%3d%%] %s\n' "$percent" "$line"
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
    local rc=$?
    stop_splash
    if [[ -n $stage ]]; then rm -rf -- "$stage"; fi
    if (( rc )); then printf 'RTD installation failed (exit %s).\n' "$rc" >&2; fi
}

checkout() {
    local component=$1 repo=$2 branch=$3 url directory revision
    directory=$stage/$component
    url="https://github.com/$owner/$repo.git"
    if [[ -n $sources ]]; then url="$sources/$repo"; fi
    printf 'Fetching %s (%s)\n' "$repo" "$branch"
    git clone --quiet --depth 1 --no-local --single-branch --no-tags --branch "$branch" -- "$url" "$directory"
    # --branch also accepts tags. Require the actual remote branch, even for local mirrors.
    revision=$(git -C "$directory" rev-parse --verify "refs/remotes/origin/$branch^{commit}")
    [[ $(git -C "$directory" rev-parse HEAD) == "$revision" ]] || { echo "Branch mismatch: $repo" >&2; return 1; }
    printf '%s: %s\n' "$repo" "$revision"
}

# Check capabilities, not just package names. Theme extraction accepts
# bsdtar or GnomeAutoar; neither is implied by installing the desktop itself.
theme_reader_ready() {
    command -v bsdtar >/dev/null && bsdtar --version >/dev/null 2>&1 ||
        python3 -I -c 'import gi; gi.require_version("GnomeAutoar", "0.1"); from gi.repository import GnomeAutoar' >/dev/null 2>&1
}

theme_gtk_ready() {
    python3 -I -c 'import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk, GdkPixbuf' >/dev/null 2>&1
}

theme_dependencies() {
    local package
    local -a readers bindings
    if command -v apt-get >/dev/null; then
        readers=(libarchive-tools gir1.2-gnomeautoar-0.1)
        bindings=(python3-gi gir1.2-gtk-3.0)
    elif command -v zypper >/dev/null; then
        readers=(bsdtar typelib-1_0-GnomeAutoar-0_1)
        bindings=(python3-gobject-Gdk typelib-1_0-Gtk-3_0)
    else
        readers=(bsdtar gnome-autoar)
        bindings=(python3-gobject gtk3)
    fi
    if ! theme_gtk_ready; then
        install_packages "${bindings[@]}" || return 1
        theme_gtk_ready || { echo "Check the system Python GTK 3 bindings: ${bindings[*]}" >&2; return 1; }
    fi
    theme_reader_ready && return 0
    for package in "${readers[@]}"; do
        printf 'Preparing the RTD Plus! archive reader: %s\n' "$package"
        install_packages "$package" || continue
        theme_reader_ready && return 0
    done
    printf 'Check enabled repositories for %s and retry RTD Setup.\n' "${readers[*]}" >&2
    return 1
}

dependencies() {
    local pkg missing=()
    for pkg in git python3 curl; do
        command -v "$pkg" >/dev/null || missing+=("$pkg")
    done
    [[ -s /etc/ssl/certs/ca-certificates.crt || -s /etc/pki/tls/certs/ca-bundle.crt || -s /etc/ssl/ca-bundle.pem ]] || missing+=(ca-certificates)
    if [[ $handoff != tools-only ]]; then
        command -v sudo >/dev/null || missing+=(sudo)
    fi
    if [[ $profile != headless && $handoff != tools-only ]]; then
        command -v xterm >/dev/null || missing+=(xterm)
    fi
    if (( ! noninteractive )) && [[ $profile == headless ]]; then
        command -v dialog >/dev/null || missing+=(dialog)
    fi
    if (( ${#missing[@]} )); then install_packages "${missing[@]}"; fi
    if [[ $profile != headless ]]; then theme_dependencies || return 1; fi
    if (( show_gui )) && ! command -v zenity >/dev/null; then
        install_packages zenity || printf 'Zenity unavailable; continuing in the terminal.\n' >&2
    fi
}

install_packages() {
    local -x DEBIAN_FRONTEND=noninteractive
    if command -v apt-get >/dev/null; then
        # Debian netinst may still list the installation CD. Use the existing
        # installer indexes first; refresh only when resolution actually fails.
        apt-get install -y --no-remove --no-install-recommends "$@" ||
            { apt-get update && apt-get install -y --no-remove --no-install-recommends "$@"; }
    elif command -v dnf >/dev/null; then dnf install -y "$@"
    elif command -v yum >/dev/null; then yum install -y "$@"
    elif command -v zypper >/dev/null; then zypper --non-interactive install -y "$@"
    else echo "Install the following prerequisites: $*" >&2; return 1
    fi
}

linux_install() {
    local root="" sources="" profile=auto handoff=tools-only mode=install noninteractive=0 plan=0
    local script live state arg show_gui=0 defer_splash=0
    local -a steps=("Check system requirements" "Download Core administration tools")
    local -a original=("$@") flags=()
    script=$(readlink -f -- "$0")
    while (( $# )); do
        arg=$1; shift
        case $arg in
            --profile) profile=${1:?missing profile}; shift ;;
            --root) root=$(realpath -m -- "${1:?missing target}"); shift
                [[ $root != / ]] || { echo 'Do not use --root for a live installation.' >&2; return 2; } ;;
            --source-dir) sources=$(realpath -e -- "${1:?missing directory}"); shift ;;
            --noninteractive) noninteractive=1 ;;
            --handoff) handoff=${1:?missing handoff}; shift; noninteractive=1 ;;
            --update|--repair|--rollback)
                [[ $mode == install ]] || { usage; return 2; }
                mode=${arg#--}; noninteractive=1 ;;
            --plan) plan=1 ;;
            *) usage >&2; return 2 ;;
        esac
    done
    live=$root/opt/rtd
    state=$root/var/lib/rtd
    if [[ $profile == auto ]]; then
        if [[ -s $live/.rtd-profile ]]; then
            profile=$(<"$live/.rtd-profile")
        elif { [[ -z $root ]] && desktop_session; } ||
             compgen -G "$root/usr/share/wayland-sessions/*.desktop" >/dev/null ||
             compgen -G "$root/usr/share/xsessions/*.desktop" >/dev/null; then
            profile=desktop
        else profile=headless
        fi
    fi
    case $profile in headless|desktop|vdi) ;; *) usage >&2; return 2 ;; esac
    case $handoff in tools-only|oem|template) ;; *) usage >&2; return 2 ;; esac
    if [[ $handoff != tools-only && ( $mode != install || -n $root ) ]]; then usage >&2; return 2; fi
    if [[ $profile == headless && $handoff == template ]]; then echo "Use the OEM server handoff for headless builds" >&2; return 2; fi
    if [[ -n $root ]]; then noninteractive=1; fi
    printf 'RTD %s: %s (%s, %s)\n' "$mode" "$live" "$profile" "$handoff"
    if (( plan )); then
        if [[ $mode != rollback ]]; then
            echo "RTD-Core-Admin-Tools $core_rev"
            if [[ $profile != headless ]]; then
                echo "RTD-Desktop-Admin-Tools $desktop_rev"
                echo "RTD-Themes $themes_rev"
            fi
        fi
        return 0
    fi
    if [[ -z $root && $EUID != 0 ]]; then
        sudo --preserve-env=DISPLAY,WAYLAND_DISPLAY,XAUTHORITY,XDG_RUNTIME_DIR,DBUS_SESSION_BUS_ADDRESS,XDG_CURRENT_DESKTOP,DESKTOP_SESSION,XDG_SESSION_TYPE,SSH_CONNECTION,SSH_TTY,RTD_BOOTSTRAP_NO_GUI,_GIT_PROFILE -H bash "$script" "${original[@]}" || return $?
        # GNOME stores its app grid in the user's session, never in root's.
        # Other accounts and unattended desktop installs get the login hook.
        if [[ $mode != rollback && $profile != headless && -f $live/core/rtd-app-folder.py ]] && desktop_session; then
            python3 -I "$live/core/rtd-app-folder.py" || printf 'RTD folder setup deferred until login.\n' >&2
        fi
        return 0
    fi
    if [[ -z $root && -z ${HOME:-} ]]; then export HOME=/root; fi
    if (( noninteractive )); then export RTD_NONINTERACTIVE=1 DEBIAN_FRONTEND=noninteractive; fi
    export GIT_TERMINAL_PROMPT=0
    mkdir -p "$root/var/log/rtd" "$root/opt"
    if [[ -z $root ]]; then
        exec > >(tee -a /var/log/rtd/setup.log) 2>&1
    fi
    if [[ $mode == rollback ]]; then
        local engine=$live/core/rtd_install.py
        [[ -f $engine ]] || engine=$root/opt/.rtd-pending/tree/core/rtd_install.py
        python3 -I "$engine" --root "${root:-/}" --rollback
        return
    fi
    if [[ $profile != headless ]]; then
        steps+=("Download desktop applications" "Download themes and wallpapers")
    fi
    steps+=("Install and register tools" "Verify installation")
    trap cleanup_install EXIT
    if (( ! noninteractive )) && [[ $profile != headless && ${RTD_BOOTSTRAP_NO_GUI:-0} != 1 ]] && desktop_session; then
        show_gui=1
        if command -v zenity >/dev/null && command -v curl >/dev/null; then
            start_splash || { stop_splash; show_gui=0; }
        else
            defer_splash=1
        fi
    fi
    progress 0
    printf 'RTD_STEP:admin:done\n'
    if [[ -z $root ]]; then dependencies; fi
    printf 'RTD_STEP:deps:done\n'
    if (( defer_splash )); then
        start_splash || { stop_splash; show_gui=0; }
    fi
    stage=$(mktemp -d "$root/opt/.rtd-fetch.XXXXXXXX")
    progress 1
    checkout core RTD-Core-Admin-Tools "$core_rev"
    if [[ $profile != headless ]]; then
        progress 2
        checkout desktop RTD-Desktop-Admin-Tools "$desktop_rev"
        progress 3
        checkout themes RTD-Themes "$themes_rev"
    fi
    printf 'RTD_STEP:clone:done\n'
    progress "$((${#steps[@]} - 2))"
    cp -- "$script" "$stage/rtd-me.sh.cmd"
    if [[ $mode == repair ]]; then flags+=(--repair); fi
    local -a install=(python3 -I "$stage/core/core/rtd_install.py" --root "${root:-/}" --profile "$profile"
        --stage "$stage" --installer "$stage/rtd-me.sh.cmd" "${flags[@]}")
    "${install[@]}"
    progress "$((${#steps[@]} - 1))"
    if [[ ! -s $live/.rtd-install.json || $(<"$live/.rtd-profile") != "$profile" ||
          ! -x $root/usr/local/bin/rtd-self-update ]]; then
        printf 'RTD registration verification failed: %s\n' "$live" >&2
        return 1
    fi
    # Release the progress window before the interactive OEM menus take over.
    if (( show_gui )); then
        progress "${#steps[@]}"
        stop_splash
    fi
    printf 'RTD_STEP:stage2:start\n'
    if [[ -z $root ]]; then
        rm -f -- "$state/components-ready"
        if [[ $handoff != tools-only ]]; then
            bash "$live/core/rtd-oem-enable-config.sh" "$profile" "$handoff"
        elif (( ! noninteractive )) && [[ -t 0 ]]; then
            if (( ! show_gui )); then unset DISPLAY WAYLAND_DISPLAY; fi
            RTD_PROFILE=$profile bash "$live/core/rtd-oem-linux-config.sh"
        fi
        mkdir -p "$state"
        printf '%s\n' "$profile" > "$state/components-ready"
    fi
    printf 'RTD_STEP:complete:done\n'
    if (( ! show_gui )); then progress "${#steps[@]}"; fi
}

if [[ ${1:-} == --help || ${1:-} == -h ]]; then usage; exit 0; fi
if [[ $OSTYPE == darwin* ]]; then
    set -e
    base="https://raw.githubusercontent.com/$owner/RTD-Desktop-Admin-Tools/$desktop_rev"
    worker=$(mktemp)
    trap 'rm -f -- "$worker"' EXIT
    curl -fsSL "$base/core/rtd-oem-macos-config.sh" -o "$worker"
    RTD_MACOS_SETUP_RAW_URL="$base" bash "$worker" "$@"
    exit $?
fi
if [[ $OSTYPE != linux* || ${BASH_VERSINFO[0]} -lt 4 || ( ${BASH_VERSINFO[0]} == 4 && ${BASH_VERSINFO[1]} -lt 4 ) ]]; then
    echo "RTD Linux requires Bash 4.4 or newer." >&2
    exit 1
fi
set -eo pipefail
linux_install "$@"
exit $?

: <<'RTD_BATCH_SECTION'
:CMDSCRIPT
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

:end
RTD_BATCH_SECTION
