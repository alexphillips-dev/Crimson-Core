# Theme profiles and uploaded artwork

[Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Appearance)

## Settings tabs

The editor fills the available WebGUI width. Select a tab to see its controls. On a phone, use the category menu above the controls. The preview and palette follow the controls on narrow screens.

Open **Background** to preview any of the 16 built-in backgrounds with your current palette, opacity and scale. Choose **Expand preview** to see it at window size. Press Escape or **Close preview** to return. You can also select **Background** from the Live preview menu while editing other settings. Save changes when you are happy with the result.

High contrast hides background effects. Floating particles and Data rain animate when background motion is enabled and neither the theme nor the operating system requests reduced motion.

Use **Overview → Quick links** to open any of the 12 other tabs without saving or discarding edits. For example, **Choose a preset** opens Theme profiles, **Style plugins** opens Integrations and **Check theme health** opens Advanced. On smaller screens, the buttons keep their icons and labels and hide the extra hints.

![Overview quick links](../screenshots/overview.png)

Search filters the categories and shows one match at a time. Clear the search or press Escape to return to your previous tab. With a tab focused, use the up and down arrows to switch tabs, or Home and End to reach the first and last tabs.

Switching tabs preserves drafts. **Save changes** and **Discard** apply across all tabs. **Reset** beside a tab heading only resets that category. Uploads and browser-only preferences have their own immediate actions.

## Personal backgrounds, fonts and palettes

**My palette** adds a second custom swatch below **Custom**. Select **Edit three colors**, enter a name of up to 32 characters, then choose **Border**, **Accent** and **Secondary accent**. Each control accepts a color picker or a three- or six-digit hex value. Select **Save changes** to keep the name and colors. You can switch to a preset and come back to your swatch. To keep several combinations, save each as a look under **Theme profiles**. The editor preserves your chosen values when it adjusts colors for readability.

Under **Background → Upload background image**, choose a still PNG, JPEG or WebP up to 1.5 MiB, 16 megapixels and 8192 pixels per side. Select **Upload image**, adjust opacity and use **Expand preview** to check the crop. The image fills the screen from the center. High contrast hides it. The header and sign-in screen keep their own artwork.

Open **Typography → Upload fonts**. Select one or more WOFF2, WOFF, TTF or OTF files and choose **Upload fonts**. Each file can be up to 1.5 MiB. The library has no fixed font count. Available space on the Unraid boot device determines how many you can store. Use fonts licensed for web use.

Open the grid button beside **Body typeface** to see samples of your uploaded fonts alongside the built-in choices. Select a card or use the dropdown. **Advanced typography** offers the same fonts for headings, numbers and code. Choose **Save changes** to apply the selection. Only signed-in WebGUI users can load these fonts and page backgrounds.

New uploads use the filename without the extension as a label. Uploading the same file again reuses its entry. If the font data is truncated and its original identification record is intact, uploading the original file repairs it. If removal reports a stale revision, reload Settings and check the font before retrying. Fonts from earlier versions keep their original **Uploaded font 1**, **2** or **3** labels and assignments. To delete a font, first save another choice wherever it is used in the base appearance or a scheduled look. Then select **Remove** beside its name.

**Adding or removing files changes the server immediately.** Keep your originals. Undo, Discard and recovery snapshots cannot restore removed files. The editor checks that the referenced files are still available before loading a recovery snapshot. The offline preview keeps local files in the current page only.

## Navigation

Open **Layout → Navigation**. **Unraid default** keeps the layout supplied by your base theme. **Sidebar** shows task icons and names. **Icons only** keeps a narrow column of icons. Hover or focus an icon to see its name. The button at the top of the column switches between the two views.

At 900 pixels wide or less, either sidebar view becomes a drawer. Tap the menu button to open it. Choose a task, tap outside or press Escape to close it. Returning to a wider screen brings back the desktop layout you selected.

Use Tab to reach the navigation button and Enter or Space to activate it. Within the task list, use the up and down arrows to move between links, Home or End to jump to either end and Enter to follow a link. Escape collapses an expanded desktop sidebar and returns focus to its button.

This preference applies immediately, independently of **Save changes**, profile selection and **Discard**. The browser stores only the layout name in a first-party cookie named `cc_nav` for up to one year. All tabs on that host share the preference on their next page load. Select **Unraid default** to remove it. If cookies are blocked, changes apply to the current page only. The offline preview always resets on reload.

## Light and dark mode

![Light mode with the Cobalt palette and sample Dashboard data](../screenshots/light.png)

