# Artwork and design

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Design-and-Credits)

The tower and dial are adapted from [Alex Phillips's GitHub profile](https://github.com/alexphillips-dev/alexphillips-dev). Four original illustrations extend the set. The plugin and portable preview include all six scenes. Each pairs a central illustration with a full-width landscape.

| File | Source and treatment |
| --- | --- |
| [signal-tower.svg](../src/assets/signal-tower.svg) | Tower, eclipse and reflection adapted from [terminal.svg](https://github.com/alexphillips-dev/alexphillips-dev/blob/main/assets/terminal.svg). The mountains, transmission lines and lake extend to both sides of the tower. Source Git blob `35930708e892fd4b478afbe9f259f7ab7f0ec9ae`. |
| [dial.svg](../src/assets/dial.svg) | Standalone crop of the signal dial from [about.svg](https://github.com/alexphillips-dev/alexphillips-dev/blob/main/assets/about.svg). Source Git blob `a076496d932accdf918f7682fd92f3b0b916eb24`. |
| [relay.svg](../src/assets/relay.svg) | Relay array. Three radio dishes against a red sky. |
| [reactor.svg](../src/assets/reactor.svg) | Core reactor. A luminous cube surrounded by a segmented shield and circuit traces. |
| [orbit.svg](../src/assets/orbit.svg) | Deep orbit. A ringed planet and two moons. |
| [horizon.svg](../src/assets/horizon.svg) | Red horizon. A striped sunset over mountains. The landscape supplies the grid. |
| [wordmark.svg](../src/assets/wordmark.svg) | Custom two-color Crimson Core lettering drawn as paths. The same SVG appears in the WebGUI header and settings sample. |
| [badges.svg](../src/assets/badges.svg) | Eleven original circular icons for Community Applications. Each 24-unit row cuts the glyph out of the status color. The SVG is shared by the cards and the details drawer. |
| [icon.svg](../src/assets/icon.svg) | The signal eye with two concentric C arcs. Run `python3 tests/browser.py --icon-only` to render the transparent 128-pixel [plugin PNG](../src/crimson-core.png), then rebuild the installer. |

## Credits and reuse

- **Software.** The [MIT License](../LICENSE) credits Alex Phillips. Keep its copyright and permission notice with copies or substantial portions of the software. The installer includes [the same notice](../src/LICENSE.txt).
- **Profile art.** Alex Phillips created the original tower and dial illustrations. Crimson Core includes adaptations in the theme and preview. The project grants no separate license to reuse those two illustrations outside Crimson Core.
- **Branding and scenes.** The [repository banner](../banner.png), wordmark, plugin icon, [navigation icons](../src/assets/navigation.svg), header panoramas, login scenes and seasonal artwork are part of the project's visual design. Keep the credits with redistributed copies. For permission questions about using art or branding separately, [contact the maintainer](https://github.com/alexphillips-dev/Crimson-Core/issues/new?template=support_troubleshooting.yml).
- **Fonts.** The bundled fonts have their own [SIL Open Font License and author notices](../src/assets/fonts/OFL.txt). Keep these notices with the fonts. See [Typography](https://github.com/alexphillips-dev/Crimson-Core/wiki/Design-and-Credits#typography) for the individual sources.

## Header sizing

Signal tower uses a single SVG. The header height sets the scale, and wider screens reveal more of the valley. Keep the tower, sun and reflection centered at x=315 and the waterline at y=233. The landscape intentionally extends past the sides of the view box.

![Signal tower with scanlines and the title switched off](../screenshots/signal-tower.png)

The other five scenes use a proportional foreground over a 1600 × 100 SVG backdrop. The backdrops extend [signal traces](../src/assets/dial-wide.svg), [listening stations](../src/assets/relay-wide.svg), [circuits](../src/assets/reactor-wide.svg), [an asteroid belt](../src/assets/orbit-wide.svg) and [a sunset grid](../src/assets/horizon-wide.svg) to the edges. A mask dims the artwork behind Unraid controls. The signal flicker pulses brightness and opacity within the header bounds.

The foreground uses 92% of the live header height up to 100 pixels. From 851 to 1120 pixels it caps at 78 pixels and the title is hidden. At 850 pixels and below the decorative layer is hidden. The settings sample scales the same layers to the panel and previews the desktop title setting.

**Show Crimson Core title** controls only the lettering and its shadow. The title starts hidden on new installs. Preferences saved before the switch was introduced keep the title visible without writing to flash. Choosing **Use Custom banner** hides the illustration and title and preserves your scene settings. Existing **No artwork** selections automatically use this mode.

Under **Settings → Display Settings**, set **Show banner** to **Yes** and upload an image under **Custom banner**. Unraid controls the header size and uses its stock banner if you have no upload. The settings preview follows the same image. Setting **Show banner** to **No** hides both images. The offline preview has no access to server uploads.

## Animated scenes

| Scene | Moving elements |
| --- | --- |
| Signal tower | Ripples across the lake, shifting mist, a breathing corona, drifting clouds, staggered beacons and traveling pulses on the cables. The shoreline and towers stay fixed. |
| Socket 318 | Counter-rotating rings, a radar sweep, illuminated telemetry traces and blinking indicators. |
| Relay array | Independently phased antennas turn at the mounting joints. Beacons pulse and radio arcs expand above the receivers. |
| Core reactor | The segmented shield and outer ring turn in opposite directions. Light travels along the circuit paths and sparks float above the board. |
| Deep orbit | Two moons pass behind and in front of the planet. The cloud bands shift beneath the shadow, asteroids drift and occasional meteors cross the star field. |
| Red horizon | Grid lines advance from the vanishing point beneath a shimmering sunset with clouds, haze and shooting stars. |

Run `python3 scripts/scenes.py` after editing the SVGs, `scripts/scenes.css` or `scripts/scenes.js`. The generated `src/scenes.js` contains the same local SVG layers for both the plugin and the standalone preview. Each banner uses its own shadow root so gradients, masks and keyframes stay local. The browser runs the CSS animations with different periods. The script watches artwork preferences, viewport width, page visibility and reduced motion. It uses no polling, canvas or per-frame JavaScript.

The static backgrounds remain available with motion disabled. The live scene sits behind the native controls and ignores pointer events. Switching off **Atmospheric particles** leaves the main scene moving. **Signal flicker** separately controls the brief brightness pulse. The operating system's reduced-motion preference suppresses both scene motion and flicker.

## Holiday calendar

The optional **Holidays** switch is off on new installs and upgrades. The holiday designs stay out of the regular palette and banner lists. A holiday temporarily replaces **Use Custom banner** and the usual image returns when the holiday ends. Typography, title visibility, scanlines, animation preferences and plugin integration stay under the user’s control.

| Month | Dates used by Crimson Core |
| --- | --- |
| January | New Year’s Day on the 1st and Martin Luther King Jr. Day on the third Monday |
| February | Valentine’s Day on the 14th and Presidents’ Day on the third Monday |
| March and April | St. Patrick’s Day on March 17 and Western Easter Sunday |
| May | Mother’s Day on the second Sunday and Memorial Day on the last Monday |
| June | Juneteenth on the 19th and Father’s Day on the third Sunday. A shared design covers years when they coincide. |
| July | Independence Day on the 4th |
| September | Labor Day on the first Monday |
| October | Indigenous Peoples’ Day on the second Monday and Halloween on the 31st |
| November | Veterans Day on the 11th and Thanksgiving on the fourth Thursday |
| December | Christmas Eve on the 24th, Christmas Day on the 25th and New Year’s Eve on the 31st |

The calendar uses actual dates, including weekends. See the [U.S. Office of Personnel Management calendar](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/) for federal observances and the [U.S. Naval Observatory’s Easter date explanation](https://aa.usno.navy.mil/faq/easter) for the Gregorian calculation.

The server supplies its clock and timezone to the local appearance script. The WebGUI schedules the next local midnight and rechecks when a tab becomes visible. The [login screen](https://github.com/alexphillips-dev/Crimson-Core/wiki/Login-Screen) has a separate local check every minute. The offline preview follows the browser’s date. While `holidays` is active, normal selections remain in `palette`, `art` and `loginArt`.

The head hook loads the versioned local `src/appearance.js` before the page body. It resolves the palette, typography and artwork without measuring the page. A holiday generates one illustration shared by the static background and deferred scene. The browser can cache the script across page loads. With animation turned off, only the settings preview needs the scene bundle.

Edit `scripts/holidays.js` for the WebGUI calendar, [Login.php](../src/lib/Login.php) for the login calendar and `scripts/holiday-art.js` for the vector compositions. Run `node scripts/login-holidays.cjs` and `python3 scripts/scenes.py` before rebuilding the preview and installer. Check both calendars with `node --test tests/login_calendar.test.cjs`.

## Artwork and effects

Brightness (50–150%), saturation (0–200%) and opacity (0–100%) affect the isolated artwork layer. The header controls remain outside it. The optional vignette shades the edges. Header glow adds light beneath the banner. Reduce motion pauses the animated layer, ambient particles, flicker and theme transitions even when the operating system allows motion.

## Typography

Monospace, Unraid default, System UI and Serif use local font stacks. The three variable fonts below are unmodified Latin WOFF2 files from Fontsource variable packages version 5.3.1. The [copyright notices and SIL Open Font License](../src/assets/fonts/OFL.txt) ship with the plugin and are embedded in the portable HTML alongside the font data.

| Font | Local asset | Weight range |
| --- | --- | --- |
| [Oxanium](https://fontsource.org/fonts/oxanium) | [oxanium.woff2](../src/assets/fonts/oxanium.woff2) | 200–800 |
| [Space Grotesk](https://fontsource.org/fonts/space-grotesk) | [space-grotesk.woff2](../src/assets/fonts/space-grotesk.woff2) | 300–700 |
| [JetBrains Mono](https://fontsource.org/fonts/jetbrains-mono) | [jetbrains-mono.woff2](../src/assets/fonts/jetbrains-mono.woff2) | 100–800 |

The browser falls back to local fonts for other scripts. Each typography role can use its own local typeface or follow the body selection. The settings panel keeps its own controls legible while the sample reflects the selection.

## Color palettes

![Nine presets and a custom color swatch in Settings with Violet selected](../screenshots/palettes.png)

The custom color picker stores a six-digit sRGB value. The [design code](../scripts/design.js) derives a family of dark surfaces and checks foreground contrast against the lightest base surface. It lightens colors as needed, preserving health hues. A holiday uses its own palette until the next local day. Rebuild the scene bundle after editing these calculations.

The three bands on each swatch use the same border, accent and link colors as the WebGUI. Emerald pairs forest green with mint, Teal uses blue-green surfaces and turquoise, and Cobalt pairs deep navy with bright blue. Violet uses dark plum and lavender, Rose combines burgundy with pink, and Frost pairs slate with ice blue.

Crimson preserves the original SVG colors. For every other palette, the header and settings sample blend the accent over the complete scene, including the optional wordmark. This keeps the highlights and shadows in the original artwork. The effect is limited to the decorative background. Native controls, status indicators and the nine palette swatches retain their own colors.

### Crimson palette

| Role | Value |
| --- | --- |
| Obsidian background | `#050304` |
| Dark crimson panel | `#1C0307` |
| Signal red accent | `#FF343E` |
| Deep red border | `#64101D` |
| Soft crimson links | `#FF777C` |
| Warm white text | `#F6E5DF` |
| Muted rose text | `#CFAEAA` |

Theme colors come from [tokens.css](../src/tokens.css). Green, amber and red status tokens stay separate from the decorative accents. The header motion only affects the illustration layer. The preview labels and graphs are examples.
