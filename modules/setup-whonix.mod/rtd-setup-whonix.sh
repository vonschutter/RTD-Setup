#!/usr/bin/env bash

#
#::                          Whonix KVM Installer (RTD)
#::                     S O F T W A R E    C O N F I G U R A T I O N
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::// Linux //::::::::
#:: Module:     setup-whonix.mod
#:: Script:     rtd-setup-whonix.sh
#:: Author(s):  RTD Team (vonschutter)
#:: Version:    1.0
#:: Purpose:    Whonix-KVM fully automatic installer with error handling and auto-discovery.
#:: Usage:      sudo bash rtd-setup-whonix.sh [--refresh] [--add]
#:: Requires:   RTD library >= 2.05, admin privileges, and KVM/libvirt stack (qemu, libvirt, dnsmasq, virt-manager, xz-utils, wget).
#:: Notes:      Downloads the latest Whonix libvirt bundle, verifies, defines networks, and stages/defines the Gateway + Workstation VMs.
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::                                          ::::::::::::::::::::::
#::::::::::::::          Script Safety Check             ::::::::::::::::::::::
#::::::::::::::                                          ::::::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

if (( BASH_VERSINFO[0] < 4 || (BASH_VERSINFO[0] == 4 && BASH_VERSINFO[1] < 4) )); then
	echo "ERROR: RTD _rtd_library requires Bash 4.4 or newer. Current shell: Bash ${BASH_VERSION}." >&2
	return 1 2>/dev/null || exit 1
fi

set -euo pipefail

##############  globals  ####################################################
# These will be initialized after the RTD defaults are applied so that values
# in _locations.info (or the environment) can override the sane fallbacks.
: "${WORK_DIR:=}"
: "${IMAGE_DIR:=}"
: "${WHONIX_BASE:=}"
REFRESH=0
ADD_WORKSTATION=0

##############  error helper  ###############################################
die(){
	if declare -F write_error &>/dev/null; then
		write_error "$*"
	else
		printf 'ERROR: %s\n' "$*" >&2
	fi
	exit 1
}

##############  apply defaults  #############################################
init_paths(){
	# Respect any caller/exported overrides first, then _locations.info, then hard defaults.
	: "${WORK_DIR:=${WHONIX_WORKDIR:-${_USER_HOME_DIR:-${HOME}}/.local/share/whonix-kvm}}"
	: "${IMAGE_DIR:=${WHONIX_IMAGE_DIR:-${VM_BUILD_TARGET:-/var/lib/libvirt/images}}}"
	: "${WHONIX_BASE:=${WHONIX_LIBVIRT_BASE_URL:-https://download.whonix.org/libvirt}}"
}

set_source_urls(){
	# _rtd_library sources .info files; apply fallbacks only if unset.
	local profile="${GIT_Profile:-${_GIT_PROFILE:-vonschutter}}"
	: "${RTD_SETUP_CLONE_URL:=${GIT_RTD_SRC_URL:-https://github.com/${profile}/RTD-Setup.git}}"
	: "${RTD_SETUP_RAW_BASE:=${GIT_RTD_SETUP_RAW_BASE:-https://raw.githubusercontent.com/${profile}/RTD-Setup/main}}"
}

##############  argument parsing  ###########################################
parse_args(){
	while [[ $# -gt 0 ]]; do
		case "$1" in
			--refresh) REFRESH=1 ;;
			--add) ADD_WORKSTATION=1 ;;
			-h|--help)
				cat <<EOF
Usage: $0 [--refresh] [--add]
	--refresh   Force re-define VMs using the newly downloaded images (networks are kept)
	--add       If a workstation already exists and is up to date, add an extra workstation VM (gateway untouched)
EOF
				exit 0
				;;
			*) die "Unknown option: $1" ;;
		esac
		shift
	done
}