Under **Colors → Appearance**, choose **Dark**, **Light**, **Follow system** or **Scheduled**. New installs and upgrades start in Dark. Follow system tracks each device’s preference. Scheduled uses the Unraid server clock, even if your browser is in a different time zone. The offline preview uses your device clock.

Set different times for **Light starts** and **Dark starts**. The defaults give you light mode from 07:00 until 19:00. Set Light starts to 20:00 and Dark starts to 06:00 for light mode overnight. The WebGUI switches at the scheduled minute. A hidden tab catches up when you return. The login page uses the next minute sync and reflects the change when opened or refreshed.

Appearance works independently of **Switch profiles**. For example, schedule a daytime profile with forest artwork and a nighttime profile with a city scene, then choose Follow system to keep the interface in sync with your laptop. Changing profiles preserves your mode and its hours. Holiday artwork and colors respect the current mode.

All nine palettes and custom accents work in both modes. Surface overrides specify the dark base colors. Light mode derives pale tints and adjusts text, links and status colors for readability. Switching modes keeps the original colors saved. High contrast removes background effects in both modes.

## Effects presets

Selecting **Lightweight** in **Performance** disables header animation and interactive effects and selects 15 fps. Resetting a control that changes a preset’s motion settings switches the label to **Custom**. Undo and redo restore the exact settings for each step.

## Profiles and schedules

Open **Settings → User Utilities → Crimson Core (Theme) → Theme profiles**. Pick one of ten starting designs. For example, Midnight Relay pairs a blue palette with glass panels, while Blackout uses the native banner and an OLED black background. Use the preview, undo and redo to compare changes.

1. Pick a look, adjust **Colors**, **Typography** or **Layout**, give it a name and select **Save as profile**. Keep up to ten named looks.
2. Make a second look. Select **Update** to replace a saved look with the current one, or **Copy** to keep the original.
3. Choose **Switch profiles**. With **Server clock**, set different start times and pick a day and a night look. A slot with no profile uses the base appearance. Times can wrap past midnight. The optional Login companion follows the saved appearance on its next check.
4. Select **Save changes**. Open another WebGUI page to see the scheduled result. The settings editor stays on the base appearance so a timer cannot overwrite your draft.

**Device light and dark mode** follows the browser after sign-in. Under **Performance → This browser only**, select a palette, compact spacing or static artwork and choose **Apply locally**. To clear the overrides, select **Server palette**, uncheck both options and apply locally again. These preferences live in that browser, outside the server configuration.

**Export appearance** downloads the current look as JSON. **Import JSON** previews a compatible file before saving. It excludes the profile library, theme activation, the login and integration master switches, schedules, holiday settings, rotation and uploaded files. Upload matching images and the same font files on the destination server before importing. Looks from the original numbered font slots require those same slots.

### Artwork and images

**Header artwork → Rotate scenes** offers a daily, hourly, 15-minute or browser-session interval. Select a subset or leave the checklist empty for all 16 built-in scenes. Select **Match timed header rotation** in the companion to follow the same schedule. Session rotation stays in the tab. Holidays take precedence on eligible dates and the ordinary look resumes afterward.

**Use Custom banner** keeps the banner managed by Unraid. To use separate images in Crimson Core, upload a still PNG, JPEG or WebP in **Header artwork** or the separate **Crimson Core Login** editor. Each file must fit within 1.5 MiB, 16 megapixels and 8192 pixels per side. Set zoom, desktop and mobile focus, tint and movement under **Uploaded image framing**. The two images share those framing settings.

**Uploading or removing a file changes that server slot immediately.** Keep your originals. Discard and recovery snapshots cannot bring back a replaced file. Wait for the upload to finish, then save the artwork selection. To remove an image in use, first save a different scene for the base look and any scheduled profiles that use it. If another tab replaced the image, reload before trying again.

**Cancel upload** stops waiting for a file change. The editor also stops waiting after 30 seconds. If the result is unconfirmed, reload Settings and check the slot before retrying. The server may already have completed the change.

Pressing Enter in a profile name leaves your server settings unchanged. Use **Save changes** to apply your edits. Resetting a performance preset also resets the effects it controls.

**Anyone who can reach the login page can see the login image.** Use a public image with no private details. Crimson Core strips common metadata including EXIF, comments and XMP when saving or serving artwork. Existing files on flash stay unchanged until replaced. Export upright images and check the result because orientation tags and embedded color profiles can be removed. The offline demo only previews local files.
