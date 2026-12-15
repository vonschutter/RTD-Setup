#!/usr/bin/env bash
# Maintained source for embedded loaders; modules remain independently runnable.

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
