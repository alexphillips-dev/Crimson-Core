# Artwork and design

The tower and dial are adapted from [Alex Phillips's GitHub profile](https://github.com/alexphillips-dev/alexphillips-dev). Four original illustrations extend the set. The plugin and portable preview include all six SVGs.

| File | Source and treatment |
| --- | --- |
| [tower.svg](../src/assets/tower.svg) | Tower, eclipse and reflection extracted from [terminal.svg](https://github.com/alexphillips-dev/alexphillips-dev/blob/main/assets/terminal.svg). Added a right-edge fade. Source Git blob `35930708e892fd4b478afbe9f259f7ab7f0ec9ae`. |
| [dial.svg](../src/assets/dial.svg) | Standalone crop of the signal dial from [about.svg](https://github.com/alexphillips-dev/alexphillips-dev/blob/main/assets/about.svg). Source Git blob `a076496d932accdf918f7682fd92f3b0b916eb24`. |
| [relay.svg](../src/assets/relay.svg) | Relay array. Three radio dishes against a red sky. |
| [reactor.svg](../src/assets/reactor.svg) | Core reactor. A luminous cube surrounded by a segmented shield and circuit traces. |
| [orbit.svg](../src/assets/orbit.svg) | Deep orbit. A ringed planet and two moons. |
| [horizon.svg](../src/assets/horizon.svg) | Red horizon. A striped sunset over mountains and a perspective grid. |
| [wordmark.svg](../src/assets/wordmark.svg) | Custom two-color Crimson Core lettering drawn as paths. The same SVG appears in the WebGUI header and settings sample. |
| [icon.svg](../src/assets/icon.svg) | The signal eye with two concentric C arcs. Run `python3 tests/browser.py --icon-only` to render the transparent 128-pixel [plugin PNG](../src/crimson-core.png), then rebuild the installer. |

The software uses the same MIT license text as Alex's ImpactGuard project. The two original profile illustrations remain credited to Alex Phillips. This project does not grant an independent license to reuse those illustrations outside Crimson Core. Confirm the intended artwork terms before public distribution.

## Header sizing

The illustration uses 92% of the live header height, capped at 86 pixels. At widths from 851 to 1120 pixels the illustration is centered without the wordmark and capped at 78 pixels. At 850 pixels and below the decorative layer is hidden. The settings sample fits each SVG inside the right side of its own panel. New illustrations should keep a view box no wider than 2.4 times its height.

## Typography

Monospace, Unraid default, System UI and Serif use local font stacks. The three variable fonts below are unmodified Latin WOFF2 files from Fontsource variable packages version 5.3.1. The [copyright notices and SIL Open Font License](../src/assets/fonts/OFL.txt) ship with the plugin and are embedded in the portable HTML alongside the font data.

| Font | Local asset | Weight range |
| --- | --- | --- |
| [Oxanium](https://fontsource.org/fonts/oxanium) | [oxanium.woff2](../src/assets/fonts/oxanium.woff2) | 200–800 |
| [Space Grotesk](https://fontsource.org/fonts/space-grotesk) | [space-grotesk.woff2](../src/assets/fonts/space-grotesk.woff2) | 300–700 |
| [JetBrains Mono](https://fontsource.org/fonts/jetbrains-mono) | [jetbrains-mono.woff2](../src/assets/fonts/jetbrains-mono.woff2) | 100–800 |

The browser falls back to local fonts for other scripts. The plugin requests only the selected typeface. The settings panel keeps its own controls legible while the sample reflects the selection.

## Crimson palette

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
