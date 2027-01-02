# Validation record

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing)

The maintainer confirmed completion of [live Unraid testing](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing#live-server-checklist) before the first stable release. The following automated results describe local fixtures and specific earlier builds. See the [validation workflow](https://github.com/alexphillips-dev/Crimson-Core/actions/workflows/ci.yml) for results by commit.

Crimson Core targets the Unraid 7.2.0 WebGUI interface and later versions. Local verification of 2026.12.25.03 used Ubuntu 24.04 on WSL 2, PHP 8.3.6, Python 3.12.3, Node.js 24.14.1, Playwright 1.62.0 and Chromium 151. The browser fixture models the Unraid page lifecycle, including consumption of the standard form token before the plugin request handler. No production server credentials or data were used.

## Dev 2026.12.27.08

Local checks cover failed schedule registration, retry from Theme health, missing artwork, mixed line endings, snapshot integrity and oversized migrated preferences. Browser fixtures exercise profile naming, preset resets, image cancellation and revision checks, preview and comparison state, Docker port warnings, hidden tabs and calendar retries. The [live checklist](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing#dev-stabilization-checklist) covers this build.

## Dev 2026.12.27.07

The recovery tests cover coincident schedule times, maximum-size preferences, a byte-for-byte backup before fallback and disabled upgrades. The navigation fixtures check failed stylesheet loads and plugin links whose text or icon changes after load. FolderView Plus tests exercise release and reactivation during native comparison. Contrast checks include native form boundaries, active tabs and CPU pinning in forced colors.

See the [local startup and rendering comparison](PERFORMANCE.md#dev-stabilization-measurements).

## Sidebar checks on Dev

Run `python3 tests/sidebar.py` to check both menu structures across Black, White, Gray and Azure in Chromium, Firefox and WebKit. The fixture can use a local Unraid styles directory through `CRIMSON_CORE_NATIVE_CSS`. Run `python3 tests/sidebar_preview.py --screenshots` to update the offline Dashboard example.

On a live server, check the longest plugin label, open the utility menus and confirm the native lock action works. Test the drawer on a phone, switch back to Unraid default and check the original menu after reload.

## Appearance checks on Dev

Run **python3 tests/light_mode.py** for first paint, palette contrast, mode switching, device and server time differences, profile and holiday overlap, native bypass and the offline preview. The full check also runs the editor, login, artwork and integration tests.

For a live check, switch between both system preferences on a Dashboard with open graphs. Check Docker and VM folder rows, Apps badges, dialog buttons and the login page. Set the next scheduled change a few minutes ahead, leave one tab in the background and bring it back after the change. Check a fresh login page after the minute sync. Verify that selecting Dark restores the previous appearance.

## Interface and transport coverage

Run `python3 scripts/check.py` to exercise native dialogs, editor layouts, navigation, CA cards, Dashboard charts, device status, logs and the FolderView matrix. The Dashboard checks use simulated host readings and verify chart rollback. Compare against real sensors, bay colors and delayed dashboard widgets on Unraid before a stable release.

The upload test starts isolated nginx and PHP-FPM processes on loopback and a private socket. It uses a disposable session and plugin copy. Put both executables on PATH and set `CRIMSON_CORE_REQUIRE_UPLOAD_STACK=1` to require this check locally. CI extracts the binaries into the runner's temporary directory. The test verifies both artwork slots after rejected, interrupted, oversized and stale requests.

The three-browser checks in `tests/ports.py`, `tests/panels.py`, `tests/navigation_feedback.py` and `tests/session_release.py` cover port ranges, native search, user portraits, VM detail state, navigation cancellation, release notes and session recovery. On Unraid, open the WebGUI in two separate signed-in browser sessions. Pause the first, refresh a tab in each session, verify the second remains themed and sign out of the first. Check the login screen and sign back in. Verify that the original appearance returns.

## Languages and typefaces

Run `python3 tests/locales.py`, `python3 tests/local_surfaces.py` and `python3 tests/fonts.py` for the editor, native pages and character coverage. These checks run in Chromium, Firefox and WebKit. The catalog checks verify matching keys across languages, duplicate entries and named placeholders. Chromium inspects the rendered faces for extended Latin and italic samples.

In Settings, try the four Dashboard graph styles, move a resource threshold past its sample value, then switch to Main and edit the capacity display. Compare the preview against the storage controls and verify that the selected meters and units agree. Check Docker and VM rows at phone width. Open **Compare saved settings**, edit a control, undo it and verify the comparison updates without saving or revealing private profile names.

On a server, select Spanish or Simplified Chinese in Unraid and reload. Verify that Settings and Tools have no extra search field, that Users still filters locally and that a search in the theme editor finds the same control by its English and translated titles. Open Login in the preview selector and verify the image loads. Check Desktop, Ultrawide and Phone with a built-in scene and an uploaded image containing text. Verify that the right panel keeps the upload readable, that Phone follows the mobile crop controls, and that Artwork only and expanding the preview leave Save disabled. Check long error messages, keyboard focus, recovery and Unraid.net sign-in on a narrow screen. Switch back to English and check saved values and profile names.

## Audit regressions

Dev 2026.12.25.04 adds checks for missing WebGUI helpers during recovery, installer locks, login workers that outlive an upgrade, redirected preferences and competing repairs of malformed settings. The [performance baseline](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance#pre-release-baseline) records browser work before and after this revision. These are automated checks, separate from the earlier live review.

- The 2026.12.25.04 checks cover recovery with a missing WebGUI helper, stale repairs after the saved file changes, redirected lock paths and login workers waiting during an upgrade.
- The [login lifecycle tests](../tests/login_lifecycle.py) check registration order, explicit cron repair, missing and malformed preferences, and a PHP worker that outlives removal. The packaging suite also checks queued updates, failed removal, unexpected source paths and channel changes.
- The settings tests cover verified backups, an opt-out during a new conflict, missing login assets and saving again after a partial failure.
- The browser suite checks computed header timing across six designs, three intensities and three speeds. It also checks moving holiday rings, status labels updated in place and forced-color card hover behavior.
- The [visual checks](../tests/visual_regressions.py) compare rendered views with the [reviewed screenshots](../screenshots). Review differences before updating the images. The [performance checks](../tests/performance.py) cover dashboard script size, a theme bypass, unrelated slider edits with the login preview open and repeated badge events in a large sample catalog.

## Automated coverage

| Check | Coverage |
| --- | --- |
| `python3 scripts/build.py --check` | The checked-in installer matches its channel, CA metadata, complete source tree and manifest instructions. |
| `python3 tests/packaging.py` | Both channels, first-install retry, concurrent preference restoration, configuration retention, reproducibility, simulated boot and update, removal, rollback, damaged files, busy paths, symlinks, login defaults, legacy preferences and schedule ownership. |
| `python3 -B .github/scripts/test_issues.py` | Issue forms, label catalog, dropdown mappings and first-time reporter welcome behavior using simulated submissions. |
| `python3 tests/references.py` | Local Markdown links and headings, SVG references, preview fields and consistency between PHP choices and login assets. |
| `python3 tests/release_checks.py` | Main commit and version checks, CI run identity, download integrity, CA channel and screenshot checks, ZIP contents and overwrite prevention. |
| `node --test tests/login_calendar.test.cjs` | Compare 9,862 dates from 2024 through 2050 and 733 custom accents between PHP login rendering and WebGUI JavaScript. |
| `python3 scripts/calendars.py --check` | Verify generated country records and the PHP calendar index. |
| `node --test tests/regional_calendars.test.cjs` | Compare PHP and browser dates, exclusions, overlap rules and observed dates. |
| `python3 tests/holiday_manager.py` and `python3 tests/holiday_preview.py` | Exercise the installed and offline editor, schedule changes, saved settings, preview isolation and reduced motion. |
| `python3 tests/artwork_review.py --export Archives/Artwork-Reviews/local` | Check all 73 pairs for duplicate IDs, missing references, malformed SVG and motion at eight phases. Export an offline viewer, rendered contact sheets and a composition similarity report for visual review. |
| `node scripts/login-holidays.cjs --check` | Verify the 57 full-screen seasonal designs and palette catalog against their sources. |
| `php tests/conflicts.php` | Known theme identifiers and 25 README examples covering global themes, widgets, compatibility statements, scoped styles and login pages. |
| `python3 tests/channels.py` | Eastern midnight in winter and summer, the retired revision, revision order and overflow, channel selection, template URLs, stale version rejection, a staged dev build, docs-only changes and main preparation in a temporary Git repository. |
| `python3 tests/release_checks.py` | Match the Main commit, version and CI run, reject altered release assets, check CA metadata for both channels and verify archive integrity without overwriting a prior export. |
| `php tests/runtime.php` | Older preferences with no title, animation or holiday fields, migration of a motion opt-out, strict validation, read failures, unchanged writes, failed rename, bypass, disabled state and page output. |
| `node --test tests/integration.test.cjs` | Six browser-independent tests for FolderView Plus discovery, load order, event lifetime, identity ownership and CSS mappings. |
| `node --test tests/holidays.test.cjs` | Full 2026 calendar, weekend dates, leap years, Easter, the June overlap and unique holiday artwork and accent colors. |
| `python3 tests/browser.py` | Frame comparisons across all three horizontal thirds of each banner with flicker off, playback speed, intensity, particles, simulated tab visibility, first-install controls and header flags in the offline preview and PHP fixture, live palette changes and discard, swatch stability, settings controls, banner and sample colors, rendered artwork at both edges, Signal tower sky and shoreline continuity at four widths from 980 to 3440 pixels, short and tall headers, tile alignment and click targets in Settings, Tools and Favorites, title visibility, native custom banner sizing, Show banner on and off, switching between uploaded images and built-in scenes, clickable header controls, local font loading, save and reload for every artwork and typography option, PHP save endpoint, token and session rejection, discard, activation, plug-in identity, restoration, Safe Mode, reduced motion, mobile widths and 36 combinations of nine palettes and four Unraid base themes. |
| `node --test tests/design.test.cjs` | Contrast across nine preset palettes, 57 calendar designs including the shared date, and 125 RGB samples. The checks cover token pairs. Translucency, gradients and embedded images still need visual inspection. |
| `python3 scripts/check.py` | Syntax checks, Community Applications metadata and version checks, SVG titles, PNG dimensions and local asset paths, runtime and integration tests, scene bundle and portable preview freshness and browser tests. |

The browser suite passed with the lightweight fixture and with local copies of the Unraid 7.4.1 base, Dynamix, palette and four theme stylesheets. Set `CRIMSON_CORE_NATIVE_CSS` to a local folder containing `default-base.css`, `default-dynamix.css`, `default-color-palette.css`, `black.css`, `gray.css`, `white.css` and `azure.css` to repeat that pass. These upstream files are not distributed here. Without them the suite uses lightweight markup and theme classes. Use `CRIMSON_CORE_CHROMIUM` for a local Chromium executable, or install the Playwright browser as in [RELEASE.md](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow).

Run [the login motion suite](../tests/login_motion.py) with `python3 tests/login_motion.py` for the generated sign-in CSS and the settings preview. Chromium, Firefox and WebKit verify the layer switches, resets, holiday overrides, low-power limits, narrow screens and reduced motion. [Login rendering tests](../tests/login_ui.py) freeze the particles and compare two rendered frames for every one of the 73 environments. They also check inactivity, uploaded images, the illustrated New Year’s Eve clock and wake-up on a press.

The [login fixture](../tests/login_ui.py) checks six choices, a larger preview, restored preferences, seasonal overrides, mobile widths, form isolation, recovery and SSO placeholders. It compares moving and still frames of the compiled Signal lake, Lunar relay, Deep orbit and the original 20 U.S. seasonal designs without the separate sky overlay. These checks passed in Chromium 151, Firefox 155 and WebKit 26.5. The still versions remove SVG animation elements and disable CSS keyframes. Set `CRIMSON_CORE_NATIVE_LOGIN` to the local Unraid `plugins/dynamix/include/.login.php` file to load the real inline and case styles. The fixture never submits a login.

The .26 checks passed in Chromium, Firefox and WebKit with Unraid styles. They cover keyboard saves, two-tab edits and Restore, locked controls during pending requests, simulated errors, bypass preference retention, nine missing runtime files, native recovery without the settings script and post-repair activation. The visual checks compare the sample and WebGUI header glow, remove hidden animation layers at zero opacity, restore holiday motion and reapply design choices after native preview. Both Community Applications styles passed the targeted browser checks.

Chromium 151, Firefox 155 and WebKit 26.5 also passed a desktop and 375 px preview check with a custom accent, Glass cards, search, the details dialog and expanded settings.

The .24 badge tests compare the vertical centers of rendered icons, uppercase labels and dates within one CSS pixel. The fixtures include the stable ribbon, a beta Docker Official card with Spotlight and the beta details drawer. The beta checks run with Classic, Enhanced and Glass.

The .21 badge tests cover the stable ribbon order, all three card styles, beta stacks, icon selection, translations, card replacements, the Spotlight date, forced colors, integration opt-out, offline details and one shared SVG request. Local checks used badge HTML from CA 2026.12.24 and 2026.12.24b with sample card content and the shipped stylesheets at 375 and 1300 pixels in Chromium, Firefox and WebKit. A Chromium fixture replaced 180 cards and scrolled through the virtualized content. These checks do not access a live catalog.

The .20 browser tests cover focus on the CA beta menu, catalog and details drawer with plugin integration on and off. Tab must still highlight controls inside the panes. A separate local run used the hover handler and styles from CA 2026.12.24b in Chromium, Firefox and WebKit. Page Down scrolled the hovered pane without a colored outline. The checks used sample content on four native base themes.

The .19 browser tests check the Dismiss button against the dialog midpoint in Plugins and Community Applications stable and beta. Running tasks keep their footer hidden. Two-button prompts and changelogs keep native alignment. A separate local check ran Unraid 7.4.1's SweetAlert and foreground task handlers with simulated task events and the shipped CA 2026.12.24 and 2026.12.24b styles in Chromium, Firefox and WebKit. The checks covered success, error, CA auto-dismiss visibility and click handling. No live plugin update was performed.

The .18 browser tests cover eleven native task icons with reordered tabs and a translated label, one shared SVG request, sidebar glyph replacement, utility and plugin isolation, narrow scrolling, keyboard activation, forced colors, bypass and the standalone preview. A separate local check rendered Unraid 7.4.1's navigation PHP template with sample task data in Chromium, Firefox and WebKit across Black, White, Gray and Azure. The [navigation strip](https://github.com/alexphillips-dev/Crimson-Core/wiki/WebGUI-Reference#navigation-icons) comes from that template check.

The .17 [performance checks](../tests/performance.py) run inside the browser suite. They check intermediate meter widths, a ready palette before the deferred scripts, a single settings token stylesheet, conditional scene and Apps downloads, neutral filters, motion keyframes, the reduced-motion fallback and a 30-input slider burst during ordinary and holiday operation. The burst must preserve the scene and avoid palette and calendar work. These assertions check behavior independent of the speed of a CI runner. See the [performance comparison](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance) for the local measurements.

The .16 browser suite uses [representative store markup](../tests/ca_store.py) with dynamically inserted results. It checks stable ribbons, beta search at 1440 and 375 pixels, stacked badges, layout and pointer behavior, drawer controls, confirmation text, gauges, change comparisons and the integration switch. Local checks used the shipped Community Applications 2026.12.24 and 2026.12.24b stylesheets. A separate beta pass covered Classic, Enhanced and Glass across four base themes in Chromium, Firefox and WebKit. These fixtures do not run a live catalog or install apps.

To repeat the stylesheet checks, set `CRIMSON_CORE_CA_CSS` alongside `CRIMSON_CORE_NATIVE_CSS` and run `python3 tests/browser.py`. Put the CSS files from each package's `skins/Narrow/styles` in the corresponding `stable/` or `beta/` subdirectory under `CRIMSON_CORE_CA_CSS`. Include the stable `skins/Narrow/themes` CSS files directly in `stable/`. To exercise Modern App Store with its own stylesheet, copy its `inject.css` to `modern.css` beside those directories. Set `CRIMSON_CORE_CA_SHOTS` to a local output directory such as `Archives/Reports/ca` to capture card and pagination screenshots.

The offline fixtures model CA stable `8e8e110`, CA next `cae89b5` and Modern App Store `e0aac8b`. They use local layout metrics when package styles are absent. The checks cover all six card styles, translated actions, uninterrupted titles, complete lines, unchanged card dimensions, Spotlight metadata, favorites, multiselect, Compact and custom Modern tiles, wrapped pagination, focus and click targets. Editor tests cover lazy preview loading, the gallery, saved and imported Classic preferences and scheduled styles. The workload check replaces 300 complete sample cards per cycle and checks retained nodes and listeners after garbage collection. Beta uses virtual scrolling, so its checks preserve the card's content visibility and geometry. These fixtures do not execute third-party scripts. Verify actual store scrolling, navigation and installs on Unraid.

The .15 regression test holds the animation request during initial navigation, reload and opening Settings. It checks the first palette and artwork assignments, computed header and sample backgrounds, the settings panel, the single active holiday stylesheet and the handoff to the animated layer. The saved custom color and Reactor selection must survive intact and return when Holidays is disabled.

The .14 browser checks cover preview search and details, custom hex input, reset, server persistence, all surface and background choices, independent fonts, lower motion and artwork adjustments. The PHP fixture inserts representative Unraid web components and both Apps card types and checks computed styles and click delivery. Live Community Applications and Modern App Store testing is covered by the [server checklist](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing#live-server-checklist).

For 2026.12.24.13, Chromium, Firefox and WebKit checked all 19 holiday dates and the shared June design in the offline preview, including animated layers, SVG decoding, matching titles and restoration. The PHP browser fixture used a simulated New York server clock and a Tokyo browser to check midnight changes, consecutive holidays, unsaved edits, the recovery URL and rejection of manually submitted holiday IDs. The .12 to .13 installer and simulated reboot preserved existing files across six upgrade cases. Holidays remained off.

For 2026.12.24.12, the six-scene motion checks passed in Chromium, Firefox and WebKit. Chromium also checked all 54 animated artwork and palette combinations in the header and settings sample using Unraid 7.4.1 styles. The .11 to .12 installer and simulated reboot preserved the original settings files in six cases covering defaults, custom settings, motion off, disabled, bypassed and malformed preferences.

For 2026.12.24.11, the packaged installer activated the requested appearance on a fresh fixture. Upgrades from .10 preserved custom, disabled, empty, bypassed and malformed configurations through a simulated reboot. Only the fresh and explicitly enabled custom cases loaded theme styles.

For 2026.12.24.10, an additional check on the PHP fixture used Unraid 7.4.1 styles and sampled rendered pixels in both the header and the settings preview. Chromium passed all 54 artwork and palette combinations. Firefox and WebKit passed all six illustrations in Violet, Emerald and Cobalt. The check also covered saving, reloading and the theme bypass.

For the 2026.12.24.08 upgrade check, Chromium loaded a local installation of .06, .07 and .08 in sequence with a one-day cache lifetime for static files. The .07 header reused the cached center image. The .08 header requested `signal-tower.svg` and passed the panorama checks at all four widths without a cache clear. On the settings fixture each of the six new palettes persisted through Save changes and reload.

Run `python3 tests/split_installer.py`, `python3 tests/split_ui.py` and `python3 tests/split_login.py` after rebuilding both packages. The split tests unpack the actual runtime files, exercise Core alone, Login alone and both together, and check migration, authentication and recovery. The combined source fixtures and offline preview exercise the shared illustration library.

On a test server, update the combined plugin to Core, confirm native sign-in and the manual install link, then install the matching companion. Check a custom image, a palette change and native recovery. Reboot and verify both installation orders before promotion. Remove Login and check that Core still works. With Login installed, remove Core and verify native sign-in and no login cron job. Reinstall Core and verify the saved login preference resumes.

The packaging suite runs the manifest scripts and staged packages with temporary filesystem paths. The separate live checks cover [Plugin Manager](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.plugin.manager/scripts/plugin) registration, boot, updates and hardware behavior.

## Theme conflict checks

The .23 tests cover Plugin Manager registrations, channel and version aliases, stale links, unrelated plugins, explicit global theme descriptions, disabled global assets, multiple installed themes, rejected saves from stale tabs, mobile banner layout, settings persistence and removal. The PHP WebGUI fixture tests both previously enabled and previously disabled configurations. The fixture simulates registrations without installing third-party plugins.

## Live server checklist

**Live testing completed.** The maintainer confirmed the pre-release checks on an Unraid server. The exact live environment and per-case results were not recorded here. Use this checklist for future builds and keep a terminal available for [persistent recovery](https://github.com/alexphillips-dev/Crimson-Core/wiki/Recovery).

Record the OS version, base theme, browser, navigation mode, display scaling and plugin versions with each new report.

- Try all three card treatments in Community Applications stable, the **Try Beta** build and the optional Modern App Store. Verify search, hover, badges, pinned apps, paging, pending actions and details on desktop and mobile. Check drawers over a busy background and toggle plugin integration off and on.
- Install the dev build on a lab server. Confirm the Crimson Signal tower, Monospace, glow, scanlines, flicker and integration are active on first load with standard spacing and the title hidden. Check for one working **Crimson Core (Theme)** entry under Settings → User Utilities. Check that System Settings has no duplicate.
- Select Violet and compare the switches, settings background, preview and live banner. Discard and check that the saved colors return. Preview each palette and artwork. Toggle **Show Crimson Core title** on and off and verify that the scene remains visible at both edges. Check the server controls and logo, save and refresh. Discard a change. Disable and save, then re-enable and save. Refresh another tab and verify the result.
- Verify the header, account menu, terminal, notifications, sidebar, log windows and high-contrast states. Check one mobile browser.
- On a lab host with a conflicting theme installed, confirm the banner names it, the switch stays off and disabled, and other pages load without Crimson Core styling. Remove the theme and reload to verify the saved choice.
- With Community Applications already installed, verify that a fresh install adds exactly one active login job. Confirm login styling after reboot and that removal leaves no job or style block.
- Check that **Holidays** starts off. On a matching server date, enable it, check that only the normal choices appear in the selectors and confirm that disabling it restores the original appearance. Avoid changing a production server clock.
- With **Show banner** enabled and an uploaded image, select **Use Custom banner**. Check the header and preview after saving, reloading and switching scenes. Confirm the original image returns after a holiday.
- Compare all six scenes at each motion intensity and speed. Check the sample and active header. Hide and reopen the tab, then enable system reduced motion and verify that both motion and flicker stop. Check that disabling particles alone leaves the scene moving. Verify the static fallback with both movement and flicker off.
- Compare Dashboard readings, disk temperatures, warnings, container states and VM actions with the same pages using `?crimson-core=off`. Test with existing data or fixtures. Avoid creating failures on a real array.
- Exercise sorting, expanded rows, context menus, dashboard refreshes, form validation and copy/paste. Follow [SELECTORS.md](https://github.com/alexphillips-dev/Crimson-Core/wiki/WebGUI-Reference) and [INTEGRATION.md](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility).
- Confirm that sign-in, logout and the base theme preference still behave normally. Check the system log for new PHP or plugin errors.
- Exercise the URL bypass, native restore and DISABLE file. Confirm the preference file persists during a reboot and a newer local install.
- Remove the plugin and refresh. Confirm that its runtime disappears and the original WebGUI returns. Reinstall with disabled preferences and verify retention.
- Verify the Plugins row shows **Crimson Core - Dev** on dev and **Crimson Core** on main. Both should display the same short description without expanding the row. Run Check for Updates with a current build, then with a newer dev build available. Update and check settings, channel and version after reboot.

### After publication

Verify Plugin Manager download, update discovery and rollback on a lab host. Confirm the Community Applications manifest, icon and issue tracker resolve.

## Source references

- [Unraid 7.2.0 release notes](https://docs.unraid.net/unraid-os/release-notes/7.2.0/) and [plugin overview](https://docs.unraid.net/unraid-os/using-unraid-to/customize-your-experience/plugins/)
- [Page discovery](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/PageBuilder.php), [layout hook](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DefaultPageLayout.php) and [navigation](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/DefaultPageLayout/Navigation/Main.php)
- [WebGUI form protection](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/local_prepend.php) and [login template](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix/include/.login.php)

## Dev coverage

The browser suite exercises the section navigator, eight preview modes, keyboard navigation, settings history, upload handling, login artwork, the ten additional moving panoramas, reduced motion and optional asset recovery. The PHP tests check upgrade behavior, disabled installations, invalid profile fields, duplicate IDs, overnight clock boundaries, snapshots and diagnostics.

The profile and companion suites run in Chromium, Firefox and WebKit. The companion fixtures cover Unraid 7.2.0, 7.2.9, 7.3.6, 7.4.1 and the 7.4.2-rc.1.1 prerelease. They cover browser-local choices, scheduled profiles, cross-page session rotation, 22 integration switches and responsive widths. Chromium also tests export and import, the two uploaded image slots and a simulated clock transition. See [compatibility](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility) for the limits of fixture coverage.

## Dev stabilization checklist

Use Dev **2026.12.27.08** for this check. Earlier live results cover earlier builds. Back up `/boot/config/plugins/crimson-core/` privately, keep a signed-in tab open and record the plugin version, Unraid version, browser and Apps channel.

1. Update from Plugins. Confirm **Crimson Core - Dev**, the expected version and your saved look. Open **Advanced → Theme health** and check for warnings.
2. Cycle through Dashboard, Docker, VMs and Apps several times. Scroll the catalog, open Details and use your installed integrations. Check for lag, clipping, unexpected hover borders and repeated badges.
3. Switch settings tabs at normal and narrow widths. Try a different font, palette and scene. Save in one tab, then try saving an older edit in a second tab. It should ask you to reload and keep the first save.
4. Set a day/night switch a few minutes ahead. Watch another page and refresh a private login window after the scheduler runs. Check that reduced motion stays on. On an eligible holiday, verify that the holiday takes priority. Restore your preferred schedule afterward.
5. If you have a spare image slot, try a public test image. Save a built-in scene before removing it. Check the snapshot details and preview a valid saved appearance. Confirm the schedule and profile library are intact.
6. Check native login in a private window with login styling off. Re-enable it and confirm the sign-in controls work. Check the [recovery bypass](https://github.com/alexphillips-dev/Crimson-Core/wiki/Recovery#open-settings-without-styling) and restore your preferred settings.
7. Try Sidebar and Icons only. Check plugin icons, keyboard focus and the drawer at phone width. Switch back to Unraid default and reload. Verify the native links and utility actions.
8. Change the system appearance while using Follow system. Check text and control borders in both modes. If using FolderView Plus, enter and leave native comparison and check inherited folder colors on Docker and VMs.
9. Run the [Docker or VM comparison](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance#measure-docker-and-vms-dev). With the page visible, compare active graphics work with the same view after the idle delay. Confirm artwork pauses and resumes on interaction. Repeat on the login screen in a private window.
10. Pause styling in one signed-in browser. Confirm another session stays themed. Resume styling and check your saved look.
11. With an unsaved color change, press Enter in a profile name. Confirm the edit stays local. Discard it and check that the saved look returns.
12. In **Crimson Core Login**, use **Refresh saved design**, verify the schedule and check the resulting sign-in page in a private window.

Report any failure with the step, expected result and a redacted screenshot. Keep credentials, server details and uploaded files private.
