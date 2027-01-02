## RTD projects — architecture

- One implementation per operation.
- Reusable system operations belong in the library.
- Application-specific operations belong to the application.
- Installers own their respective components.
- Entry-point scripts should contain minimal logic.
- Development tools should not be deployed to production systems.
- No new standalone helper script when an existing library function can reasonably be extended.
- Standalone and integrated installations must produce consistent results for the same selected features.

For example, Setup selects and fetches Themes. The Themes installer prepares its own assets and registrations for either installation mode; Core publishes the managed plan with its receipt and rollback journal. Do not copy Theme Studio package lists or wallpaper logic into Setup or Core.

### RTD script documentation

Every script must start with a documentation header explaining its purpose, what it does, why it is useful, how to use it, practical examples, dependencies and any guidance (including privileges, side effects and unattended behavior where applicable). Keep it current when changing the script. Use the language's native comment or module docstring format, after any required shebang or launcher preamble.

For Bash, follow the RTD OEM bundle manager's `#::` banner in Core (`modules/oem-bundle-manager.mod/rtd-oem-bundle-manager`): tool name and platform, Author(s), Version, Purpose, Value, Usage, Examples and Dependencies. For example, show both interactive and unattended invocation and explain which operations request administrator access.

### RTD application icons

Every graphical RTD tool must own a distinct, self-contained, transparent 128 × 128 SVG matching the RTD icon family. Use the same artwork for standalone and managed launchers and windows where supported. For modules, declare `Media_files/<command>.svg` in the existing tools descriptor. Do not rely on generic system icons or create a separate icon installer. Check legibility at 24, 48 and 128 pixels on light and dark backgrounds. See [the RTD icon guide](https://github.com/vonschutter/RTD-Core-Admin-Tools/blob/main/docs/ICON_DESIGN.md).

### Suite-wide change review and readability

- Before every change, assess its impact across the RTD suite. Trace callers, shared functions, installers, generated media, update and rollback paths, and standalone and managed applications. Verify affected integrations and document any remaining risk.
- Document every suite script for a beginner and an AI maintainer. Explain the problem, why this approach was chosen, where the script fits in the architecture, and how inputs, privileges, state and failures pass between components. Explain non-obvious decisions beside the code, not just in the header.
- In Bash use eight spaces per indentation level, never tabs. Preserve literal formatting inside heredocs and generated file content. Separate loops (including for), case statements and other logical blocks with at least one blank line.
