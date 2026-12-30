# Install, verify and recover

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Installation)

The target is Unraid 7.2.0 or later. Crimson Core activates automatically on first install. Start on a test server and keep a terminal or SSH session open. A detected whole-WebGUI theme pauses activation. Keep your usual Unraid display settings.

## Install or update from GitHub

Choose one channel in **Plugins → Install Plugin**. Both install as `crimson-core.plg` and use the same preferences. Each checks its own branch for future updates.

### Stable

Use this address for the stable channel. The Plugins row reads **Crimson Core**. See [GitHub Releases](https://github.com/alexphillips-dev/Crimson-Core/releases) for stable release notes.

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/main/crimson-core.plg
```

If you prefer a specific published version, download `crimson-core.plg` and `SHA256SUMS` from the same release. In a clean directory on Linux, run `sha256sum --check SHA256SUMS` and confirm that `crimson-core.plg` passes. See the [release guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Release-Workflow) for provenance checks. Use the verified file in the [local installation steps](https://github.com/alexphillips-dev/Crimson-Core/wiki/Installation#install-a-local-file).

### Development

For pre-release testing, install from Dev. The Plugins row will read **Crimson Core - Dev**.

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/dev/crimson-core.plg
```

### Updates

The Settings header marks a development install with **Dev**. See the [release guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Releases) for stable notes and the development changelog.

Versions `2026.12.24` and `2026.12.24.01` have no update URL. They can show **not available** even when the server is online. Install the chosen channel URL once over the old version. Leave your settings in place and run **Plugins → Check for Updates**.

On upgrades from versions without animation controls, **Animated artwork** follows your existing **Signal flicker** setting. The two controls work independently after that. Loading your old settings leaves the file untouched.

The **Holidays** switch starts off and uses the Unraid server’s timezone. It overrides the banner and colors on [calendar dates](https://github.com/alexphillips-dev/Crimson-Core/wiki/Holiday-Themes#holiday-calendar) while the theme is active. Refresh other tabs after saving a new preference. The open holiday calendar follows server midnight even with the switch off. Skipped holidays stay associated with their calendars when you switch regions. The login preview uses the selected motion rate. At capped rates it animates the sky over a still scene, just like the sign-in screen.

For subsequent versions, select **Check for Updates** and then **Update** when a newer build appears. Each channel serves one complete installer. You can skip intermediate builds. The plugin keeps preferences and the recovery switch on flash. If checks fail, confirm the installed channel, GitHub connectivity and the version returned by that channel.

See [troubleshooting](https://github.com/alexphillips-dev/Crimson-Core/wiki/Troubleshooting) for update errors, missing artwork or an inactive theme.

## Install the ZIP build

Extract `Crimson-Core-dev-<VERSION>.zip` and open the `Crimson-Core` directory.

The root `crimson-core.plg` contains the complete plugin. The development installer uses its embedded files even if GitHub is unavailable. Use a trusted copy because Unraid runs installer scripts as root.

1. Keep the filename `crimson-core.plg` unchanged.
2. Transfer **only that file** to the server. For example, in the extracted project directory replace `tower` with your Unraid host and run the following if SSH is enabled.

   ```sh
   scp crimson-core.plg root@tower:/tmp/crimson-core.plg
   ```

3. In the Unraid terminal, run the following command. Plugin Manager handles registration and copying the installer to flash.

   ```sh
   plugin install /tmp/crimson-core.plg
   ```

   Alternatively, if you already have a way to put files on the boot device, place the file at `/boot/crimson-core.plg` and select it in **Plugins → Install Plugin**. Remove that temporary copy after successful installation. Leave the managed copy in `/boot/config/plugins/` alone.

4. Refresh the WebGUI and open **Settings → User Utilities → Crimson Core (Theme)**. On first install without a conflict, expect **Active**, the Crimson palette, Signal tower, Monospace, accent glow, CRT scanlines, signal flicker and plugin integration. Animated artwork and atmospheric particles start on with Subtle intensity and Normal speed. The title, compact spacing and Holidays start off. The login screen uses Signal lake.
5. Check Dashboard, Main, Docker, VMs and Settings. Make sure warning colors, device states, keyboard focus, menus and native controls are legible. Refresh other tabs to pick up changes.

The ZIP installer follows the same update channel as its source branch. Installation and boot use the embedded files. The server needs no Python, Node.js, compiler or external asset host.

## Theme conflicts

![Crimson Core paused with two conflicting themes and a locked enable switch](../screenshots/theme-conflict.png)

On each WebGUI page load, Crimson Core checks Unraid’s installed plugin registry before loading global styles, animation, holiday artwork or companion integrations. Reload tabs after installing or removing a theme. In **Settings → User Utilities → Crimson Core (Theme)**, a **Paused** banner names the conflicting themes and the enable switch stays gray and locked. Turning off the other plugin’s effects leaves it installed.

- To use Crimson Core, uninstall all listed themes from **Plugins** and reload the page. Your saved on/off choice takes effect again, subject to Safe Mode and the DISABLE file.
- To keep Crimson Core off afterward, choose **Restore native theme** while paused. You can still preview and save appearance changes without changing the saved on/off choice.
- Crimson Core never removes another plugin or edits its files. The [detection rules and limits](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility#conflicting-webgui-themes) explain which plugins trigger the pause.

## Login styling

First installs enable **Theme the login screen** with the animated Signal lake scene. Updates and reinstalls keep your choice. Servers upgrading from versions without login settings keep the native sign-in page until you enable the option.

Under **Settings → User Utilities → Crimson Core (Theme) → Login screen**, expand the preview to try a scene. Switch off **Animate background** for a still image or **Theme the login screen** to return to the standard login while keeping the rest of the theme. Save, keep your session open and check the login page in a private window.

The native login template loads `/webGui/styles/default-cases.css` separately from the authenticated WebGUI. On a compatible layout the plugin adds a marked, login-scoped style block containing the current artwork to this RAM file. It leaves the login PHP, form, sign-in logic and allowed request paths intact. The preview contains no credential fields. No Crimson Core JavaScript runs on the login page.

While enabled, `/boot/config/plugins/crimson-core/login.cron` schedules a local PHP check once a minute for server date changes, theme conflicts and persistent bypass. Unchanged content is left alone. A scheduled change takes effect on the next login page load. **Restore native theme**, disabling the option and uninstalling remove the managed block and schedule. Keep the plugin installed while disabling the option if you plan to roll back to an older version without login cleanup.

After installation, Plugin Manager runs a one-time hook that refreshes the schedule once Crimson Core is registered. If the settings file temporarily disappears or becomes unreadable, the login page returns to its native appearance and the existing job keeps checking for recovery. Saving a change with login theming enabled also refreshes registration.

If **Login needs repair** appears after a save, your saved preferences have already reloaded. Check the files listed in the warning. You can disable **Theme the login screen** and save again or reinstall the current version to repair missing files. A damaged block with ambiguous markers requires repair before removal. To bypass the theme, use the instructions below and allow a minute before refreshing login.

### Retry login styling

If login styling is enabled and the sync failed, check **Advanced → Theme health**. Replace any missing artwork, then save or discard pending edits. Choose **Repair login styling** to retry the saved appearance and refresh the schedule without rewriting your preferences. Check **Last login sync** and reload the sign-in page in a private window. A missing bundled file may require reinstalling the current version.

## Disable or recover

To check the native WebGUI temporarily, save or discard edits and choose **Pause in this browser** at the bottom of Settings. Reload any other tabs in this signed-in session. Use **Resume Crimson Core** at the top of Settings or sign out to end the pause. Other sessions and login styling keep their current appearance. Changes saved while paused still apply server-wide. Resume respects Safe Mode, theme conflicts and the persistent recovery file.

- **Normal use** — Choose **Restore native theme** on the settings page and refresh other tabs. If you switched off the theme before a new conflict appeared, saving keeps it off after the conflict clears.
- **Unsupported settings** — Before Save or Restore replaces an unrecognized file, Crimson Core verifies a copy under `/boot/config/plugins/crimson-core/settings.json.<random>.bak`. Restore keeps compatible fields when they form a complete valid configuration. If verification fails, the original stays in place.
- **If files are missing** — The settings page lists the affected files when possible. Choose **Restore native theme** if available, then reinstall from the same channel and reload. If the settings page cannot load or the save handler is unavailable, use the terminal bypass below. Reinstallation preserves preferences.
- **If the page is hard to use** — Open `/Settings/CrimsonCore?crimson-core=off` on your server. This bypasses the theme for that request. Choose **Restore native theme** to save the disabled state. Confirm if prompted to discard unsaved edits. This also recreates a missing `settings.json` with the theme disabled.
- **From a terminal** — Create the persistent bypass file and reload the WebGUI.

  ```sh
  touch /boot/config/plugins/crimson-core/DISABLE
  ```

  Saving appearance changes during Safe Mode or while the file exists preserves the previous activation choice. To stay on the native theme, select **Restore native theme** before ending the bypass. To end the file bypass, run the command below and refresh.

  ```sh
  rm -f /boot/config/plugins/crimson-core/DISABLE
  ```

Advanced shows the server-local time, palette, header and login scene for each readable snapshot. A missing or damaged image or font can block a preview. Replace the upload or reinstall the bundled artwork and reload Settings. Snapshots reference current images and fonts. They cannot restore a replaced file.

**Theme health** checks installed files against the installer inventory, including content checks for scripts, stylesheets and WebGUI pages. A failed check keeps the previous **Last good appearance**. If Settings opens with only recovery controls, use **Restore native theme** or the file bypass above, then reinstall the plugin and reload Settings. Repairing login styling also checks that the native form still uses a supported layout.

If Crimson Core cannot read the saved preferences, it blocks media replacement and removal to protect files that may still be in use. Back up the preferences and uploads before repairing the settings file. When choosing multiple files, let uploads finish before leaving the editor. Discard reverts unsaved choices but cannot recover deleted files.

## Update and roll back

In the installer test, stable `2026.12.25.05` left the expanded Dev settings file intact and fell back to native styling. Reinstalling Dev restored the saved appearance. For a rollback to stable, restore your compatible stable backup before saving again.

For new offline builds, repeat the local installation with a newer version. If you are testing a rebuild at the same version or intentionally rolling back, disable the theme, keep a copy of your settings and use a verified installer. The explicit `forced` argument permits reinstalling the same or an older version.

```sh
plugin install /tmp/crimson-core.plg forced
```

To switch channels, install the [destination URL](https://github.com/alexphillips-dev/Crimson-Core/wiki/Installation) over the current plugin. Prefer a newer version. Back up your preferences and follow the forced installation procedure above if you must switch to an equal or older build. Check the title in **Plugins** and run **Check for Updates** to confirm the destination channel.

A manual install keeps a valid next-boot update if it is newer and uses the same channel. It clears a superseded update or one from the other channel. If a download replaces the file during cleanup, the installer preserves the replacement and reports the conflict. Failed login cleanup during removal leaves the queued installer intact.

If the queued file identifies Crimson Core and its official channel but fails date or payload checks, the installer moves it to `/boot/config/plugins/crimson-core/.queued.XXXXXXXX/installer.bak` and prints the exact path. This lets a repair finish without applying the damaged update on reboot. Install and removal both stop before altering an unrecognized queue entry. Current packages must include every file in the runtime inventory and their release metadata. Older releases use a smaller compatibility check for the files shipped at the time. Inspect `/boot/config/plugins-nextboot/crimson-core.plg` before retrying.

## Remove

Use **Plugins → Installed Plugins → Crimson Core → Remove**, or run the following command from the Unraid terminal.

```sh
plugin remove crimson-core.plg
```

Reload open tabs. Removal clears the plugin runtime and its verified next-boot installer. A replacement downloaded during removal stays in the queue. Identifiable damaged packages are preserved in the backup location above. It preserves `/boot/config/plugins/crimson-core/settings.json` and any `DISABLE` file. The installer writes first-install settings only when both the runtime and preferences directories are absent. An older installation with an empty preferences directory stays on the native theme. To start fresh, uninstall the plugin and move the entire `/boot/config/plugins/crimson-core/` directory to a backup location before reinstalling.

## What runs

The installer verifies a SHA-256 digest of the embedded archive before unpacking, stages a new WebGUI directory and restores the previous one if the final rename fails. It only replaces a runtime directory bearing the Crimson Core ownership marker. The embedded digest checks for damage. Its value comes from the same installer, so confirm the source of the installer separately.

First-install preferences are written in a temporary directory on flash. The installer publishes the complete directory only if the destination is still absent. A failed preference write can be retried after correcting the storage problem. Preferences restored from backup during setup take priority over defaults.

| Location | Purpose |
| --- | --- |
| `/usr/local/emhttp/plugins/crimson-core/` | Runtime pages, styles and local assets, recreated at boot |
| `/boot/config/plugins/crimson-core.plg` | Plugin Manager's persistent copy |
| `/boot/config/plugins/crimson-core/` | Preferences and recovery switch |
| `/var/run/crimson-core.lock` | Temporary file used to serialize installation and removal |

For the underlying interfaces, see Unraid's [7.2.0 plugin manager](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.plugin.manager/scripts/plugin) and [Install Plugin page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.plugin.manager/PluginInstall.page).
