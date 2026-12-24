# Artwork and design

The illustrations are adapted from the static SVGs on [Alex Phillips's GitHub profile](https://github.com/alexphillips-dev/alexphillips-dev). They are local files. Installation and page loads do not request GitHub content.

| File | Source and treatment |
| --- | --- |
| [tower.svg](../src/assets/tower.svg) | Tower, eclipse and reflection extracted from [terminal.svg](https://github.com/alexphillips-dev/alexphillips-dev/blob/main/assets/terminal.svg). Added a right-edge fade. Source Git blob `35930708e892fd4b478afbe9f259f7ab7f0ec9ae`. |
| [dial.svg](../src/assets/dial.svg) | Standalone crop of the signal dial from [about.svg](https://github.com/alexphillips-dev/alexphillips-dev/blob/main/assets/about.svg). Source Git blob `a076496d932accdf918f7682fd92f3b0b916eb24`. |
| [wordmark.svg](../src/assets/wordmark.svg) | Custom two-color Crimson Core lettering drawn as paths. The same SVG appears in the WebGUI header and settings sample. |
| [icon.svg](../src/assets/icon.svg) | The signal eye with two concentric C arcs. Run `python3 tests/browser.py --icon-only` to render the transparent 128-pixel [plugin PNG](../src/crimson-core.png), then rebuild the installer. |

The software uses the same MIT license text as Alex's ImpactGuard project. The two original profile illustrations remain credited to Alex Phillips. This project does not grant an independent license to reuse those illustrations outside Crimson Core. Confirm the intended artwork terms before public distribution.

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
