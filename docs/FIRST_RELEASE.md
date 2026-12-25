**2026.12.25.05 is the first stable release of Crimson Core for Unraid 7.2.0 and later.** It brings a customizable dark theme to the WebGUI, the sign-in screen and supported plugins. Try a complete look in the [interactive offline preview](https://github.com/alexphillips-dev/Crimson-Core/wiki/Gallery) before installing anything.

![Crimson Core Dashboard with sample disks and system readings](https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/v2026.12.25.05/screenshots/dashboard.png)

## Install Stable

Open **Plugins → Install Plugin**, paste the Main installer URL and select **Install**.

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/main/crimson-core.plg
```

Refresh the WebGUI and open **Settings → User Utilities → Crimson Core (Theme)**. Saved changes apply to everyone using the server.

- **On a fresh installation**, Crimson Core starts with the Crimson palette, Classic surfaces, a plain background, Monospace text and standard spacing. Signal tower fills the header. Signal lake appears behind a smoked glass login panel on the left.
- **Motion and effects** start with Subtle animation at Normal speed, atmospheric particles, accent glow, CRT scanlines and signal flicker. The header title, compact spacing and Holidays start off. Plugin integration is enabled with Enhanced Apps cards.
- **Coming from Dev?** Both channels share settings. Check the [switching and rollback instructions](https://github.com/alexphillips-dev/Crimson-Core/wiki/Updates-and-Removal#switch-channels) first, especially if your Dev build has a higher version. Stable appears as **Crimson Core** in Plugins and follows Main for updates.

## What you can customize

### WebGUI, color and typography

Apply one look across Dashboard widgets, Main disk tables, Docker and VM lists, settings tiles, menus, dialogs, notifications and the footer. All eleven built-in navigation tabs get SVG icons in the top bar and sidebar. Third-party tabs keep their icons. Health and warning colors retain their meaning.

| Control | Included choices |
| --- | --- |
| Palette | Crimson, Obsidian, Amber, Emerald, Teal, Cobalt, Violet, Rose and Frost. Pick a custom accent or enter a six-digit hex value. Very dark accents are lightened for readability while your original color stays saved. |
| Surface | Classic, Modern, Glass or Terminal. Choose familiar panels, rounded cards, translucent surfaces or sharp outlines. |
| Background | Plain, Radial light, Technical grid, Film grain, Floating particles, Scanlines, Vignette or OLED black. |
| Type | Monospace, Unraid default, Oxanium, Space Grotesk, JetBrains Mono, System UI or Serif. Set headings, numbers and meters, and code and logs independently. |
| Readability | Choose Regular, Medium or Bold, scale text from 90% to 120% on supported surfaces and tighten widget and disk row spacing with Compact spacing. |

The [appearance panel](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance) previews colors on sample data. When the theme is active, the controls, page and header update together. **Discard** restores your saved choices. **Save changes** applies them across the WebGUI. If another tab has saved newer settings, reload before reapplying your edits.

### Six full-width panoramas

Choose **Signal tower**, **Socket 318**, **Relay array**, **Core reactor**, **Deep orbit** or **Red horizon**. The artwork and optional Crimson Core lettering follow your palette. To keep your own uploaded image, enable **Show banner** in Unraid’s Display Settings and select **Use Custom banner** in Crimson Core.

- Choose Subtle, Cinematic or Dynamic movement and Slow, Normal or Fast playback. Add drifting dust, sparks or shooting stars where they suit the scene.
- Adjust brightness, saturation, opacity and glow intensity. Add a vignette or light below the header. Control CRT scanlines and signal flicker separately.
- For a still panorama, turn off **Animated artwork** and **Signal flicker**. The built-in scenes hide at widths of 850 px or less. The optional title appears above 1120 px.

[Explore the header artwork and motion controls](https://github.com/alexphillips-dev/Crimson-Core/wiki/Header-Artwork)

### Login screen

![Signal lake and the sample sign-in panel](https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/v2026.12.25.05/screenshots/login.png)

Use **Expand preview** to see ripples cross Signal lake, a transmission sweep across Lunar relay or moons travel along the rings of Deep orbit. Core reactor, Neon horizon and Socket 318 complete the six login scenes. Choose the login artwork independently of the header.

Place the panel on the left, in the center or on the right. Choose Smoked glass, Solid or Terminal and adjust background dimming from 0% to 75%. The panel centers on narrow screens. You can pause the background independently or disable **Theme the login screen** while keeping the WebGUI theme.

Unraid handles authentication, single sign-on, password setup and recovery. The preview uses a sample form. Keep your current session open and check the [themed sign-in page](https://github.com/alexphillips-dev/Crimson-Core/wiki/Login-Screen) in a private window.

### Holiday themes

One optional **Holidays** switch activates special palettes, panoramic headers and themed login scenes on [19 holidays](https://github.com/alexphillips-dev/Crimson-Core/wiki/Holiday-Themes#holiday-calendar), with a combined design for a shared date. The calendar follows the server’s local date. Holiday designs appear automatically and stay out of the everyday selectors.

The seasonal design loads directly and your usual choices return after the holiday. Open WebGUI pages change at midnight. Allow up to a minute for the login check and refresh an already open login page. Panel layout, motion preferences and a disabled login theme stay in effect.

### Apps and companion plugins

![Enhanced Community Applications cards and badges with sample data](https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/v2026.12.25.05/screenshots/apps.png)

- **Community Applications stable and beta** share the theme’s colors and fonts across search, categories, cards and details. Choose Classic, Enhanced or Glass cards independently of your WebGUI surface style.
- **SVG badges** identify publishers, installation and container states, updates, beta versions, signatures and warnings. Monthly Spotlight keeps its original month and year. A single Dismiss action is centered beneath completed plugin and Apps logs.
- **Modern App Store** gets matching grid, sort and drawer styling. **FolderView Plus** can inherit Crimson Core colors through Auto or Host. Your folder membership, order and actions remain under FolderView Plus control.
- **Appdata Cleanup Plus, ImpactGuard, Parity Check Tuning Plus and Data Volume Monitor** have styling for selected panels and controls. See [Apps and badges](https://github.com/alexphillips-dev/Crimson-Core/wiki/Apps) and [plugin compatibility](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility) for coverage and limits.

## Motion, privacy and recovery

- **Reduce motion** and your device’s motion preference can pause theme animation and transitions. Header motion pauses in hidden tabs. Unraid controls native Dashboard meter animation. [Performance notes](https://github.com/alexphillips-dev/Crimson-Core/wiki/Performance) describe the checks and measurements.
- The theme loads artwork, scripts and bundled fonts locally and has no telemetry. Login styling uses a removable CSS block in RAM. Standalone plugin windows and embedded interfaces may keep their own appearance.
- If Crimson Core detects another global WebGUI theme, it pauses, names the conflict in Settings and locks the enable switch. Remove the conflicting theme and refresh to resume. You can edit appearance preferences while paused.
- To bypass styling for one page, open `/Settings/CrimsonCore?crimson-core=off` on your server. Choose **Restore native theme** to keep it off. For persistent recovery from a terminal, run `touch /boot/config/plugins/crimson-core/DISABLE` and reload. Follow the [recovery guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Recovery) before removing the switch.

## Downloads and updates

The Main URL always follows Stable. For this exact version, download **crimson-core.plg** and **SHA256SUMS** from the release assets below. Each installer contains the complete runtime. [Verify the download](https://github.com/alexphillips-dev/Crimson-Core/wiki/Releases#verify-a-downloaded-release) or follow the [local installation guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Installation#install-a-local-file). Use **Plugins → Check for Updates** for future stable builds.

[Wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Troubleshooting](https://github.com/alexphillips-dev/Crimson-Core/wiki/Troubleshooting) · [Report an issue](https://github.com/alexphillips-dev/Crimson-Core/wiki/Reporting-Issues) · [Artwork and font credits](https://github.com/alexphillips-dev/Crimson-Core/wiki/Design-and-Credits#credits-and-reuse)
