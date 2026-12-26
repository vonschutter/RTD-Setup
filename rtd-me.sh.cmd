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
# RTD release. The Setup checkout is intentionally only this installer and documentation.
# Linux: Bash 4.4+. Keep the Darwin bootstrap compatible with Bash 3.
core_rev=e6fec4679b66792b7b64a93f88adbd737629b1ab
desktop_rev=42e8ab651a35355b37205d78203a027a15d9e0f7
themes_rev=4652e8812447aa6e810df5e4f412f9899f9e0842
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

checkout() {
    local component=$1 repo=$2 pin=$3 url directory
    directory=$stage/$component
    url="https://github.com/$owner/$repo.git"
    if [[ -n $sources ]]; then url="$sources/$repo"; fi
    printf 'Fetching %s (%s)\n' "$repo" "$pin"
    git clone --quiet --depth 1 --no-local --no-checkout -- "$url" "$directory"
    if ! git -C "$directory" cat-file -e "$pin^{commit}" 2>/dev/null; then
        git -C "$directory" fetch --quiet --depth 1 origin "$pin"
    fi
    git -C "$directory" checkout --quiet --detach "$pin"
    [[ $(git -C "$directory" rev-parse HEAD) == "$pin" ]] || { echo "Revision mismatch: $repo" >&2; return 1; }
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
    (( ${#missing[@]} )) || return 0
    export DEBIAN_FRONTEND=noninteractive
    if command -v apt-get >/dev/null; then
        apt-get update
        apt-get install -y --no-install-recommends "${missing[@]}"
    elif command -v dnf >/dev/null; then dnf install -y "${missing[@]}"
    elif command -v yum >/dev/null; then yum install -y "${missing[@]}"
    elif command -v zypper >/dev/null; then zypper --non-interactive install -y "${missing[@]}"
    else echo "Install the following prerequisites: ${missing[*]}" >&2; return 1
    fi
}

linux_install() {
    local root="" sources="" profile=auto handoff=tools-only mode=install noninteractive=0 plan=0
    local script live state arg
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
        elif compgen -G "$root/usr/share/wayland-sessions/*.desktop" >/dev/null ||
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
        exec sudo --preserve-env=DISPLAY,WAYLAND_DISPLAY,XAUTHORITY,XDG_RUNTIME_DIR,DBUS_SESSION_BUS_ADDRESS,RTD_BOOTSTRAP_NO_GUI,_GIT_PROFILE -H bash "$script" "${original[@]}"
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
    printf 'RTD_STEP:admin:done\n'
    if [[ -z $root ]]; then dependencies; fi
    printf 'RTD_STEP:deps:done\n'
    stage=$(mktemp -d "$root/opt/.rtd-fetch.XXXXXXXX")
    trap 'rm -rf -- "$stage"' EXIT
    checkout core RTD-Core-Admin-Tools "$core_rev"
    if [[ $profile != headless ]]; then
        checkout desktop RTD-Desktop-Admin-Tools "$desktop_rev"
        checkout themes RTD-Themes "$themes_rev"
    fi
    printf 'RTD_STEP:clone:done\n'
    cp -- "$script" "$stage/rtd-me.sh.cmd"
    if [[ $mode == repair ]]; then flags+=(--repair); fi
    local -a install=(python3 -I "$stage/core/core/rtd_install.py" --root "${root:-/}" --profile "$profile"
        --stage "$stage" --installer "$stage/rtd-me.sh.cmd" "${flags[@]}")
    if [[ $profile != headless && $noninteractive == 0 && ${RTD_BOOTSTRAP_NO_GUI:-0} != 1 &&
          -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]] && python3 -c 'from gi.repository import Gtk' 2>/dev/null; then
        export RTD_BOOTSTRAP_BANNER_URL="file://$stage/core/core/Media_files/rtd-bootstrap-gui-banner.png"
        export RTD_BOOTSTRAP_GUI_STARTED_FILE="$stage/gui-started"
        printf '%s\n' '#!/bin/bash' > "$stage/activate"
        printf 'exec %q ' "${install[0]}" >> "$stage/activate"
        printf '%q ' "${install[@]:1}" >> "$stage/activate"
        if ! python3 "$stage/desktop/core/rtd-bootstrap-progress-gtk.py" "$stage/activate"; then
            [[ ! -e $stage/gui-started ]] || return 1
            "${install[@]}"
        fi
    else
        "${install[@]}"
    fi
    printf 'RTD_STEP:stage2:start\n'
    if [[ -z $root ]]; then
        rm -f -- "$state/components-ready"
        if [[ $handoff != tools-only ]]; then
            bash "$live/core/rtd-oem-enable-config.sh" "$profile" "$handoff"
        elif (( ! noninteractive )) && [[ -t 0 ]]; then
            RTD_PROFILE=$profile bash "$live/core/rtd-oem-linux-config.sh"
        fi
        mkdir -p "$state"
        printf '%s\n' "$profile" > "$state/components-ready"
    fi
    printf 'RTD_STEP:complete:done\n'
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
	set _STAGE2LOC=https://raw.githubusercontent.com/vonschutter/RTD-Desktop-Admin-Tools/42e8ab651a35355b37205d78203a027a15d9e0f7/core/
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
