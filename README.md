<p align="center">
  <img alt="Crimson Core — Unraid WebGUI theme" src="banner.png" width="100%">
</p>

<p align="center">
  <a href="docs/INSTALL.md"><img alt="Unraid 7.2.0 or later" src="https://img.shields.io/badge/Unraid-7.2.0%2B-ba162c?style=flat-square&amp;logo=unraid&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/releases"><img alt="Latest stable release" src="https://img.shields.io/github/v/release/alexphillips-dev/Crimson-Core?label=stable&amp;style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/releases"><img alt="Release asset downloads" src="https://img.shields.io/github/downloads/alexphillips-dev/Crimson-Core/total?label=downloads&amp;style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/actions/workflows/ci.yml?query=branch%3Amain"><img alt="Main build validation" src="https://img.shields.io/github/actions/workflow/status/alexphillips-dev/Crimson-Core/ci.yml?branch=main&amp;label=main%20checks&amp;style=flat-square&amp;logo=githubactions&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-ba162c?style=flat-square&amp;logo=opensourceinitiative&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <br>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/tree/dev"><img alt="Development channel" src="https://img.shields.io/badge/channel-dev-ba162c?style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/actions/workflows/ci.yml?query=branch%3Adev"><img alt="Dev build validation" src="https://img.shields.io/github/actions/workflow/status/alexphillips-dev/Crimson-Core/ci.yml?branch=dev&amp;label=dev%20checks&amp;style=flat-square&amp;logo=githubactions&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/issues"><img alt="Open issues" src="https://img.shields.io/github/issues-raw/alexphillips-dev/Crimson-Core?label=issues&amp;style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/alexphillips-dev/Crimson-Core?style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/forks"><img alt="GitHub forks" src="https://img.shields.io/github/forks/alexphillips-dev/Crimson-Core?style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
</p>

Crimson Core brings six animated panoramic headers and seven typography choices to the Unraid WebGUI. It styles existing widgets, disk tables, Docker and VM lists, controls, menus and notifications. It leaves the server's base theme, layout mode, thresholds and workload configuration in place.

