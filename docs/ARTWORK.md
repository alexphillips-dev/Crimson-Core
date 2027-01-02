# Artwork and design

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Design-and-Credits)

The tower and dial are adapted from [Alex Phillips's GitHub profile](https://github.com/alexphillips-dev/alexphillips-dev). Four original illustrations complete the first six scenes. Another ten panoramas each have a matching full-height environment. The installed theme and portable preview share the same artwork.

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

The five other original scenes use a proportional foreground over a 1600 × 100 SVG backdrop. The backdrops extend [signal traces](../src/assets/dial-wide.svg), [listening stations](../src/assets/relay-wide.svg), [circuits](../src/assets/reactor-wide.svg), [an asteroid belt](../src/assets/orbit-wide.svg) and [a sunset grid](../src/assets/horizon-wide.svg) to the edges. A mask dims the artwork behind Unraid controls. The signal flicker pulses brightness and opacity within the header bounds.

The foreground uses 92% of the live header height up to 100 pixels. From 851 to 1120 pixels it caps at 78 pixels and the title is hidden. At 850 pixels and below the decorative layer is hidden. The settings sample scales the same layers to the panel and previews the desktop title setting.

**Show Crimson Core title** controls only the lettering and its shadow. The title starts hidden on new installs. Preferences saved before the switch was introduced keep the title visible without writing to flash. Choosing **Use Custom banner** hides the illustration and title and preserves your scene settings. Existing **No artwork** selections automatically use this mode.

Under **Settings → Display Settings**, set **Show banner** to **Yes** and upload an image under **Custom banner**. Unraid controls the header size and uses its stock banner if you have no upload. The settings preview follows the same image. Setting **Show banner** to **No** hides both images. The offline preview has no access to server uploads.

## Animated scenes

Open the **Header artwork** gallery in Core or, with Login installed, open the gallery under **Login screen**. Filter by category, mark favorites on this browser, or turn on **Animate on hover or focus** for a short preview. Open a scene to compare the banner and the full-height illustration. Switch between the current palette and the original colors, pause playback, or check the sign-in crop at three screen sizes. Choosing a scene edits only the field whose gallery you opened. Save to apply it to the server.

The holiday calendar has a separate preview for date-specific artwork. Calendar choices never enter the ordinary rotation pool.

| Scene | Moving elements |
| --- | --- |
| Signal tower | Ripples across the lake, shifting mist, a breathing corona, drifting clouds, staggered beacons and traveling pulses on the cables. The shoreline and towers stay fixed. |
| Socket 318 | Counter-rotating rings, a radar sweep, illuminated telemetry traces and blinking indicators. |
| Relay array | Independently phased antennas turn at the mounting joints. Beacons pulse and radio arcs expand above the receivers. |
| Core reactor | The segmented shield and outer ring turn in opposite directions. Light travels along the circuit paths and sparks float above the board. |
| Deep orbit | Two moons pass behind and in front of the planet. The cloud bands shift beneath the shadow, asteroids drift and occasional meteors cross the star field. |
| Red horizon | Grid lines advance from the vanishing point beneath a shimmering sunset with clouds, haze and shooting stars. |
| Stormfront | A lighthouse beam sweeps a rocky coastline in slanting rain and flashes of lightning. |
| Neon District | An elevated train crosses the rainlit skyline above glowing signs. |
| Event Horizon | Two bands of light circle a black hole. A thin disk cuts across the center. |
| Ghost Station | An approaching train lights a deserted platform and the tunnel beyond it. |
| Midnight Divide | Aurora curtains move over a snowy mountain pass and fractured ice. |
| Iron Cathedral | Light from molten metal fills a foundry framed by gantries and power cables. |
| The Grid | A low sports car passes beneath illuminated highway gates. |
| Silent Forest | A stag stands beyond a winding trail lit by fireflies. |
| Orbital Station | A wheel turns between solar panels as small craft fly over the planet. |
| Data Stream | Pulses travel through a machine room between rows of server racks. |

**Presentation** changes how a scene fills the header. **Full panoramic** uses the whole width. **Centered illustration** fades the sides. **Minimal silhouette** darkens the scene and emphasizes its edges. **Cinematic** adds letterboxing. Choose **Monochrome** for grayscale, **Duotone** for a two-color tint or **Original colors** to preserve the artist’s hues when changing palettes.

Use **Rotate scenes** to switch daily, hourly, every 15 minutes or at the start of a browser session. Choose the pool in **Rotation selection**. With all boxes clear, the pool includes every built-in scene. **Match login artwork** also changes the themed login scene on timed rotations. Browser session rotation applies after sign-in. The editor continues to show the underlying choices while you customize them.

Edit the [individual scene modules](../scripts/artwork/standard/) for the ten generated pairs and [landscapes.py](../scripts/landscapes.py) for the four vector textures. Run `python3 scripts/scenes.py` after changing these sources, the original SVGs, `scripts/scenes.css` or `scripts/scenes.js`. The generated `src/scenes.js` requests only the selected animation layers from the same server, verifies the content against the build and keeps the CSS panorama visible if loading fails. The offline preview embeds all layers. Each banner uses its own shadow root so gradients, masks and keyframes stay local. The browser runs the CSS animations with different periods. The script watches artwork preferences, viewport width, page visibility and reduced motion. It uses no polling, canvas or per-frame JavaScript.

The static backgrounds remain available with motion disabled. The live scene sits behind the native controls and ignores pointer events. Switching off **Atmospheric particles** leaves the main scene moving. **Signal flicker** separately controls the brief brightness pulse. The operating system's reduced-motion preference suppresses both scene motion and flicker.

## Holiday calendar

The optional **Holidays** switch is off on new installs and upgrades. The holiday designs stay out of the regular palette and banner lists. A holiday temporarily replaces **Use Custom banner** and the usual image returns when the holiday ends. Typography, title visibility, scanlines, animation preferences and plugin integration stay under the user’s control.

**Holiday calendar** offers 31 countries plus International. The shared dates are New Year’s Day, Valentine’s Day, St. Patrick’s Day, Western Easter Sunday, Halloween, Christmas Eve, Christmas Day and New Year’s Eve. The default United States calendar includes the 19 dates in the table below. Earth Day and International Day of Peace are opt-in through the International category.

The optional area selector covers the United States, Canada, Australia, United Kingdom, Germany, Switzerland, Spain, New Zealand and India. Leave it at **National calendar only** to exclude local occasions. Changing country retains that country's local selection, individual overrides and scheduling rules. Previous comma-separated exclusions keep working and convert to region-specific preferences on the first calendar preference edit.

An enabled switch includes the event. Filter by status, upcoming date or region. Bulk changes affect the visible filter, and each month has its own controls. **Reset calendar** restores the selected country's defaults. Use **Calendar view** to inspect other years. A date button or the adjacent preview button displays the header and login design without activating a holiday. The header preview uses the live panorama and its animation timing. The login preview plays the animated illustration behind a sample sign-in card. Use **Pause motion** or **Replay** to inspect a scene. Reduced motion takes priority.

Actual dates are the default. **Observed dates** substitutes a recorded alternate date when present. **Actual and observed** includes both. Multi-day events cover all days unless set to the first day only. On shared days, the combined Juneteenth and Father’s Day scene appears when both are enabled. Otherwise local events take priority, then national events, New Year’s Day and Christmas, other occasions and optional international dates. Calendar order breaks ties. Excluding one occasion still allows others on that date.

This is a curated theme calendar. It omits events without a verified date for the selected year. Tables cover 2024–2050 where available. India’s Holi, Diwali and several local records end in 2035. Singapore’s Lunar New Year table ends in 2027. Fixed and computed rules continue outside the tables. The plugin makes no remote calendar requests.

**Holiday motion** follows the regular header by default. Set a different intensity for holiday headers or choose **Still** to stop their motion and the seasonal login animation. Device motion preferences and **Reduce motion** take priority.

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

By default the calendar uses actual dates, including weekends. See the [U.S. Office of Personnel Management calendar](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/) for federal observances and the [U.S. Naval Observatory’s Easter date explanation](https://aa.usno.navy.mil/faq/easter) for the Gregorian calculation.

The server supplies its clock and timezone to the local appearance script. The WebGUI schedules the next local midnight and rechecks when a tab becomes visible. The [login screen](https://github.com/alexphillips-dev/Crimson-Core/wiki/Login-Screen) has a separate local check every minute. The offline preview follows the browser’s date. While `holidays` is active, normal selections remain in `palette`, `art` and `loginArt`.

The head hook loads `src/appearance-base.js` before the body on regular pages. Settings, holidays and schedules use the full `src/appearance.js`. Both share `scripts/appearance.js` and `scripts/list-start.js`. The full version adds `scripts/calendar-control.js` and uses server-provided day boundaries for the initial appearance. Docker and VM pages keep the static image while the native list initializes. It resolves the palette, typography and artwork without measuring the page. A holiday generates one illustration shared by the static background and deferred scene. The browser can cache the script across page loads. The settings and schedule paths can load the animation controller even with motion currently disabled.

Edit [calendar data](../calendars/) and run `python3 scripts/calendars.py` to regenerate the per-country files and PHP index. The two source refreshers [country_dates.py](../scripts/country_dates.py) and [area_dates.py](../scripts/area_dates.py) use `holidays==0.111` for maintenance only. Source notes are in the scripts and the [MIT notice](../src/calendar-license.txt) ships with the plugin.

The WebGUI and login apply those records through [holidays.js](../scripts/holidays.js) and [Calendar.php](../src/lib/Calendar.php). The 57 seasonal scene pairs share palettes and symbols from [holiday-art.js](../scripts/holiday-art.js) and [festivals.js](../scripts/festivals.js). Several calendar entries can use the same pair. For example, the heritage scene covers multiple regional anniversaries.

[Panoramas](../scripts/holiday-panorama.js) combine [landmarks](../scripts/holiday-landmarks.js) with [motion](../scripts/holiday-motion.css) inside the header. The Christmas Eve sleigh travels over the village, while the lantern procession passes between pagodas for Lunar New Year. Remembrance scenes use quieter candlelight and drifting poppies. The [login illustrator](../scripts/login-holidays.cjs) builds separate full-screen views with [scene effects](../scripts/login-effects.cjs). At capped rates, sign-in renders the detailed illustration once and animates small parts of the scene separately. Display rate can also play the embedded SVG. Reduced motion keeps the artwork still.

Each occasion has a [header composition](../scripts/artwork/holiday-header/) and a [login composition](../scripts/artwork/holiday-login/). The 16 additional scenes cover Arbor Day, Earth Day, Holi, Mardi Gras, Dragon Boat Festival, Tanabata, Chuseok, Oktoberfest, Onam, Boxing Day, Epiphany, International Day of Peace, Seollal, Golden Week, All Saints’ Day and Family Day. These are illustrations for existing dates and regional rules. The date IDs and saved exclusions are unchanged.

[Scene direction](../scripts/artwork/direction.py) anchors the particle layer to each 1920 × 1080 composition. The [motion designs](../scripts/artwork/motion/) position additional details on the scenery, lights, reflections and occasional events. At Ghost Station, light reflects along the tracks as the train approaches. Each event has a fixed cycle with a short visible interval. The login page needs no timer script or network request for those events. The New Year’s Eve sign-in clock starts at 11:55:15 and ticks once per second at capped rates with environmental movement enabled, except in Subtle mode. The WebGUI header uses server time. Image positioning and the effect share this anchor as the screen changes shape. The login stylesheet on the server keeps just the active scene’s settings. The editor uses the entire catalog for previews.

Build from the source scripts. Run `node scripts/login-holidays.cjs`, `python3 scripts/scenes.py` and `python3 scripts/preview.py` before packaging. Verify both engines with `node --test tests/login_calendar.test.cjs tests/regional_calendars.test.cjs`.

## Artwork and effects

Brightness (50–150%), saturation (0–200%) and opacity (0–100%) affect the isolated artwork layer. The header controls remain outside it. The optional vignette shades the edges. Header glow adds light beneath the banner. Reduce motion pauses the animated layer, ambient particles, flicker and theme transitions even when the operating system allows motion.

Under **Background**, choose **Match selected artwork** to let a header change select a related texture. Signal tower uses a technical grid, Core reactor uses circuit traces and the orbital scenes use stars or a blueprint. A holiday replaces the matched pattern for the day. An explicit pattern or upload stays selected across rotations. You can also try Blueprint, Circuit board, Topography, Hexagons, Carbon fiber, Starfield, Gradient mesh or Data rain. Adjust **Background opacity** from 0% to 100% and **Pattern scale** from 50% to 200%. **Animate background effects** controls the moving Data rain and Floating particles layers.

## Typography

Monospace, Unraid default, System UI and Serif use local font stacks. The first three variable fonts below are unmodified Latin WOFF2 files from Fontsource variable packages version 5.3.1. The [copyright notices and SIL Open Font License](../src/assets/fonts/OFL.txt) ship with the plugin and are embedded in the portable HTML alongside the font data.

| Font | Local asset | Weight range |
| --- | --- | --- |
| [Oxanium](https://fontsource.org/fonts/oxanium) | [oxanium.woff2](../src/assets/fonts/oxanium.woff2) | 200–800 |
| [Space Grotesk](https://fontsource.org/fonts/space-grotesk) | [space-grotesk.woff2](../src/assets/fonts/space-grotesk.woff2) | 300–700 |
| [JetBrains Mono](https://fontsource.org/fonts/jetbrains-mono) | [jetbrains-mono.woff2](../src/assets/fonts/jetbrains-mono.woff2) | 100–800 |
| Inter | [inter.woff2](../src/assets/fonts/inter.woff2) | 100–900 |
| IBM Plex Sans | [ibm-plex-sans.woff2](../src/assets/fonts/ibm-plex-sans.woff2) | 100–700 |
| IBM Plex Mono | [ibm-plex-mono.woff2](../src/assets/fonts/ibm-plex-mono.woff2) | 400 |
| Fira Code | [fira-code.woff2](../src/assets/fonts/fira-code.woff2) | 300–700 |
| Rajdhani | [rajdhani.woff2](../src/assets/fonts/rajdhani.woff2) | 400 |
| Orbitron | [orbitron.woff2](../src/assets/fonts/orbitron.woff2) | 400–900 |
| Source Sans 3 | [source-sans-3.woff2](../src/assets/fonts/source-sans-3.woff2) | 200–900 |
| Exo 2 | [exo-2.woff2](../src/assets/fonts/exo-2.woff2) | 100–900 |

The [additional font notices](../src/assets/fonts/Additional-OFL.txt) travel with every installation and the standalone preview. The eight additional families include two regular-weight files. The browser loads only fonts it uses.

Oxanium, Space Grotesk, JetBrains Mono and Inter include extended Latin subsets. Inter and JetBrains Mono also have dedicated italic files for both Latin subsets. These unmodified WOFF2 files come from the matching Fontsource variable packages (5.3.1 for the first three families and 6.0.0 for Inter). The installer and portable preview include all eight files. The installed WebGUI loads the appropriate files as text requires them.

Chinese characters use system fonts installed on the viewing device. The browser falls back to local fonts for other scripts. Each typography role can use its own local typeface or follow the body selection. The settings panel keeps its own controls legible while the sample reflects the selection.

## Color palettes

![Nine presets and a custom color swatch in Settings with Violet selected](../screenshots/palettes.png)

The custom color picker accepts three or six hexadecimal digits with an optional leading hash. It stores a six-digit sRGB value. The [design code](../scripts/design.js) derives a family of dark surfaces and checks foreground contrast against the lightest base surface. It lightens colors as needed, preserving health hues. A holiday uses its own palette until the next local day. Rebuild the scene bundle after editing these calculations.

The three bands on each swatch use the same border, accent and link colors as the WebGUI. Emerald pairs forest green with mint, Teal uses blue-green surfaces and turquoise, and Cobalt pairs deep navy with bright blue. Violet uses dark plum and lavender, Rose combines burgundy with pink, and Frost pairs slate with ice blue.

Crimson preserves the original SVG colors. By default, other regular palettes blend their accent over the header and settings sample, including the optional wordmark. Choose **Original colors** to keep the original hues or use **Colors** to override the artwork tint. This keeps the highlights and shadows in the original artwork. The effect is limited to the decorative background. Native controls, status indicators and the nine palette swatches retain their own colors.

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
