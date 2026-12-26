#!/usr/bin/env bash
# Configure RTD's login greeting without rerunning provisioning. Fedora's
# pam_motd displays motd.d files verbatim; only update-motd.d runs generators.
# Existing guests: run "bash rtd-login-setup.sh --user" as the affected user,
# then "sudo bash rtd-login-setup.sh --system" for the system-wide greeting.

rtd_login::greeting() {
    # Never evaluate quote text as shell input. Skip blank lines in _branding.info.
    cat <<GREETING
if [ -r "$1" ]; then
    awk 'BEGIN { srand() } NF { if (rand() * ++n < 1) line = \$0 } END { if (n) print line }' "$1"
fi
GREETING
}

rtd_login::install_motd() (
    set -euo pipefail
    local root=$1 quotes=$2 family=$3 target mode tmp path
    [[ $quotes =~ ^/opt/[a-zA-Z0-9_-]+/config/kens_quotes\.txt$ ]] || return 1
    if [[ ! -s $root$quotes ]]; then
        echo "No quotes yet: $quotes. The greeting will stay silent until populated." >&2
    fi
    if [[ $family == debian && -d $root/etc/update-motd.d ]]; then
        target=$root/etc/update-motd.d/55-rtd-wisdom
        mode=0755
    else
        target=$root/etc/profile.d/55-rtd-wisdom.sh
        mode=0644
    fi
    mkdir -p -- "${target%/*}"
    if [[ -L $target ]] || { [[ -e $target ]] && ! grep -Fxq \
        -e '# RTD login greeting' -e '# Displays a random quote from the specified file.' "$target"; }; then
        echo "Not replacing an unrecognized login file: $target" >&2
        return 1
    fi
    tmp=$(mktemp "${target%/*}/.rtd-login.XXXXXXXX")
    trap 'rm -f -- "$tmp"' EXIT
    if [[ $mode == 0755 ]]; then
        {
            echo '#!/bin/sh'
            echo '# RTD login greeting'
            rtd_login::greeting "$quotes"
        } > "$tmp"
    else
        cat > "$tmp" <<'PROFILE'
# RTD login greeting
# Sourced by the login shell. Keep scp, remote commands and subshells quiet.
case $- in
    *i*) if [ -t 1 ] && [ -z "${RTD_GREETING_SHOWN:-}" ] && [ ! -e "$HOME/.hushlogin" ]; then
        export RTD_GREETING_SHOWN=1
PROFILE
        if command -v neofetch >/dev/null; then
            echo '        if command -v neofetch >/dev/null; then neofetch || :; fi' >> "$tmp"
        fi
        rtd_login::greeting "$quotes" | sed 's/^/        /' >> "$tmp"
        printf '    fi ;;\nesac\n' >> "$tmp"
    fi
    chmod "$mode" "$tmp"
    mv -fT -- "$tmp" "$target"
    if [[ $mode == 0755 ]] && command -v neofetch >/dev/null; then
        path=$root/etc/update-motd.d/50-rtd-neofetch
        if [[ ! -e $path && ! -L $path ]]; then
            printf '#!/bin/sh\nif command -v neofetch >/dev/null; then neofetch; fi\n' > "$path"
            chmod 0755 "$path"
        fi
    fi
    # Retire only the old RTD generators, not administrator messages or links.
    path=$root/etc/motd.d/55-rtd-wisdom
    if [[ -f $path && ! -L $path ]] &&
        grep -Fxq '# Displays a random quote from the specified file.' "$path" &&
        grep -Fxq "readonly QuoteFile=\"$quotes\"" "$path"; then
        rm -- "$path"
    fi
    path=$root/etc/motd.d/50-rtd-neofetch
    if [[ -f $path && ! -L $path && $(cat "$path") == $'#!/bin/bash\nneofetch' ]]; then
        rm -- "$path"
    fi
    echo "Installed $target"
)

rtd_login::configure_xhost() {
    # Only migrate exact legacy RTD lines. Do not grant X access during SSH
    # logins (even with X forwarding) or to every local X client.
    local file=$1 mode=$2
    local legacy='^[[:space:]]*xhost local:root( >/dev/null)?[[:space:]]*$'
    # shellcheck disable=SC2016 # Evaluate these conditions at login, not now.
    local guarded='if [[ ${DISPLAY:-} == :* && -z ${SSH_CONNECTION:-} ]] && command -v xhost >/dev/null; then xhost +SI:localuser:root >/dev/null; fi # RTD local X11'
    if [[ -f $file ]] && grep -Eq "$legacy" "$file"; then
        if [[ $mode == repair ]]; then
            local backup
            backup=$(mktemp "$HOME/.bashrc.before-rtd.XXXXXXXX") || return 1
            cat "$file" > "$backup" || return 1
            echo "Saved $backup"
        fi
        sed -E -i --follow-symlinks "\\|$legacy|d" "$file" || return 1
    elif [[ $mode == repair ]]; then
        return 0
    fi
    if [[ ! -f $file ]] || ! grep -Fxq "$guarded" "$file"; then
        printf '\n%s\n' "$guarded" >> "$file"
    fi
}

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
    set -euo pipefail
    case ${1:-} in
        --system)
            (( EUID == 0 )) || { echo "Use sudo for --system." >&2; exit 1; }
            family=static
            # shellcheck source=/dev/null
            source /etc/os-release
            case " ${ID:-} ${ID_LIKE:-} " in
                *" debian "*|*" ubuntu "*) family=debian ;;
            esac
            rtd_login::install_motd "" "${2:-/opt/rtd/config/kens_quotes.txt}" "$family"
            ;;
        --user) rtd_login::configure_xhost "$HOME/.bashrc" repair ;;
        --enable-xhost) rtd_login::configure_xhost "$HOME/.bashrc" enable ;;
        *) echo "Usage: bash rtd-login-setup.sh --user  |  sudo bash rtd-login-setup.sh --system"; exit 2 ;;
    esac
fi