[Install](docs/INSTALL.md) · [Offline preview](Crimson-Core-Preview.html) · [Compatibility](docs/INTEGRATION.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Report an issue](https://github.com/alexphillips-dev/Crimson-Core/issues/new/choose)

![Crimson dashboard with sample disks, containers, system and resource data](screenshots/dashboard.png)

*Screenshots show the offline preview with sample data. The maintainer has also [tested the theme on a live Unraid server](docs/VALIDATION.md#live-server-checklist).*

## Install on Unraid 7.2.0 or later

**Stable (Main)**

Check [GitHub Releases](https://github.com/alexphillips-dev/Crimson-Core/releases) for a stable version. Once a stable release is listed, paste this URL into **Plugins → Install Plugin**. If there is no stable release yet, use Dev for testing or try the offline preview.

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/main/crimson-core.plg
```

**Development (Dev)**

To test changes ahead of stable releases, use this URL in **Plugins → Install Plugin**.

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/dev/crimson-core.plg
```

The Plugins row shows **Crimson Core** for stable builds and **Crimson Core - Dev** for development builds. Use **Plugins → Check for Updates** to follow the installed channel. Both use the same settings. See [switching channels and rollback](docs/INSTALL.md#update-and-roll-back) before changing channels.

Refresh the WebGUI after installation. If a conflicting WebGUI theme is installed, Crimson Core pauses and lists it in [settings](docs/INSTALL.md#theme-conflicts). Otherwise, Crimson Core turns on automatically on first install with the Crimson palette, Signal tower artwork, Monospace, standard spacing and plugin integration. Customize the theme under **Settings → User Utilities → Crimson Core (Theme)**. Updates and reinstalls keep your preferences, including a disabled theme.

**Recovery shortcut** — Visit `/Settings/CrimsonCore?crimson-core=off` on your server and choose **Restore native theme**. For persistent recovery, run `touch /boot/config/plugins/crimson-core/DISABLE` in the terminal and reload. See the [recovery guide](docs/INSTALL.md#disable-or-recover) before removing the file.

## Try the theme offline

Download [Crimson-Core-Preview.html](Crimson-Core-Preview.html) and open it locally in a browser. Try Dashboard, [Main](screenshots/main.png), Docker, VMs, Apps and **Crimson Core (Theme)**. The preview makes no requests to your server. Reload to reset it.

## Appearance and behavior

All eleven [built-in navigation tabs](docs/SELECTORS.md#navigation-icons) have SVG icons in the top bar and sidebar. Each icon follows its label's color as you change palettes, hover or move keyboard focus. Third-party tabs keep their own icons.

| Option | Effect |
| --- | --- |
| Color palette | Choose Crimson, Obsidian, Amber, Emerald, Teal, Cobalt, Violet, Rose, Frost or Custom. Use the picker or type a six-digit hex value. Very dark accents automatically lighten. The original selection stays saved. The settings panel and sample update immediately. When the theme is active, the page and its banner also preview the selected colors. |
| Surface style | Classic keeps familiar edges. Modern adds rounded panels and shadows. Glass uses translucent surfaces and limits live blur to overlays, menus and dialogs. Terminal uses sharp corners and outlined panels. |
| Background | Plain by default. Choose radial lighting, a grid, film grain, floating particles, scanlines, a vignette or OLED black. |
| App Store cards | With plugin integration on, choose Classic, Enhanced (default) or Glass. Community Applications (stable and beta) and Modern App Store automatically use the same palette and fonts. |
| Advanced typography | Choose separate heading, number and code fonts. Set body weight and adjust text scale from 90% to 120% on supported surfaces. |
| Artwork and effects | Adjust brightness, saturation, opacity and glow intensity. Add a vignette or light below the header. Toggle interactive transitions and reduced motion. Unraid controls meter movement even with Interactive effects on. |
| Header artwork | Choose Signal tower, Socket 318, Relay array, Core reactor, Deep orbit, Red horizon or **Use Custom banner**. The six scenes hide at 850 px and below. To show your own image, enable **Show banner** in Unraid’s **Settings → Display Settings** and upload it under **Custom banner**. |
| Holidays | Off by default. Automatically use a special palette and panoramic banner on the holiday itself. Your everyday selections stay saved. |
| Animated artwork | Animate the selected panorama and its foreground. Preview changes in the sample and active header. |
| Animation intensity | Subtle (default), Cinematic or Dynamic. Higher settings make the movements and lighting more pronounced. |
| Animation speed | Slow, Normal (default) or Fast. |
| Atmospheric particles | Show drifting dust, sparks or shooting stars. Enabled by default. |
| Show Crimson Core title | The title starts off. Turn it on to show the lettering alongside the artwork above 1120 px. |
| Typography | Choose Monospace, Unraid default, Oxanium, Space Grotesk, JetBrains Mono, System UI or Serif. The wordmark keeps its original lettering. |
| Compact spacing | Reduce spacing in dashboard headings, disk rows and titles. |
| Glow, scanlines and signal flicker | All three effects start on. The operating system's reduced-motion setting takes priority. |
| Plugin integration | Declare the active theme to FolderView Plus and style selected companion plugin surfaces. |

You can keep **Interactive effects** enabled while using the native Dashboard meter animations. See the [performance comparison](docs/PERFORMANCE.md) for the measured changes and test conditions.

The Apps preview includes a searchable sample catalog and local details dialog. Community Applications cards use compact SVG badges for status, publisher and warnings. The gold Spotlight badge shows the original month and year. Classic keeps the badges compact, Enhanced adds rounded edges and Glass adds translucent highlights. On Unraid, Community Applications and the optional Modern App Store provide their own content and actions. See [plugin integration](docs/INTEGRATION.md) for coverage and limitations.

![Enhanced App Store cards with the Crimson palette and sample data](screenshots/apps.png)

![All six panoramic headers with the Crimson Core title alternately shown and hidden](screenshots/artwork.png)

For a still banner, switch off both **Animated artwork** and **Signal flicker**. Reduced motion pauses both automatically. Motion pauses in hidden tabs. Setting artwork opacity to zero stops the animation and flicker and hides the header glow. Raising opacity brings back your selected effects.

Mix any illustration with any palette and typeface under **Settings → User Utilities → Crimson Core (Theme)**. The panorama and optional title follow your palette. Health indicators keep their status colors. **Discard** restores the saved selection. **Save changes** applies it across the WebGUI.

Pressing Enter in the custom hex field saves your changes. Controls lock briefly while the server responds. If another tab saved newer preferences, reload and reapply your edits. The **Restore native theme** button keeps the latest compatible appearance settings. If the saved format is unreadable or newer than this version, Crimson Core [backs up the original file](docs/INSTALL.md#disable-or-recover) before replacing it.

![Appearance controls in the offline preview](screenshots/settings.png)

## Login screen

New installations start with **Theme the login screen** checked and **Signal lake** selected. Updates keep your saved preference. To return to Unraid’s standard sign-in page, open **Settings → User Utilities → Crimson Core (Theme) → Login screen**, clear **Theme the login screen** and save.

![Signal lake login design with the smoked glass panel](screenshots/login.png)

Use **Expand preview** to watch ripples spread across Signal lake, follow the dish as it transmits in Lunar relay, or track the moons along the rings in Deep orbit. You can also choose Core reactor, Neon horizon or Socket 318. Position the panel on the left, center or right, then choose Smoked glass, Solid or Terminal.

Turn off **Animate background** to keep a still illustration without changing header motion. Your palette and reduced motion preference carry over. The preview uses a sample form. Unraid supplies the actual controls.

## Holidays

Open **Settings → User Utilities → Crimson Core (Theme)**, switch on **Holidays** and select **Save changes**. The calendar follows the server’s local date. The offline preview uses your browser’s date. The holiday artwork and colors only appear on their dates and have no manual selection controls.

On a holiday the page starts directly with the seasonal colors and artwork, even while animations load. The usual palette and artwork controls show your saved choices and stay locked. Switch off **Holidays** to return immediately, then save to keep it off. Other preferences, including reduced motion, continue to apply. Open WebGUI pages switch at midnight. The themed login screen follows the same [calendar](docs/ARTWORK.md#holiday-calendar) with 19 holidays and one shared-date design. Allow up to a minute for the scheduled check and refresh an already open login screen to see the change.

## Boundaries

- The standard WebGUI header loads local styles through Unraid's Buttons hook. Artwork and bundled fonts load locally. There is no telemetry.
- [Login styling](docs/INSTALL.md#login-styling) adds a removable CSS block to the RAM copy of Unraid’s case stylesheet and schedules a local check. Unraid retains control of authentication, SSO, password setup and recovery. Standalone apps and isolated windows keep their own appearance.
- Every installer embeds the runtime files. Development builds check `dev` and stable builds check `main`. See [build and release](docs/RELEASE.md).
- Crimson Core locks its enable switch until you uninstall all detected conflicting themes and refresh. You can still save appearance preferences while paused.

## Project guide

| Path | Contents |
| --- | --- |
| [src](src) | Installable WebGUI pages, PHP, CSS, JavaScript and local artwork |
| [scripts](scripts) | Reproducible plugin build, preview generator and validation runner |
| [preview](preview) | Offline demo source and sample content |
| [tests](tests) | Isolated lifecycle, PHP, browser and FolderView Plus checks |
| [First stable release notes](docs/FIRST_RELEASE.md) | Feature highlights, first-install defaults and limitations. Main links in these notes apply after publication. |
| [Testing](docs/VALIDATION.md) | Live testing and automated coverage |
| [Contributing](CONTRIBUTING.md) | Local setup and pull request checklist |
| [Native view notes](docs/SELECTORS.md) | Selector baseline and checks after an Unraid update |
| [Distribution](docs/RELEASE.md) | Development workflow, release tags and Community Applications |
| [Artwork notes](docs/ARTWORK.md) | Profile sources, palette and attribution |

For help, see [troubleshooting](docs/TROUBLESHOOTING.md) or [open an issue](https://github.com/alexphillips-dev/Crimson-Core/issues/new/choose). Please [report vulnerabilities privately](.github/SECURITY.md).

Crimson Core is an independent community project. The plugin code is available under the [MIT License](LICENSE). See [artwork and font credits](docs/ARTWORK.md#credits-and-reuse).
