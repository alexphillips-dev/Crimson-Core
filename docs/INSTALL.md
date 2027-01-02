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

For a particular release, download its manifests, packages and SHA256SUMS together. In a clean directory run `sha256sum --check SHA256SUMS`. Only install the plugins you want.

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

For subsequent versions, select **Check for Updates** and then **Update** when a newer build appears. Each installed plugin has an independent update entry. You can skip intermediate builds. The plugin keeps preferences and the recovery switch on flash. If checks fail, confirm the installed channel, GitHub connectivity and the version returned by that channel.

See [troubleshooting](https://github.com/alexphillips-dev/Crimson-Core/wiki/Troubleshooting) for update errors, missing artwork or an inactive theme.

## Install the ZIP build

Extract `Crimson-Core-dev-<VERSION>.zip` and open the `Crimson-Core` directory.

The ZIP contains source, both manifests and the combined offline demonstration. It excludes built packages. Plugin Manager needs GitHub access for the first download unless the exact package is already cached. For offline installation, place the verified versioned tar.xz from the matching release at the FILE path specified in the manifest before installing the .plg.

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

4. Refresh the WebGUI and open **Settings → User Utilities → Crimson Core (Theme)**. Core alone leaves native sign-in in place.
5. Check Dashboard, Main, Docker, VMs and Settings. Make sure warning colors, device states, keyboard focus, menus and native controls are legible. Refresh other tabs to pick up changes.

The ZIP installer follows its source branch. Keep the verified archive on flash so Plugin Manager can reuse it at boot.

## Theme conflicts

![Crimson Core paused with two conflicting themes and a locked enable switch](../screenshots/theme-conflict.png)

On each WebGUI page load, Crimson Core checks Unraid’s installed plugin registry before loading global styles, animation, holiday artwork or companion integrations. Reload tabs after installing or removing a theme. In **Settings → User Utilities → Crimson Core (Theme)**, a **Paused** banner names the conflicting themes and the enable switch stays gray and locked. Turning off the other plugin’s effects leaves it installed.

- To use Crimson Core, uninstall all listed themes from **Plugins** and reload the page. Your saved on/off choice takes effect again, subject to Safe Mode and the DISABLE file.
- To keep Crimson Core off afterward, choose **Restore native theme** while paused. You can still preview and save appearance changes without changing the saved on/off choice.
- Crimson Core never removes another plugin or edits its files. The [detection rules and limits](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility#conflicting-webgui-themes) explain which plugins trigger the pause.

## Login styling

Core has no login renderer, artwork or recurring login job. The optional **Crimson Core Login** plugin changes the sign-in background and panel with CSS. It is distributed manually, outside Community Applications.

1. Finish pending updates to the combined version first. Reboot if you have a pending next-boot update. An older installer may reject a queued external package.
2. Upgrade Core to the split version or remove the old combined plugin. Core retires the legacy block in the RAM copy of `default-cases.css`, the old job and its registration hook. Unrelated CSS remains intact.
3. Paste the following Dev URL into **Plugins → Install Plugin**. The Login screen tab also provides the URL for Core’s channel. Use the same channel for both plugins. Never install the companion alongside a combined build.

```text
https://raw.githubusercontent.com/alexphillips-dev/Crimson-Core/dev/crimson-core-login.plg
```

4. Reload **Settings → User Utilities → Crimson Core (Theme) → Login screen**. Preview your scene, adjust its controls and use the shared **Save changes** button. An active holiday temporarily replaces the selected scene. You can exclude the date in **Holidays**.
5. Keep an authenticated tab open and test in a private window. Check sign-in, SSO and password recovery. Use only images suitable for public display.

On first install the companion reads compatible prior settings and copies a valid login upload into its own directory. Core retains the original image and saves prior preferences in `settings.combined.json` before subsequent edits. Reinstalls use the companion’s own preferences. The companion reads saved colors, scheduled appearance, holiday choices and motion preferences from Core. If you previously scheduled login scenes, turn off **Imported timed looks** to use the previewed scene all day. Saving a change refreshes the login design. Reload an already open sign-in page to see the result.

### Retry login styling

In Core’s **Login screen** tab, choose **Refresh login styling** to retry the saved settings and schedule. The companion registers `/boot/config/plugins/crimson-core-login/login.cron` while enabled. For immediate recovery choose **Restore native login** or remove **Crimson Core Login** from Plugins.

If **Repair needed** appears, update or reinstall Login and reload Settings. Core keeps its own settings available while Login is incomplete. A missing schedule can be recreated with **Refresh login styling**. If the file contains unfamiliar commands, inspect it first. The plugin leaves unrecognized schedules untouched.

When you edit both plugins, Core saves first. If only Login fails, your WebGUI changes are already saved. Retry the login changes or choose **Discard** to return to the saved settings. If another tab changed the same settings, reload and review them before trying again.

Login stays inactive without Core, even if old Core settings remain on flash. Removing Core restores native sign-in and stops the login schedule. Installing Core again resumes your saved login preference. If the editor is damaged, open `/plugins/crimson-core-login/panel.php?recovery=1` on your server while signed in to restore native login. Remove the companion before downgrading to a combined version. Keep private backups of both folders on flash.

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

Advanced shows the server-local time, palette and header for each readable snapshot. A missing or damaged image or font can block a preview. Replace the upload or reinstall the bundled artwork and reload Settings. Snapshots reference current images and fonts. They cannot restore a replaced file.

**Theme health** checks installed files against the installer inventory, including content checks for scripts, stylesheets and WebGUI pages. A failed check keeps the previous **Last good appearance**. If Settings opens with only recovery controls, use **Restore native theme** or the file bypass above, then reinstall the plugin and reload Settings.

If Crimson Core cannot read the saved preferences, it blocks media replacement and removal to protect files that may still be in use. Back up the preferences and uploads before repairing the settings file. When choosing multiple files, let uploads finish before leaving the editor. Discard reverts unsaved choices but cannot recover deleted files.

## Update and roll back

In the installer test, stable `2026.12.25.05` left the expanded Dev settings file intact and fell back to native styling. Reinstalling Dev restored the saved appearance. For a rollback to stable, restore your compatible stable backup before saving again.

For new offline builds, repeat the local installation with a newer version. If you are testing a rebuild at the same version or intentionally rolling back, disable the theme, keep a copy of your settings and use a verified installer. The explicit `forced` argument permits reinstalling the same or an older version.

```sh
plugin install /tmp/crimson-core.plg forced
```

To switch channels, install the [destination URL](https://github.com/alexphillips-dev/Crimson-Core/wiki/Installation) over the current plugin. Prefer a newer version. Back up your preferences and follow the forced installation procedure above if you must switch to an equal or older build. Check the title in **Plugins** and run **Check for Updates** to confirm the destination channel.

A manual install keeps a valid next-boot update if it is newer and uses the same channel. It clears a superseded update or one from the other channel. If a download replaces the file during cleanup, the installer preserves the replacement and reports the conflict. Failed login cleanup during removal leaves the queued installer intact.

An interrupted download may leave a package without its installer. If that file would overwrite the same version with different bytes on reboot, a manual install preserves it as `package.bak` in the affected plugin’s `.queued.XXXXXXXX` directory and prints its location.

If the queued file identifies Crimson Core and its official channel but fails date or payload checks, the installer moves it to `/boot/config/plugins/crimson-core/.queued.XXXXXXXX/installer.bak` and prints the exact path. This lets a repair finish without applying the damaged update on reboot. Install and removal both stop before altering an unrecognized queue entry. Current packages must include every file in the runtime inventory and their release metadata. Older releases use a smaller compatibility check for the files shipped at the time. Inspect `/boot/config/plugins-nextboot/crimson-core.plg` before retrying.

## Remove

Use **Plugins → Installed Plugins → Crimson Core → Remove**, or run the following command from the Unraid terminal.

```sh
plugin remove crimson-core.plg
```

Reload open tabs. Removal clears the plugin runtime and its verified next-boot installer. A replacement downloaded during removal stays in the queue. Identifiable damaged packages are preserved in the backup location above. It preserves `/boot/config/plugins/crimson-core/settings.json` and any `DISABLE` file. The installer writes first-install settings on fresh installs with no registration, runtime or saved preferences. To start fresh, uninstall the plugin and move the entire `/boot/config/plugins/crimson-core/` directory to a backup location before reinstalling.

## What runs

The installer verifies a SHA-256 digest of the downloaded or cached archive before unpacking, stages a new WebGUI directory and restores the previous one if the final rename fails. It only replaces a runtime directory bearing the Crimson Core ownership marker. The embedded digest checks for damage. Its value comes from the same installer, so confirm the source of the installer separately.

First-install preferences are written in a temporary directory on flash. The installer publishes the complete file only if the destination is still absent. A failed preference write can be retried after correcting the storage problem. Preferences restored from backup during setup take priority over defaults.

| Location | Purpose |
| --- | --- |
| `/usr/local/emhttp/plugins/crimson-core/` | Runtime pages, styles and local assets, recreated at boot |
| `/boot/config/plugins/crimson-core.plg` | Plugin Manager's persistent copy |
| `/boot/config/plugins/crimson-core/` | Core preferences, recovery switch and cache |
| `/usr/local/emhttp/plugins/crimson-core-login/` | Optional runtime and login artwork |
| `/boot/config/plugins/crimson-core-login/` | Companion preferences, upload, cached package and optional schedule |
| `/var/run/crimson-core.lock` | Temporary file used to serialize installation and removal |

For the underlying interfaces, see Unraid's [7.2.0 plugin manager](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.plugin.manager/scripts/plugin) and [Install Plugin page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.plugin.manager/PluginInstall.page).
