# Install, verify and recover

The target is Unraid 7.2.0 or later. Start on a test server and keep a terminal or SSH session open for the first activation. Disable any other whole-WebGUI theme first. Keep your usual Unraid display settings.

## Install the ZIP build

Extract `Crimson-Core-dev-<VERSION>.zip` and open the `Crimson-Core` directory. If a different theme is already installed, disable it first. Crimson Core reads only its own settings directory.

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

4. Refresh the WebGUI and open **Settings → User Utilities → Crimson Core**. A fresh installation starts disabled. Enable the theme and save. If you installed it before, the saved preferences will apply.
5. Check Dashboard, Main, Docker, VMs and Settings. Make sure warning colors, device states, keyboard focus, menus and native controls are legible. Refresh other tabs to pick up changes.

The ZIP build has no online update URL. Plugin Manager may show an unknown update status. Installation and boot use the embedded files. The server needs no Python, Node.js, compiler or external asset host.

## Disable or recover

- **Normal use** — Choose **Restore native theme** on the settings page and refresh other tabs.
- **If the page is hard to use** — Open `/Settings/CrimsonCore?crimson-core=off` on your server. This bypasses the theme for that request. Choose **Restore native theme** to save the disabled state.
- **From a terminal** — Create the persistent bypass file and reload the WebGUI.

  ```sh
  touch /boot/config/plugins/crimson-core/DISABLE
  ```

  To end the bypass, first save the desired settings. Then run the command below and refresh. Previously enabled settings can become active again.

  ```sh
  rm -f /boot/config/plugins/crimson-core/DISABLE
  ```

## Update and roll back

For new offline builds, repeat the local installation with a newer version. If you are testing a rebuild at the same version or intentionally rolling back, disable the theme, keep a copy of your settings and use a verified installer. The explicit `forced` argument permits reinstalling the same or an older version.

```sh
plugin install /tmp/crimson-core.plg forced
```

After the project publishes a stable GitHub Release, **Plugins → Install Plugin** can use the following address. It only works for a public release containing the named asset.

```text
https://github.com/alexphillips-dev/Crimson-Core/releases/latest/download/crimson-core.plg
```

Use **Force Install** only when deliberately switching from an offline installer with the same version. The release installer registers that address for subsequent Plugin Manager checks. A branch push alone will leave the channel unpublished.

## Remove

Use **Plugins → Installed Plugins → Crimson Core → Remove**, or run the following command from the Unraid terminal.

```sh
plugin remove crimson-core.plg
```

Reload open tabs. Removal clears the plugin runtime and any pending next-boot installer. It preserves `/boot/config/plugins/crimson-core/settings.json` and any `DISABLE` file. To return to first-install defaults, back up and move those two files out of the plugin directory while the plugin is uninstalled.

## What runs

The installer verifies a SHA-256 digest of the embedded archive before unpacking, stages a new WebGUI directory and restores the previous one if the final rename fails. It only replaces a runtime directory bearing the Crimson Core ownership marker. The embedded digest checks for damage. Its value comes from the same installer, so confirm the source of the installer separately.

| Location | Purpose |
| --- | --- |
| `/usr/local/emhttp/plugins/crimson-core/` | Runtime pages, styles and local assets, recreated at boot |
| `/boot/config/plugins/crimson-core.plg` | Plugin Manager's persistent copy |
| `/boot/config/plugins/crimson-core/` | Preferences and recovery switch |
| `/var/run/crimson-core.lock` | Temporary file used to serialize installation and removal |

For the underlying interfaces, see Unraid's [7.2.0 plugin manager](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.plugin.manager/scripts/plugin) and [Install Plugin page](https://github.com/unraid/webgui/blob/7.2.0/emhttp/plugins/dynamix.plugin.manager/PluginInstall.page).