##############  locate and source RTD library  ##############################
rtd::bootstrap_library() {
	# Generated from core/rtd-bootstrap-library.sh by core/sync-module-bootstraps.py.
	# Arguments: [library basename] [minimum RTD version] [--version VERSION] [--check FUNCTION]...
	if (( BASH_VERSINFO[0] < 4 || (BASH_VERSINFO[0] == 4 && BASH_VERSINFO[1] < 4) )); then
		printf 'ERROR: RTD requires Bash 4.4 or newer (current: %s).\n' "$BASH_VERSION" >&2
		return 1
	fi
	local library_name="_rtd_library" minimum_version="" path base script_dir src_url tmp="" rc=0 check source_path
	local -a checks=() paths=()
	if [[ $# -gt 0 && "$1" != --* ]]; then library_name="$1"; shift; fi
	if [[ $# -gt 0 && "$1" != --* ]]; then minimum_version="$1"; shift; fi
	while (( $# )); do
		case "$1" in
			--version|--check)
				[[ $# -ge 2 && -n "$2" && "$2" != --* ]] || { printf 'Missing value for %s\n' "$1" >&2; return 2; }
				if [[ "$1" == --version ]]; then minimum_version="$2"; else checks+=("$2"); fi
				shift 2 ;;
			*) printf 'Unknown bootstrap option: %s\n' "$1" >&2; return 2 ;;
		esac
	done
	[[ "$library_name" =~ ^[a-zA-Z_][a-zA-Z_0-9.-]*$ ]] || { printf 'Invalid library basename: %s\n' "$library_name" >&2; return 2; }
	[[ -z "$minimum_version" || "$minimum_version" =~ ^[0-9]+(\.[0-9]+)*$ ]] || return 2
	for check in "${checks[@]}"; do
		[[ "$check" =~ ^[a-zA-Z_][a-zA-Z_0-9:.-]*$ ]] || return 2
	done
	rtd::bootstrap_library::ok() {
		if [[ "$library_name" == _rtd_library ]]; then
			declare -F library::is_ready >/dev/null 2>&1 || return 1
			library::is_ready "$minimum_version" "${checks[@]}" || return 1
		else
			for check in "${checks[@]}"; do declare -F -- "$check" >/dev/null 2>&1 || return 1; done
		fi
		return 0
	}
	if [[ "$library_name" == _rtd_library ]] && rtd::bootstrap_library::ok; then return 0; fi

	source_path="${BASH_SOURCE[0]}"
	if [[ -f "$source_path" ]]; then
		source_path=$(readlink -f -- "$source_path") || return 1
		script_dir="${source_path%/*}"
	else
		script_dir="$PWD"
	fi
	for base in "$script_dir" "${SCRIPT_DIR:-}" "${_script_dir:-}"; do
		[[ -n "$base" ]] || continue
		paths+=("$base/$library_name" "$base/../core/$library_name" "$base/../../core/$library_name")
	done
	paths+=("/opt/${_TLA:-${_tla:-rtd}}/core/$library_name" "/opt/rtd/core/$library_name"
		"${HOME:-}/GIT/RTD-Setup/core/$library_name" "${HOME:-}/RTD-Setup/core/$library_name")
	for path in "${paths[@]}"; do
		[[ -f "$path" && -r "$path" ]] || continue
		bash -n -- "$path" || return "$?"
		# shellcheck source=/dev/null
		if source "$path" ""; then :; else return "$?"; fi
		if rtd::bootstrap_library::ok; then return 0; fi
		printf 'Loaded %s, but initialization, version or required functions failed.\n' "$path" >&2
		return 1
	done

	src_url="https://github.com/${_GIT_PROFILE:-${GIT_Profile:-vonschutter}}/RTD-Setup/raw/main/core/$library_name"
	tmp=$(mktemp "${TMPDIR:-/tmp}/${library_name}.XXXXXX") || return 1
	if command -v curl >/dev/null 2>&1; then
		curl -fsSL "$src_url" -o "$tmp" || rc=$?
	elif command -v wget >/dev/null 2>&1; then
		wget -qO "$tmp" "$src_url" || rc=$?
	else
		rc=1
	fi
	if (( rc == 0 )); then bash -n -- "$tmp" || rc=$?; fi
	if (( rc == 0 )); then
		# shellcheck source=/dev/null
		if source "$tmp" ""; then :; else rc=$?; fi
	fi
	rm -f -- "$tmp" || { (( rc != 0 )) || rc=1; }
	(( rc == 0 )) || return "$rc"
	if rtd::bootstrap_library::ok; then return 0; fi
	printf 'Downloaded %s did not initialize or meet the requested capabilities/version.\n' "$library_name" >&2
	return 1
}

##############  install distro packages  ####################################
ensure_deps(){
	write_status "Checking QEMU/KVM dependencies"
	local deps=(
		qemu-system-x86 libvirt-daemon-system libvirt-clients virt-manager
		dnsmasq-base qemu-utils iptables xz-utils wget gir1.2-spiceclientgtk-3.0
	)
	declare -F software::check_native_package_dependency &>/dev/null \
		|| die "RTD library not loaded: software::check_native_package_dependency missing"
	for pkg in "${deps[@]}"; do
		software::check_native_package_dependency "$pkg" 
	done
}

##############  add user to libvirt groups  #################################
add_user_groups(){
	write_status "Ensuring $USER is in libvirt/kvm groups"
	local groups_needed=(libvirt kvm)
	for grp in "${groups_needed[@]}"; do
		if id -nG "$USER" 2>/dev/null | grep -qw "$grp"; then
			write_status "User $USER already in $grp"
		else
			usermod -aG "$grp" "$USER" || write_warning "Could not add $USER to group $grp"
		fi
	done
}

##############  start default network  ######################################
start_default_net(){
	write_status "Ensuring libvirt default network is active"
	virsh -c qemu:///system net-start default 2>/dev/null || true
	virsh -c qemu:///system net-autostart default 2>/dev/null || true
}

##############  final sanity check  #########################################
sanity_check(){
	write_status "Installed VMs:"
	virsh -c qemu:///system list --all | grep -Ei whonix || die "no Whonix VMs visible"
}

##############  main  #######################################################
main(){
	parse_args "$@"
	rtd::bootstrap_library "_rtd_library" --version 2.05 --check software::check_native_package_dependency || die "Unable to locate or download a compatible _rtd_library"
	set_source_urls
	init_paths
	security::ensure_admin || die "Failed to obtain admin privileges"
	ensure_deps
	add_user_groups
	start_default_net

	whonix::discover_bundle || die "failed to discover Whonix bundle"
	whonix::maybe_skip_install
	whonix::prepare_workdir
	whonix::download_bundle || die "failed to download bundle"
	whonix::extract_archive || die "failed to extract bundle"
	whonix::ensure_networks_defined
	whonix::ensure_networks_running
	whonix::stage_images
	whonix::define_vms
	sanity_check
	write_status "SUCCESS! Start the VMs with:
		virsh -c qemu:///system start Whonix-Gateway
		virsh -c qemu:///system start Whonix-Workstation"
}

main "$@"
