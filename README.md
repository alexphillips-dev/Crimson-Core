<p align="center">
  <a href="https://github.com/alexphillips-dev/Crimson-Core/wiki"><img alt="Crimson Core — Unraid WebGUI theme" src="banner.png" width="100%"></a>
</p>

<p align="center">
  <a href="https://github.com/alexphillips-dev/Crimson-Core/wiki/Installation"><img alt="Unraid 7.2.0 or later" src="https://img.shields.io/badge/Unraid-7.2.0%2B-ba162c?style=flat-square&amp;logo=unraid&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/releases/latest"><img alt="Latest stable release" src="https://img.shields.io/github/v/release/alexphillips-dev/Crimson-Core?label=stable&amp;style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/releases"><img alt="Release asset downloads" src="https://img.shields.io/github/downloads/alexphillips-dev/Crimson-Core/total?label=downloads&amp;style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/actions/workflows/ci.yml?query=branch%3Amain"><img alt="Main build validation" src="https://img.shields.io/github/actions/workflow/status/alexphillips-dev/Crimson-Core/ci.yml?branch=main&amp;label=main%20checks&amp;style=flat-square&amp;logo=githubactions&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/wiki/Design-and-Credits#credits-and-reuse"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-ba162c?style=flat-square&amp;logo=opensourceinitiative&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <br>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/wiki"><img alt="Crimson Core wiki" src="https://img.shields.io/badge/wiki-guides-ba162c?style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/wiki/Releases"><img alt="Development channel" src="https://img.shields.io/badge/channel-dev-ba162c?style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/actions/workflows/ci.yml?query=branch%3Adev"><img alt="Dev build validation" src="https://img.shields.io/github/actions/workflow/status/alexphillips-dev/Crimson-Core/ci.yml?branch=dev&amp;label=dev%20checks&amp;style=flat-square&amp;logo=githubactions&amp;logoColor=fff0e8&amp;labelColor=1b0b11"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/issues"><img alt="Open issues" src="https://img.shields.io/github/issues-raw/alexphillips-dev/Crimson-Core?label=issues&amp;style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/alexphillips-dev/Crimson-Core?style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
  <a href="https://github.com/alexphillips-dev/Crimson-Core/forks"><img alt="GitHub forks" src="https://img.shields.io/github/forks/alexphillips-dev/Crimson-Core?style=flat-square&amp;logo=github&amp;logoColor=fff0e8&amp;labelColor=1b0b11&amp;color=ba162c"></a>
</p>

