# Unraid persistence checks

Run these tests when changing theme behavior on Docker, VMs or FolderView pages. The native and themed runs start from matching synthetic data in separate browser contexts. The tests compare the writes and check expected results after reload. A defect in both runs still fails the expected-state checks.

## Native Docker and VMs

Use a trusted local [Unraid WebGUI 7.4.1 checkout](https://github.com/unraid/webgui/tree/6ed056248a1ffa5d99f1bf4339aab43d50bddd68). The test executes selected PHP and JavaScript from that checkout and needs the project's Python browser dependencies, Chromium and PHP CLI. From the Crimson Core repository root, set the path to the checkout's plugins directory and run the test.

```sh
export CRIMSON_CORE_WEBGUI_PLUGINS="/path/to/webgui/emhttp/plugins"
python3 -B tests/host_persistence.py --plugins "$CRIMSON_CORE_WEBGUI_PLUGINS"
```

[scripts/check.py](../scripts/check.py) also runs the native simulation and measures File Manager cursor alignment against Unraid’s Ace editor when that environment variable is set. The editor test checks glyph positions in Chromium, Firefox and WebKit with the host font loaded.

The [browser test](../tests/host_persistence.py) uses the installed theme hook, Unraid's jQuery UI sortable and switch widget, the page callbacks, the Docker PHP row renderer and simplified VM rows with paired details. It enables autostart, sets a Docker wait, drags a row, reloads, disables autostart and reloads again. It checks the saved order with native row indices, sibling waits and independent autostart entries.

Browser writes are intercepted on loopback. Extracted handlers from both UserPrefs files, Docker UpdateConfig and the VMajax autostart branch run under PHP CLI with file access restricted to each temporary state directory. A file-backed stand-in represents libvirt's domain flags. The test needs no Docker daemon, hypervisor, root permissions or live server credentials.

## FolderView Plus

With a trusted [FolderView Plus checkout](https://github.com/alexphillips-dev/FolderView-Plus/tree/f4e72c90110fe1c0099a30b687c8e73ecd0884ba), its Node dependencies and its Playwright Chromium installed, include the Plus cases in the same command.

```sh
python3 -B tests/host_persistence.py --plugins "$CRIMSON_CORE_WEBGUI_PLUGINS" \
  --plus "/path/to/FolderView Plus"
```

The [Plus adapter](../tests/plus_persistence.mjs) loads the checkout's production runtime and test helpers in their own local fixtures. It checks both Docker row placement modes against the PHP start-order model, grouped and individual autostart writes, expansion persistence, a simulated save conflict, and nested VM membership through expansion, collapse and a second visit. It verifies that Plus sees the theme only on the enabled visits. The Plus fixture supplies synthetic server responses.

## FolderView 1, 2 and 3

Run the existing [compatibility matrix](../tests/folderview_matrix.py) for each local Git checkout. This checks source contracts and uses each edition's real CSS with simulated folder creation, keyboard and pointer actions, saved preferences and reloads.

```sh
for edition in folder.view folder.view2 folder.view3; do
  python3 -B tests/folderview_matrix.py --edition "$edition" --repo "/path/to/$edition" || exit 1
done
```

These checks cover reproducible browser interactions. Live verification still matters for the server's actual storage, virtualization services, plugins, permissions and workload.
