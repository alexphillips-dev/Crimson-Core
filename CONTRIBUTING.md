# Contributing to Crimson Core

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Contributing)

Crimson Core changes how Unraid looks. Keep native controls, actions, hardware state and authentication intact.

## Report a problem or suggest an improvement

Check the [troubleshooting guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Troubleshooting) and [existing issues](https://github.com/alexphillips-dev/Crimson-Core/issues?q=is%3Aissue). Use the [issue chooser](https://github.com/alexphillips-dev/Crimson-Core/issues/new/choose) for new reports. Keep sensitive details out of public posts and [report vulnerabilities privately](https://github.com/alexphillips-dev/Crimson-Core/wiki/Reporting-Issues#security).

## Work on a change

1. Branch from `dev` and target `dev` with your pull request. Explain the user-visible problem and how to reproduce it.
2. Edit the source. The WebGUI pages, PHP, styles and scripts live in `src/`. Edit shared styles in `scripts/theme.css` and `scripts/tokens.css`, Dashboard meters in `scripts/meters.css`, and page-specific view styles in `scripts/views*.css` and regenerate their installed copies with `python3 scripts/scenes.py`. Installer templates live in `scripts/installer/`. The offline demo uses `preview/`. See [native view coverage](https://github.com/alexphillips-dev/Crimson-Core/wiki/WebGUI-Reference) and [plugin integration](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility) before changing selectors.
3. Add a regression test that demonstrates the problem and protects the fix. For visual changes, compare the affected screen at desktop and narrow widths, including keyboard focus and reduced motion where applicable.
4. Regenerate affected assets using the [build guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow). Edit `scripts/apps.css` for store styles. The readable sources for `settings.js`, `gallery.js`, `device-readings.js`, `profiles.js`, `light.js`, `dashboard.js`, `temperatures.js`, `capacity.js` and `integration.js` also live in `scripts/`. The device controller shares one observer across temperature and storage updates. Edit its styles in `scripts/temperatures.css` and `scripts/capacity.css`. Rebuild the compact assets in `src/` with `python3 scripts/scenes.py`. Edit the source of generated files such as `src/appearance.js`, `src/scenes.js`, `Crimson-Core-Preview.html` and `crimson-core.plg`. Keep generated changes with their source and preserve [credits](https://github.com/alexphillips-dev/Crimson-Core/wiki/Design-and-Credits#credits-and-reuse).

## Run local checks

Use Linux or WSL with the tools listed in the [build guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow). From the repository root, set up an isolated Python environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install --with-deps --only-shell chromium
```

After rebuilding affected files, run the checks below. Runtime and installer changes require a new Dev package revision. Follow the [release instructions](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow) for versioning and channel checks.

```sh
python3 scripts/build.py --branch dev --check
python3 tests/packaging.py
python3 tests/channels.py
python3 tests/release_checks.py
python3 -B .github/scripts/test_issues.py
python3 scripts/check.py
git diff --check
```

The browser checks compare rendered views with [reviewed screenshots](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery). Inspect unexpected differences before regenerating any images. For an intentional change, run `python3 tests/browser.py --screenshots`, review the affected images and run the normal checks again.

Describe the checks you ran and any gaps. Distinguish local fixtures from [live Unraid testing](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing#live-server-checklist). For performance changes include a repeatable comparison with the same page, settings and browser.

## Before submitting

Review the staged diff and [pull request checklist](.github/PULL_REQUEST_TEMPLATE.md). Keep private data, credentials, local dependencies, archives, diagnostics and temporary reports out of commits. Use sample data for screenshots. Maintainers handle stable promotion, release tags and Community Applications submission separately.

## Translations

Use the English source phrase as a key in both language folders under `src/lang/`. Keep placeholder names such as `{count}` unchanged. Use separate singular and plural keys where necessary. Keep messages plain text, escape translated output in PHP and assign browser text through `textContent`. Preserve stored option values, diagnostic keys, profile names and native plugin labels.

The panel catalog supplies PHP text, and the editor catalog supplies dynamic settings and health controls. The remaining dictionaries are specific to Apps, Tools and Users, port hints or performance timing. Run `python3 tests/locales.py` to check key coverage, placeholders, fallback, search and persistence. Run `python3 tests/local_surfaces.py` for the native page enhancements.