Crimson Core themes the signed-in Unraid WebGUI. [Crimson Core Login](#login-screen) provides optional sign-in artwork as a separate plugin. Dark is the default. Choose light mode, follow your device or schedule automatic switching. Pair animated panoramas with nine palettes or your own accent color, then choose fonts, panel styles and motion settings. The theme extends to the Dashboard, disk tables, Docker and VM lists, Apps, menus and notifications. Unraid keeps your base theme, layout mode, thresholds and workload settings.

[Install](https://github.com/alexphillips-dev/Crimson-Core/wiki/Installation) · [Screenshots and offline preview](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery) · [Browse the wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Compatibility](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility) · [Troubleshooting](https://github.com/alexphillips-dev/Crimson-Core/wiki/Troubleshooting) · [Report an issue](https://github.com/alexphillips-dev/Crimson-Core/wiki/Reporting-Issues)

[![Crimson dashboard with sample disks, containers, system and resource data](screenshots/dashboard.png)](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery)

*Screenshots show the offline preview with sample data. The maintainer [tested the original release on a live Unraid server](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing#live-server-checklist).*

## Install on Unraid 7.2.0 or later

### Stable (Main) · Recommended

For everyday use, open **Plugins → Install Plugin** and paste the Main URL below. Select **Install** to get the [latest stable release](https://github.com/alexphillips-dev/Crimson-Core/releases/latest).

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/main/crimson-core.plg
```

### Development (Dev)

Paste each URL separately into **Plugins → Install Plugin**. If you’re upgrading from the combined plugin, **update Core first**. This restores Unraid’s native sign-in page and preserves your previous login design for the optional companion.

**Crimson Core · Dev** — Themes the signed-in WebGUI.

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/dev/crimson-core.plg
```

**Crimson Core Login · Dev (optional)** — Adds [animated sign-in artwork](#login-screen) and holiday scenes. Requires the primary Crimson Core plugin.

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/dev/crimson-core-login.plg
```

Use Dev for both plugins while testing them together. The current Main release already includes login styling. Remove the companion before returning to a combined release. See the [migration steps](docs/INSTALL.md#login-styling).

### Updates and recovery

Core and Login share one editor and update independently through **Plugins → Check for Updates**. The Plugins page shows **Crimson Core** for stable builds and **Crimson Core - Dev** for development builds. Both Core channels share the same saved preferences. See the [installation guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Installation) for local files and [switching channels and rollback](https://github.com/alexphillips-dev/Crimson-Core/wiki/Updates-and-Removal#switch-channels) before changing channels. If an older build cannot read newer preferences, it leaves the file in place and uses the native theme. Reinstall a compatible build to resume those preferences.

Refresh the WebGUI after installation. If a conflicting WebGUI theme is installed, Crimson Core pauses and lists it in [settings](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility#conflicting-webgui-themes). Otherwise, Crimson Core turns on automatically on first install with the Crimson palette, Signal tower artwork, Monospace, standard spacing and Enhanced Apps cards. Customize the theme under **Settings → User Utilities → Crimson Core (Theme)**. Updates and reinstalls keep your preferences, including a disabled theme.

**Recovery shortcut** — Visit `/Settings/CrimsonCore?crimson-core=off` on your server and choose **Restore native theme**. For persistent recovery, run `touch /boot/config/plugins/crimson-core/DISABLE` in the terminal and reload. See the [recovery guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Recovery) before removing the file.

**Pause in this browser** temporarily restores the native WebGUI for your signed-in session. Reload other tabs to see the change. Choose **Resume Crimson Core** or sign out to end the pause. Other browsers, server preferences and the login screen stay unchanged.

## Customize your workspace

Open **Colors → Appearance** to choose **Dark**, **Light**, **Follow system** or **Scheduled**. Follow system uses each device’s appearance. Scheduled uses Unraid’s clock, with light mode from 07:00 to 19:00 by default. You can change both times. The [appearance settings](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance#light-and-dark-mode-on-dev) work with any palette, including custom accents and holidays.

The [settings editor](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance) uses the full WebGUI content width. Each of its 13 searchable tabs shows its own settings. [Overview quick links](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance) open any of the other 12 tabs. Edits stay in place when you switch tabs. Compare eight preview views, undo or redo changes, reset individual controls and compare with the native layout. Start with a preset, save up to ten looks and switch by server time or device appearance. Export a look as JSON or keep a palette and motion preference in one browser.

- Open an artwork gallery to browse by category, mark favorites on this browser and compare the banner with its sign-in scene. Check framing on desktop, ultrawide and phone screens. Hover animations are optional.
- Choose from 16 header scenes, seven presentation styles and 15 built-in type choices. [Rotate scenes or upload your own images](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance).
- [Name a three-color palette, upload a background or bring your own fonts](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance#personalization-on-dev). Uploads are stored on the server immediately. Keep originals and use **Save changes** to apply the selections.
- Fine-tune individual colors, high contrast, widget spacing, alternating rows, backgrounds and [companion styling](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility). Choose a holiday region and exclude individual dates.
- Try Lightweight effects for less motion. Use **Advanced** for diagnostics and recovery snapshots. [Measure Docker or VM loading](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance#measure-docker-and-vms-dev) or compare three native and three themed visits. See the performance grade, percentage changes and largest delay alongside row counts, long tasks and FolderView activity. Download the comparison without exporting your theme preferences.

Use **Live preview** to check Dashboard graphs and CPU and memory thresholds, Main drive temperatures and Used and Free meters, or Docker and VM rows. The readings are examples. **Compare saved settings** groups your edits by section and shows the saved and draft values. A dot beside a tab means a setting differs from its default, even after you save. Use **↺** for a single control or **Reset** for the section.

On Users, press `/` to search the native tiles and Escape to clear the filter. Turn off **Layout → Search users** to hide the search box.

Crimson Core follows Unraid’s Spanish or Simplified Chinese language selection. Other languages use English. The editor understands translated labels and English control names from the guides. Switching languages leaves saved profiles and theme choices intact. The standalone offline preview is in English.

Crimson Core checks for stale edits and image replacements, shows when recovery snapshots were saved and reuses scenery in animated headers. See the [performance checks](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance) and the [live server checklist](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing#live-server-checklist).

[![Overview quick links in the Emerald palette](screenshots/overview.png)](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance)

**Upgrading from 2026.12.25.05?** Your preferences carry forward. Back up `/boot/config/plugins/crimson-core/` privately before upgrading if you might roll back. The first release cannot read the expanded settings after you save them.

## Try the theme offline

Download **Crimson-Core-Preview.html** from the [gallery](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery) and open it locally in a browser. Try Dashboard, [Main](screenshots/main.png), Docker, VMs, Apps and **Crimson Core (Theme)**. The preview makes no requests to your server. Reload to reset it.

## Appearance and behavior

[Colors, fonts and layout](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance) · [Header artwork](https://github.com/alexphillips-dev/Crimson-Core/wiki/Header-Artwork) · [Apps and badges](https://github.com/alexphillips-dev/Crimson-Core/wiki/Apps)

Choose **Layout → Navigation** to keep **Unraid default**, open a labeled **Sidebar** or show **Icons only**. The button above the tasks switches between the two sidebar views. On phones and small tablets the same button opens a drawer. The change takes effect immediately and stays in this browser. [Navigation controls and shortcuts](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance#sidebar-navigation-on-dev)

[![The optional sidebar in the offline Dashboard preview](screenshots/sidebar.png)](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery)

All eleven [built-in navigation tabs](https://github.com/alexphillips-dev/Crimson-Core/wiki/WebGUI-Reference#navigation-icons) have SVG icons in the top bar and sidebar. Each icon follows its label's color as you change palettes, hover or move keyboard focus. Third-party tabs keep their own icons.

| Option | Effect |
| --- | --- |
| Color palette | Choose Crimson, Obsidian, Amber, Emerald, Teal, Cobalt, Violet, Rose, Frost or Custom. Keep Custom for one accent or select **Edit three colors** to name a second palette and set its border, accent and secondary accent. Use the picker or type a three- or six-digit hex value. Very dark accents automatically lighten. The original selection stays saved. The settings panel and sample update immediately. When the theme is active, the page and its banner also preview the selected colors. |
| Surface style | Classic keeps familiar edges. Modern adds rounded panels and shadows. Glass uses translucent surfaces and limits live blur to overlays, menus and dialogs. Terminal uses sharp corners and outlined panels. Carbon, Midnight, Minimal, Industrial, OLED and Frosted work with any palette. Frosted uses a static finish. |
| Colors and spacing | **Colors** adjusts border intensity, surface tint, accent saturation and the four status colors. Contrast correction protects text. **Layout** controls shadows, corner radius and base spacing. Compact spacing overrides base spacing while enabled. |
| Dashboard widgets | Choose Gradient, Classic, Minimal or Monochrome charts. Set accent line placement, warning highlights and separate CPU and memory thresholds under **Layout**. These thresholds affect only the display and stay on this server. |
| Main devices | Read and write counters use separate colors. Idle values recede and nonzero errors stand out. XFS, ZFS, Btrfs and ext4 labels keep encryption icons accessible. A thin line follows the reported parity percentage. These live details share the temperature and capacity controller. Turning both displays off leaves the native counter and filesystem text. |
| Docker and virtual machines | **Layout** lets you turn off icon backgrounds and compact network labels independently. Status badges follow the native state icons. FolderView retains control of its group layout and actions. |
| Background | Plain by default. **Match selected artwork** follows the active header, including rotations and holiday changes. Choose radial lighting, a grid, film grain, floating particles, scanlines, a vignette, OLED black, Blueprint, Circuit board, Topography, Hexagons, Carbon fiber, Starfield, Gradient mesh or Data rain. You can also upload a PNG, JPEG or WebP for the signed-in WebGUI and adjust opacity. The Background tab previews changes immediately. Use **Expand preview** to see the pattern across the window before saving. |
| App Store cards | With plugin integration on, choose Enhanced (default), Compact, Glass, Minimal, Terminal or Native. Community Applications (stable and Next beta) and Modern App Store automatically use the same palette and fonts. |
| Storage capacity display | Under **Colors**, preview Slim meters, Numbers only, Gradient meters, Minimal or Native. Main keeps Used neutral and highlights Free against Unraid’s drive limits by default. Switch to custom percentages or add a low-space warning in GB based on the displayed Free value. Hover over a meter for details. Dashboard uses the utilization Unraid supplies. Text-only displays stay intact. These choices never change server alerts. |
| Temperature display | In **Colors**, preview drive, CPU, motherboard and GPU readings. Choose **Thermal spectrum**, **Status only**, **Theme accent** or **Native**. Main and Dashboard use Unraid’s drive limits and per-device overrides when available. NVMe readings fall back to SSD limits. The default visual bands are 75/90 °C for CPU and GPU and 55/70 °C for the motherboard. Custom limits change the colors only. Unraid still controls alerts and units. |
| Browser appearance | Under **Colors**, turn on **Header appearance switch** for a ◐ control beside Unraid’s quick actions. Choose Light, Dark or Follow system for this browser. Other open themed tabs follow the change. The switch stays hidden in native comparison and recovery views. Resume saved appearance restores the server’s selection and schedule. The switch leaves the holiday palette, profile, login screen and other browsers alone. |
| Device fonts | Enter a family name under **Typography → Device font family** and select **Device font** for body, headings, numbers or code. The name is saved with the theme. Each device uses its local copy or falls back to the system font. |
| Advanced typography | Upload one or more WOFF2, WOFF, TTF or OTF fonts with no fixed count limit. Preview them in the Body typeface gallery or choose them from the dropdown for body text, headings, numbers and code. Set body weight and adjust text scale from 90% to 120% on supported surfaces. |
| Artwork and effects | Adjust brightness, saturation, opacity and glow intensity. Add a vignette or light below the header. Toggle interactive transitions and reduced motion. Unraid controls meter movement even with Interactive effects on. |
| Header artwork | Choose from 16 panoramic scenes, rotate favorites, upload an image or select **Use Custom banner**. To show your own image, enable **Show banner** in Unraid’s **Settings → Display Settings** and upload it under **Custom banner**. The theme also respects your header text, secondary text and background colors. |
| Holidays | Off by default. Automatically use a special palette, panorama and optional companion login background on the holiday itself. Your everyday selections stay saved. |
| Animated artwork | Animate the selected panorama and its foreground. Preview changes in the sample and active header. |
| Animation intensity | Subtle (default), Cinematic or Dynamic. Higher settings make the movements and lighting more pronounced. |
| Animation speed | Slow, Normal (default) or Fast. |
| Atmospheric particles | Show drifting dust, sparks or shooting stars. Enabled by default. |
| Show Crimson Core title | The title starts off. Turn it on to show the lettering alongside the artwork above 1120 px. |
| Typography | Choose Monospace, Unraid default, Oxanium, Space Grotesk, JetBrains Mono, System UI, Serif, Inter, IBM Plex Sans, IBM Plex Mono, Fira Code, Rajdhani, Orbitron, Source Sans 3 or Exo 2. The wordmark keeps its original lettering. |
| Compact spacing | Reduce spacing in dashboard headings, disk rows and titles. |
| Glow, scanlines and signal flicker | All three effects start on. The operating system's reduced-motion setting takes priority. |
| Plugin integration | Manage 50 switches across nine groups. Filter by **Installed**, **All supported** or **Needs attention**, open a detected plugin and adjust its styling. Enable **Disk Location** for automatic label contrast on Dashboard bays. See [compatibility and FolderView editions](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility). |

You can keep **Interactive effects** enabled while using the native Dashboard meter animations. See the [performance comparison](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance) for the measured changes and test conditions.

Select **App Store cards** in Settings to compare layouts with sample apps. Enhanced puts the title next to the icon and keeps the summary above the action bar. Native keeps the original layout and theme colors. Existing Classic card preferences carry over to Native. The offline Apps tab also has a style selector, search, and a sample details dialog. SVG badges identify status, publishers and warnings. The gold Spotlight badge shows the original month and year. On Unraid, Community Applications and the optional Modern App Store provide their own content and actions. See [plugin integration](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility) for coverage and limitations.

[![Enhanced App Store cards with the Crimson palette and sample data](screenshots/apps.png)](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery)

[![Examples of the panoramic headers with the Crimson Core title alternately shown and hidden](screenshots/artwork.png)](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery)

For a still banner, switch off both **Animated artwork** and **Signal flicker**. Reduced motion pauses both automatically. Motion pauses in hidden tabs. Setting artwork opacity to zero stops the animation and flicker and hides the header glow. Raising opacity brings back your selected effects.

**Performance → [Artwork frame rate](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance#artwork-frame-rate-dev)** lets you choose Adaptive, 15 fps, 30 fps or Display rate. Adaptive targets 30 fps on typical screens and 15 fps on large or high-density displays. The login screen has its own rate. Choose **Follow WebGUI** on the Login screen tab to link them.

**Performance → Pause motion when idle** pauses decorative motion after one minute by default. Choose 30 seconds, 1, 5 or 15 minutes, or Never. Move the pointer, scroll, tap or press a key to resume in the WebGUI. The login idle timer is separate. Click or tap the login screen to restart its animation. See the [performance guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance#pause-motion-when-idle-dev).

Mix any illustration with any palette and typeface under **Settings → User Utilities → Crimson Core (Theme)**. The panorama and optional title follow your palette unless you select Original colors for the artwork. Health indicators keep their status colors. **Discard** restores the saved selection. **Save changes** applies it across the WebGUI.

Pressing Enter in the custom hex field saves your changes. Controls lock briefly while the server responds. If another tab saved newer preferences or replaced an image you just selected, reload, check the stored image and reapply your edits. The editor warns when your combined settings exceed the storage limit. If you have unsaved changes, **Restore native theme** asks before discarding them. It keeps the latest compatible appearance settings saved on the server. If the saved format is unreadable or newer than this version, Crimson Core [backs up the original file](https://github.com/alexphillips-dev/Crimson-Core/wiki/Recovery) before replacing it.

[![Appearance controls in the offline preview](screenshots/settings.png)](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery)

### Native pages

- Dashboard keeps the original tiles and headings. Storage meters, CPU cores, VM readings and share rows adjust to the space in each tile.
- On Main, Modern, Glass and Terminal group Array Operation controls visually. Classic keeps the original layout. Unraid still owns button actions, progress and warnings.
- On Docker and VMs, a status message appears if the list takes more than half a second. It updates at three and ten seconds, then clears when results arrive or after 30 seconds. This message never retries a request. VM disclosure arrows follow the native detail rows.
- The Apps category pane and search field adapt to compact and expanded navigation. The native File Manager keeps a fixed-width editor regardless of the selected body font.

### Docker port hints

Expand **Show docker allocations** to search by container, network, IP address or port. A search for `8081` also finds the range `8080-8085`. Sort the matches and check highlighted overlaps against the running container and protocol before changing a mapping.

When adding or editing a container from Docker or Apps, look for a green check beside a host port when no conflict is detected. A red cross explains what needs attention. Amber means a mapping or an incomplete check needs review. An existing bridge or host mapping can also show amber if another process might own its port. [How port checks work](https://github.com/alexphillips-dev/Crimson-Core/wiki/WebGUI-Reference#docker-port-hints) covers networks and timing.

## Login screen

Core never installs the companion automatically. Use the [Dev installer links](#development-dev) above or open **Settings → User Utilities → Crimson Core (Theme) → Login screen** and choose **Copy URL**. Paste the URL into **Plugins → Install Plugin** and select **Install**. Reload Settings to see the login controls and live preview in that same tab.

Use **Save changes** to apply your WebGUI and login edits together. The preview follows your current palette, calendar and holiday exclusions. **Restore native login** turns off sign-in styling while keeping the WebGUI theme. Keep a signed-in tab open while checking the result in a private window.

Login needs Core. If you install Login first, it waits for Core. Removing Core restores native sign-in and stops the login schedule. Your preferences and uploaded image are kept for reinstallation. On first install, Login imports compatible settings from the combined version. New designs start with Signal lake.

[![Signal lake login design with the smoked glass panel](screenshots/login.png)](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery)

Switch between **Desktop**, **Ultrawide** and **Phone** to check the framing. **Artwork only** hides the sample panel, and **Expand** opens the selected view at a larger size. These controls only affect the preview. Uploaded images keep their original orientation even when you move the sign-in panel to the right.

Watch ripples spread across Signal lake, follow the dish as it transmits in Lunar relay, or track the moons along the rings in Deep orbit. Choose from 16 scenes, match timed header rotation or upload a still image. The preview follows the server clock and holiday overrides. Use only artwork suitable for public display before sign-in. Position the panel on the left, center or right, then choose Smoked glass, Solid or Terminal.

**Login screen** gives all 16 built-in scenes and 57 holiday scenes their own movement. New installations start with **Cinematic**, **Adaptive** and a five-minute login idle timer. Upgrades follow your existing WebGUI rate and timer until you change them. You can switch scenery, particles, lights, reflections and occasional events on or off independently. Choose **Subtle** on lower-powered devices. For the original SVG animations as well, select **Display rate** with Cinematic, Dynamic or Maximum.

**Holiday login intensity** can follow your regular login setting or use a seasonal intensity. Setting **Holiday motion** to **Still** stops both the holiday header and login scene.

Use [Background dimming](https://github.com/alexphillips-dev/Crimson-Core/wiki/Login-Screen) to darken the scene by up to 75%. Turn off **Animate background** to keep a still illustration without changing header motion. Your palette and reduced motion preference carry over. The preview uses a sample form. Unraid supplies the actual controls.

## Holidays

Open **Settings → User Utilities → Crimson Core (Theme) → Holidays**. Choose one of 31 countries or **International**, then select a local area where available. The [holiday calendar](https://github.com/alexphillips-dev/Crimson-Core/wiki/Holiday-Themes#holiday-calendar) includes 185 areas across nine countries and 57 pairs of animated banners and sign-in backgrounds. Watch the wheel turn over the waterfront on New Year’s Day, the windmill spin at harvest or bats sweep past the haunted house on Halloween. Related regional dates share scenes.

- Browse months and years, filter upcoming or skipped dates and use **Preview** to see a holiday header. **Today** returns to your current theme. Previewing a date never activates it.
- Switch off individual occasions or groups of dates. **Advanced calendar settings** lets you choose actual or observed dates, both, and the duration of multi-day celebrations. Individual overrides take priority over category defaults.
- Turn on **Holidays** and save to enable automatic switching. It follows the server’s local date. The offline demo uses the browser’s clock. The holiday temporarily takes over the palette and artwork while your usual choices stay saved.

The calendar contains selected illustrated occasions. Some future dates have limited coverage. See the [calendar notes](docs/ARTWORK.md#holiday-calendar) for details. Open WebGUI pages update at midnight. Allow up to a minute for login synchronization and refresh an already open login screen.

## Compatibility and privacy

- The standard WebGUI header loads local styles through Unraid's Buttons hook. Artwork and bundled fonts load locally. There is no telemetry.
- The optional companion’s [login styling](https://github.com/alexphillips-dev/Crimson-Core/wiki/Login-Screen) adds a removable CSS block to the RAM copy of Unraid’s case stylesheet and schedules a local check. Unraid retains control of authentication, SSO, password setup and recovery. Standalone apps and isolated windows keep their own appearance.
- Each installer fetches its own versioned archive. Plugin Manager checks the SHA-256 digest and caches it on flash for boot. Development builds check `dev` and stable builds check `main`. See [build and release](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow).
- Crimson Core locks its enable switch until you uninstall all detected conflicting themes and refresh. You can still save appearance preferences while paused.

Start a fresh comparison after an update or a change to the appearance, viewport or sidebar. Measurements from a different rendering setup, including a different header scene or background, are excluded from current results. Diagnostics distinguish page recovery, browser pause and server-wide bypass. Clear or replace the measurements and reopen the diagnostics preview before sharing it.

Under **Advanced → Theme health → Report an issue**, preview the diagnostics and choose the matching GitHub form. Opening a form does not attach diagnostics or submit a report. Review any information you choose to share.

## Project guide

| Path | Contents |
| --- | --- |
| [Host simulation guide](docs/HOST-SIMULATION.md) | Compare saved Docker, VM and FolderView state in isolated test runs |
| [src](src) | Installable WebGUI pages, PHP, CSS, JavaScript and local artwork |
| [scripts](scripts) | Reproducible plugin build, preview generator and validation runner |
| [preview](preview) | Offline demo source and sample content |
| [tests](tests) | Isolated lifecycle, PHP, browser and FolderView checks |
| [First stable release notes](https://github.com/alexphillips-dev/Crimson-Core/wiki/Releases#first-stable-release-highlights) | Features, defaults, installation and recovery for the first stable release. |
| [Testing](https://github.com/alexphillips-dev/Crimson-Core/wiki/Testing) | Live testing and automated coverage |
| [Contributing](https://github.com/alexphillips-dev/Crimson-Core/wiki/Contributing) | Local setup and pull request checklist |
| [Native view notes](https://github.com/alexphillips-dev/Crimson-Core/wiki/WebGUI-Reference) | Selector baseline and checks after an Unraid update |
| [Distribution](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow) | Development workflow, release tags and Community Applications |
| [Artwork notes](https://github.com/alexphillips-dev/Crimson-Core/wiki/Design-and-Credits) | Profile sources, palette and attribution |

For help, see [troubleshooting](https://github.com/alexphillips-dev/Crimson-Core/wiki/Troubleshooting) or [open an issue](https://github.com/alexphillips-dev/Crimson-Core/wiki/Reporting-Issues). Please [report vulnerabilities privately](https://github.com/alexphillips-dev/Crimson-Core/wiki/Reporting-Issues#security).

Crimson Core is an independent community project. The plugin code is available under the [MIT License](LICENSE). See [artwork and font credits](https://github.com/alexphillips-dev/Crimson-Core/wiki/Design-and-Credits#credits-and-reuse).
