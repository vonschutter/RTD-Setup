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
