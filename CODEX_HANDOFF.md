# Crimson Core development handoff

The repository root contains the plugin, build scripts, browser preview and tests. The development branch is [alexphillips-dev/Crimson-Core on dev](https://github.com/alexphillips-dev/Crimson-Core/tree/dev). Keep the contents of the project at the repository root when extracting a development ZIP.

## Working on the theme

1. Check the branch, upstream and working tree. Preserve unrelated work and existing history.
2. Edit runtime files in `src/`, sample content in `preview/` and the installer templates in `scripts/installer/`. The WebGUI entry is `CrimsonCore.page` and the Buttons hook is `CrimsonCoreHook.page`.
3. Follow [the build instructions](docs/RELEASE.md) to rebuild `src/scenes.js` and `src/appearance.js` from `src/tokens.css`, the SVGs, `scripts/scenes.*`, `scripts/design.js`, `scripts/holidays.js` and `scripts/holiday-art.js`, then refresh `crimson-core.plg`, `Crimson-Core-Preview.html`, the icon and screenshots. Review the artwork comparisons along with the page screenshots.
4. Run the Linux [validation suite](docs/VALIDATION.md). Check staged files for personal paths, credentials, local dependencies and temporary files.
5. Use `scripts/dev_finalize.sh` for a dev push. Verify the remote commit, raw installer and validation job. The release job runs only for a matching version tag. Save development ZIPs and their checksums in the project's Git-ignored `Archives/` folder. Store local performance reports in `Archives/Reports/`. Keep the parent Workspaces folder clear of generated files.

## Before public release

- [ ] Complete the [server checklist](docs/VALIDATION.md#live-server-checklist) on a lab system.
- [ ] Confirm the license and profile illustration terms in [ARTWORK.md](docs/ARTWORK.md).
- [ ] Check repository visibility, support destination and stable asset links.
- [ ] Review and merge through your normal process. A separate matching tag starts the [release workflow](docs/RELEASE.md).
- [ ] Test a public main installer, then review the [CA entry](ca/crimson-core.xml) from main for the existing templates repository.
