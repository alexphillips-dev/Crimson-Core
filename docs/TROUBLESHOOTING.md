# Troubleshooting Crimson Core

[Crimson Core wiki](https://github.com/alexphillips-dev/Crimson-Core/wiki) · [Online guide](https://github.com/alexphillips-dev/Crimson-Core/wiki/Troubleshooting)

## Restore access first

If a page is difficult to use, open `/Settings/CrimsonCore?crimson-core=off` on your server. This bypass applies to one request. Choose **Restore native theme** and refresh open tabs to keep the native interface while retaining your appearance choices.

If the sign-in page is affected, keep any working session open. From an Unraid terminal or SSH session, run the following command.

```sh
touch /boot/config/plugins/crimson-core/DISABLE
```

Reload the WebGUI. Allow up to a minute for login styling to refresh, then reopen the login page. See [persistent recovery](https://github.com/alexphillips-dev/Crimson-Core/wiki/Recovery) before ending the bypass.

If a renderer, profile or calendar file is damaged, the scheduled check can still remove Crimson Core’s login rules. It keeps retrying while the installation needs repair. If login styling remains after the next check, reinstall the plugin to restore the cleanup helper. Avoid replacing the shared stylesheet because it can contain rules from other plugins.

If **Repair login styling** cannot refresh the schedule, check that Unraid’s `/usr/local/sbin/update_cron` is available and executable. Repair retries registration without rewriting your appearance preferences. An existing `login.cron` file alone cannot confirm that the scheduler loaded it.

## Theme and appearance

Open **Settings → User Utilities → Crimson Core (Theme)** to check the status banner. **Theme health** checks the installed files against the package inventory, including fonts, icons, calendars, textures and port hints. It also verifies the active regional calendar before applying an override. A damaged calendar leaves your ordinary theme in place. An **Unverified** companion may be missing its page or other expected files. Check its installation in **Plugins** before using the integration.

| Symptom | What to check |
| --- | --- |
| Theme stays off | Check **Enable Crimson Core**, Safe Mode, the `DISABLE` file and any warnings about missing files. Save changes and reload other tabs. Reinstalls retain a previous opt-out. |
| Enable switch is gray | A **Paused** banner lists [detected global themes](https://github.com/alexphillips-dev/Crimson-Core/wiki/Compatibility#conflicting-webgui-themes). Even an inactive theme can be registered. To use Crimson Core, uninstall the listed themes and reload. [Report incorrect detection](https://github.com/alexphillips-dev/Crimson-Core/issues/new?template=plugin_compatibility.yml) if the plugin has a different purpose. |
| Header is missing | Widen the window beyond 850 pixels. Check artwork opacity and the selected scene. The optional title needs more than 1120 pixels. |
| Uploaded banner is missing | In Unraid **Settings → Display Settings**, enable **Show banner** and confirm the upload. Select **Use Custom banner** in Crimson Core. The offline preview cannot access your upload. |
| Palette or artwork is locked | **Holidays** uses the server’s local date. Check the [calendar](https://github.com/alexphillips-dev/Crimson-Core/wiki/Holiday-Themes#holiday-calendar). Turn off Holidays and save to restore your normal choices immediately. The offline preview follows the browser’s date. |
| Login still looks native | Check **Theme the login screen** and save. Open a private window while keeping your existing session open. Upgrades from builds without login styling leave it off. For **Login needs repair**, follow [login styling](https://github.com/alexphillips-dev/Crimson-Core/wiki/Login-Screen). |
| An animation is still | Check **Reduce motion** and the device’s reduced-motion preference. Header motion uses **Animated artwork**. Login motion uses **Animate background**. Return to the visible tab to resume header playback. |
| Save reports newer preferences | Another tab may have saved first. Reload and apply your changes to the latest settings. For unreadable preferences, review the [backup behavior](https://github.com/alexphillips-dev/Crimson-Core/wiki/Recovery) before saving. |

## Slow pages and plugin conflicts

1. Repeat the same action on the same page with **Reduce motion** enabled. Save and reload. For a login-only issue, switch off **Animate background**.
2. For a companion plugin, try disabling **Plugin integration** and reloading. In Apps, compare Classic cards with your previous style and note whether Community Applications is on stable or beta.
3. Compare the affected page with styling bypassed. Append `?crimson-core=off` to its URL, or `&crimson-core=off` if it already has query parameters. Restore your preferred settings afterward.
4. If the problem persists, include the slow action, last working version, browser, device and the results of any checks you tried in a [performance report](https://github.com/alexphillips-dev/Crimson-Core/issues/new?template=performance_issue.yml).

## Updates, removal and reset

- **Update unavailable.** Check the plugin title and version, GitHub connectivity and [update instructions](https://github.com/alexphillips-dev/Crimson-Core/wiki/Updates-and-Removal#update-in-place). Early builds without an update URL need a manual installation over the existing copy.
- **Wrong update channel.** Stable appears as **Crimson Core** and development as **Crimson Core - Dev**. Follow [switching channels](https://github.com/alexphillips-dev/Crimson-Core/wiki/Updates-and-Removal#switch-channels). Install one channel at a time.
- **Installation or removal failed.** Let any current plugin operation finish. Keep the relevant error lines. If the login cleanup helper is missing, repair the installation from the same channel before retrying removal. Leave unrecognized directories and queued installers intact for inspection.
- **Remove the plugin.** Follow [Remove](https://github.com/alexphillips-dev/Crimson-Core/wiki/Updates-and-Removal#remove-crimson-core) and refresh open tabs. Uninstalling preserves preferences on flash.
- **Start fresh.** After successful removal, move the entire `/boot/config/plugins/crimson-core/` directory to a private backup location. This includes the persistent bypass file if present. The next install will enable the theme and login styling by default unless a conflict blocks activation.

## Get help

[Choose an issue form](https://github.com/alexphillips-dev/Crimson-Core/issues/new/choose). Include the Crimson Core version and channel, Unraid build, affected page and reproduction steps. Redact names, addresses, credentials, tokens and private URLs. Avoid full diagnostics and configuration files. [Report vulnerabilities privately](https://github.com/alexphillips-dev/Crimson-Core/wiki/Reporting-Issues#security).
