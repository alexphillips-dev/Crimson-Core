# Changelog

## 2027.01.01.05

- Keep WebGUI settings available through incomplete Login updates. Detect missing schedules, reject stale image changes and restore native sign-in even if the renderer or scheduler fails.
- Keep drafts consistent after a partial save, companion removal or overlapping profile imports. Preserve explicit native settings and isolate imported login schedules.
- Recover incomplete login previews and match light mode and seasonal colors across galleries, previews and sign-in.
- Protect next-boot caches from interrupted or mismatched updates and retire Login styling safely when Core is removed.

## 2027.01.01.04

- Explain what Crimson Core Login adds, how it uses the holiday calendar and why it installs separately. Show installation, first-use and recovery guidance in the Login screen tab.

## 2027.01.01.03

- Manage Login directly in Crimson Core with one live preview and shared Save, Discard and Undo controls. Update both plugins and reload Settings.
- Follow Core’s holiday calendar, colors and rotation on the sign-in screen. Keep login artwork and preferences in the optional companion.
- Remove the duplicate User Utilities tile. Login waits for Core, restores native sign-in when Core is removed and resumes saved preferences when Core returns.

## 2027.01.01.02

- The Login screen tab now explains why login styling needs a separate companion and links to the Community Applications review. Updated English, Spanish and Simplified Chinese instructions.

## 2027.01.01.01

- Crimson Core now themes only the signed-in WebGUI. Upgrading restores native sign-in and retires the legacy login job and hook.
- Install Crimson Core Login separately from the Login screen tab to use animated login scenes, uploads and holiday artwork. The companion has independent settings, removal and updates. Prior designs are imported on first installation.
- Both installers now use versioned packages with SHA-256 verification and a local boot cache. Complete pending legacy updates before switching versions.

## 2026.12.31.09

- Animate 16 built-in and 57 holiday login scenes at Adaptive quality with individual environmental movement, lights, reflections and occasional events.
- Choose login animation intensity, frame rate, idle timeout and holiday intensity separately. Existing installs follow their previous WebGUI rate and timeout.
- Preview login effects in the gallery and holiday calendar. Subtle mode and 15 fps reduce the number of moving layers, and reduced motion still takes priority.

## 2026.12.31.08

- Redraw all 16 built-in header and sign-in pairs with environment-specific movement, lighting and detail.
- Illustrate 57 seasonal scenes for the WebGUI and login, including 16 new designs for existing calendar dates. Saved skips and calendar choices are preserved.
- Browse by category, favorite scenes on this browser and compare the header and login at desktop, ultrawide and phone sizes before choosing.
- Match background patterns to rotating and seasonal artwork, and position lightweight sign-in motion around each scene’s focal point.
- Keep inactive artwork out of the login response and load gallery styles on demand. Maintain compatibility with older queued installers.

## 2026.12.31.07

- Anchor all three New Year’s Eve clock hands to one hub, add minute marks and sync the live header to server time independent of animation speed.
- Correct holiday rotation, lighting and attachment details across headers, previews and login artwork, including right-side clock orientation.
- Keep holiday artwork retries from reading incomplete settings while the form is loading.

## 2026.12.31.06

- Reduce redundant styling work during Docker and VM list construction, including hidden advanced metrics and folder labels.
- Skip redundant FolderView Plus repaint signals when appearance tokens stay unchanged.
- Check switch and read-more behavior across refreshes, and track rendering costs for collapsed, mixed and expanded folders.

## 2026.12.31.05

- Show healthy CPU load in green on the Dashboard and in the settings preview. Keep warning and critical thresholds, network colors and monochrome mode intact.

## 2026.12.31.04

- Separate Docker and VM response-to-frame time from total load time. Compare paired runs, timing spread and forced layout by stage.
- Reduce redundant style checks during list insertion and simplify status styling without changing native row geometry.
- Hand off list startup before folder sorting, combine pending theme repaints and skip collapsed member accents. Honor the independent FolderView Pro setting.
- Add paired native and themed list benchmarks, nested folder checks and idle rendering tests for Docker and VMs.

## 2026.12.31.03

- Refresh Settings after comparisons and keep native theme recovery available when core modules are damaged.
- Keep CPU alerts consistent across Celsius and Fahrenheit and show failed or degraded pool members in widget headers.
- Match diagnostics to session artwork, system profiles and browser overrides. Retire old timings when artwork or listing height changes.
- Verify selected artwork and recovery copies, reject broken login previews and protect settings responses from damaged login code.
- Verify login stylesheet and schedule cleanup before removal. Preserve the installation when cleanup fails.
- Report missing media while disabled, keep repaired fonts available after a label warning and clear outdated profile feedback.

## 2026.12.31.02

- Protect the previous settings when a save fails and retain the last good appearance when a holiday calendar is damaged.
- Keep custom temperature alerts on active pool drives and honor low free-space warnings when Unraid displays raw bytes.
- Preserve inactive custom colors and device fonts across presets and omit unused preferences from exported looks.
- Match sign-in colors and timed artwork to the preview, including server midnight and seasonal overrides.
- Detect damaged runtime files and seasonal artwork in Theme health and keep incomplete modules from printing into Unraid pages.
- Separate recovery and pause states in diagnostics, exclude older rendering setups from timings, and keep font removal and comparison controls in sync.

## 2026.12.31.01

- Refine Smoked glass, Solid and Terminal sign-in panels with palette-aware details, clearer focus and compact layouts.
- Preview Desktop, Ultrawide and Phone framing or inspect the artwork alone. Keep uploaded images readable with the panel on the right.
- Add detail and motion to all 16 login scenes, refine panoramic lighting, water, rain and transit, and trim unused login effects.

## 2026.12.30.24

- Refine the task bar, sidebar, SVG icons and keyboard focus. Remove the Tools search bar and keep optional search on Users.
- Improve Community Applications and Modern App Store cards, badges, updates, menus, dialogs and feedback on wide and narrow screens.
- Preview Dashboard graphs, thresholds, storage, Docker and VM layouts in Settings. Browse palette-aware surface thumbnails and compare saved settings with your draft.
- Clarify layout controls, changed settings, color feedback and mobile previews. Keep comparisons current when another theme pauses Crimson Core.
- Recognize earlier queued builds without the new comparison script during updates.

## 2026.12.30.23

- Place both Interface dropdowns below the Dashboard widget title with the standard heading spacing and keep traffic readings on their own row.

## 2026.12.30.22

- Align GPU Statistics headings, device details and live meters for NVIDIA cards, keeping the native controls and passthrough states.
- Keep the Interface title together, wrap network selectors and remove gray status backgrounds from array and pool drives.

## 2026.12.30.21

- Use solid Dashboard widget headers. Align the Unassigned and IPMI icons, titles and controls, remove empty lines and show the IPMI chart icon only with a reading.
- Remove the shaded status block in Unassigned while keeping disk indicators and warnings visible.

## 2026.12.30.20

- Add six surface styles, semantic color controls, adjustable borders, spacing, corners and shadows. Refine native controls and load galleries on demand.
- Style Dashboard widgets, native charts and meters. Choose accent placement, graph treatment and independent CPU and memory display thresholds.
- Clarify Main device identities, filesystem labels, live read and write counters, errors and parity progress. Keep native status and disk actions.
- Refine Docker and VM states, mappings, meters and FolderView groups. Add independent icon background and network label controls under Layout.

## 2026.12.30.19

- Give Main slim Used and Free meters, readable values, independent totals and hover details. Preserve native percentages and text-only displays.
- Preview five styles, three color modes, percentage labels and an optional low-space warning under Colors. Follow Unraid drive limits or choose custom display thresholds.
- Style Dashboard storage and compatible Unassigned Devices meters through the same live updates as temperatures without polling.

## 2026.12.30.18

- Replace the temperature column tint with a smooth thermal spectrum on Main and Dashboard. Keep power, units and native alerts intact.
- Preview spectrum, status, theme accent or native readings under Colors. Tune drive and sensor ranges, interpolation, glow, weight and units.
- Follow Unraid drive thresholds and compatible sensor updates locally, including Fahrenheit, pools, Unassigned Devices, System Temp and GPU Statistics.

## 2026.12.30.17

- Resume development after 2026.12.30.16. This build has the same theme features and settings as the stable release and follows the Dev update channel.

## 2026.12.30.16

- Feature — Upload a PNG, JPEG or WebP background for the signed-in WebGUI. Expand the preview to check it at screen size and adjust opacity independently of the header and login screen.
- Feature — Name a three-color palette and set its border, accent and secondary accent. Save combinations in theme profiles or keep using the original single-accent Custom option.
- Feature — Upload WOFF2, WOFF, TTF or OTF fonts in batches from one library with no fixed font count. Repeated files reuse existing entries. Preview fonts in the Body typeface gallery and choose separate faces for body text, headings, numbers and code.
- Feature — Enter a font family installed on your devices. Each device uses its own copy or falls back to the system font. File Manager keeps a fixed-width editor so text columns line up.
- Feature — Turn on the header appearance switch under Colors to choose Light, Dark or Follow system for one browser. Open themed tabs stay in sync. Resume saved appearance returns to the server schedule without changing other browsers or the login screen.
- Feature — Choose from 31 country calendars or International, with local dates for 185 areas in nine countries. Browse by month and year, filter upcoming or skipped dates and adjust whole categories or individual occasions.
- Feature — Choose actual dates, observed dates or both and set how long multi-day celebrations last. Preview a holiday on the header and login screen without changing your saved look. Your existing exclusions carry forward across regions.
- Artwork — Explore 41 illustrated holidays, including 19 new themes. Each occasion has a redrawn panoramic banner and login scene with its own landmarks and motion. Previews play the real artwork and honor reduced motion, visibility, idle and frame-rate settings.
- Integrations — Manage 50 switches in nine groups, including 28 additions for storage, backups, containers, monitoring, networking and utilities. Filter by installed plugins or items needing attention, see detected versions, open settings and change groups together.
- Compatibility — Updated Compose Manager Plus, ZFS Master NG, User Scripts Enhanced, CA Next and native File Manager styling. Both FanCtrl Plus editions are supported. FolderView Plus takes priority and refreshes when named palette colors change.
- Apps — Enhanced is the default card design. Preview Enhanced, Compact, Glass, Minimal, Terminal or Native in Settings. Cards align titles, descriptions and actions, with clearer badges, favorites, selection, keyboard focus and action feedback.
- Apps — Desktop search is centered with the clear button at the right edge. Suggestions, menus, pagination and dialogs stay accessible with either sidebar width. The beta report link clears Home, and expanded menus keep a single highlight clear of the text.
- Artwork — The Beta CA sidebar and offline Apps preview feature the Crimson Core eye. Watch for glances, double blinks, spinning rings and a rare black-and-red transformation. The eye rests when idle or offscreen and preserves the native reload action and report link.
- Improvement — Unraid’s action bar adapts spacing and hides the horizontal scrollbar while keeping crowded actions reachable by scrolling or keyboard. Mobile task windows and focus indicators fit smaller screens.
- Improvement — Dashboard meters, CPU grids, VM readings and device values fit narrow tiles. Modern, Glass and Terminal group Array Operation controls together. Apps controls remain reachable when plugin styling is off.
- Improvement — Docker and VM tabs show feedback when a list takes time to load, reflect native status changes and indicate expanded VM rows. Empty lists and lists with only orphaned entries finish promptly.
- Fix — Docker port hints flag connected UDP ports for review and distinguish an active listener from a container that merely lists the same number. Unraid retains control of Apply.
- Diagnostics — Docker and VM comparisons wait for actual list results and separate measurements by build, workload, appearance, schedule, viewport and navigation. FolderView Pro and Docker Folders costs appear separately. Start a fresh comparison after updating.
- Diagnostics — Theme health identifies missing artwork, port helpers and incomplete companion installations. Review the diagnostics locally before opening an issue. Clearing or changing measurements removes stale previews, and comparison buttons fit narrow phones.
- Settings — Background and font uploads open expanded. Overview no longer tracks or displays release history. The region selector lines up with the other holiday controls. Save and Discard handle pending uploads and oversized drafts separately.
- Fix — Keyboard focus now loads header and login artwork thumbnails even when the browser delays a scroll notification. Other offscreen cards stay unloaded until needed.
- Reliability — Profile capture, updates, imports and exports validate choices consistently. Settings and recovery snapshots use the same UTF-8 storage rules. Invalid clocks, damaged fonts, missing media and changes in another tab receive earlier checks.
- Reliability — A newly selected image replaced in another tab must be reviewed again before saving, including in scheduled looks. Discard preserves stored uploads and font choices. Restore asks before discarding unsaved edits and protects newer settings.
- Fix — Login previews follow server appearance, show when login styling is disabled and pause offscreen. Named swatches survive appearance changes. Native comparison and recovery views hide the browser switch. Preview opacity, light colors and effects presets follow the active settings.
- Reliability — The WebGUI and login screen share the offline calendar. Open pages refresh at midnight. Damaged calendars fall back to the regular theme, and interrupted holiday previews retry missing files when reopened.
- Recovery — Native recovery remains available when editor or health files are incomplete. Login styling checks the Unraid layout first. Repair verifies scheduler registration, and failed removal restores the previous login styling when safe.
- Updates — Installers check the runtime inventory, recognize earlier package layouts and roll back interrupted runtime or login-hook changes. Pending updates survive failed removal. Recognized damaged packages are kept outside the next-boot queue.
- Performance — Page-specific styles, list helpers and integrations load where needed. The holiday editor, regional artwork and font previews load on demand. Invisible artwork stops moving, and inactive previews avoid unnecessary animation.
- Testing — Expanded checks cover persisted Docker, VM and FolderView changes with the theme on and off, upload interruptions, multilingual narrow layouts and installer recovery. Release checksums use the same format on Windows and Linux, and local exports protect existing archives and checksum files.

## 2026.12.30.15

- Load header and login artwork thumbnails on keyboard focus even if the browser delays scroll notifications. Keep offscreen cards lazy and decode each preview once.

## 2026.12.30.14

- Check selected image revisions during saves, lock the gallery during uploads and validate profiles and UTF-8 settings capacity before saving.
- Recognize earlier Dev packages during updates and protect login styling when removal cannot complete.
- Keep native Apps controls clear of the sidebar when integrations are off and clarify Docker port ownership guidance.
- Sync browser appearance across tabs, preserve named swatches and keep the appearance switch out of native and recovery views.
- Match login previews to server settings, pause offscreen motion and retry interrupted holiday resources independently.
- Keep timing comparisons tied to the measured layout and appearance and clear outdated diagnostics previews. Keep comparison controls readable on narrow screens.

## 2026.12.30.13

- Align the State, province or region dropdown with Holiday calendar and Holiday motion across desktop and mobile layouts.

## 2026.12.30.12

- Fit Dashboard meters, core grids, VM readings and device values to narrow tiles. Group Array Operation on Modern, Glass and Terminal surfaces.
- Keep Apps menus, search, pagination and dialogs aligned with compact and expanded navigation. Improve keyboard focus and mobile task windows.
- Show delayed Docker and VM loading feedback, native status changes and VM expansion indicators. Load list helpers only on those pages.
- Add a browser-only appearance switch, device fonts, a fixed-width File Manager editor, clearer diagnostics and a private issue preview.
- Compact page styles and compare persisted Docker, VM and FolderView changes with the theme enabled and disabled in isolated tests.

## 2026.12.30.11

- Keep a single straight highlight on Home and other Apps menu items when their submenus expand, without shifting labels.

## 2026.12.30.10

- Keep the Apps sidebar highlight clear of Home, category names and nested links on hover and selection in Community Applications stable and beta.

## 2026.12.30.09

- Redesign App Store cards with aligned headers, summaries and action bars. Choose Enhanced, Compact, Glass, Minimal, Terminal or Native, and preview each style in Settings.
- Refine status badges, favorites, selection, keyboard focus and action feedback. Keep store controls and scrolling intact, with motion respecting reduced motion and Lightweight preferences.

## 2026.12.30.08

- Replace the Beta CA menu logo with Crimson Core's animated eye. Watch for glances, double blinks, spinning rings and a rare black-and-red transformation.
- Keep CA's admin reload action and issue link. Pause the eye offscreen and when idle, honor reduced motion and include it in the offline Apps preview.

## 2026.12.30.07

- Pin the Beta CA clear button directly to the search bar's right edge, independent of autocomplete sizing. Reserve a separate click target for long queries.

## 2026.12.30.06

- Keep the Beta CA search clear button at the right edge and let the query use the full width of the centered search field.

## 2026.12.30.05

- Center desktop search in Community Applications and lift the Beta CA logo and report link clear of Home. Keep toolbar actions, suggestions and mobile search accessible.

## 2026.12.30.04

- Hide the horizontal action bar scrollbar and adapt icon spacing to screen width. Keep plugin actions reachable by scrolling or keyboard in native, sidebar and compact layouts.

## 2026.12.30.03

- Roll back interrupted runtime and login hook swaps and preserve queued updates if removal fails.
- Verify runtime files before installation and before replacing the last good appearance. Keep native recovery available when the editor is incomplete.
- Protect stored media and newer choices during uploads, Discard and recovery. Validate scheduled and inactive login artwork consistently.
- Confirm the Unraid login layout before applying styling. Check calendar integrity on HTTP and HTTPS and retry interrupted holiday previews.
- Match preview opacity and motion limits. Refresh FolderView Plus on named palette changes and share companion readiness checks with Theme health.
- Flag connected UDP ports for review and keep Docker and VM comparisons tied to the effective browser and schedule settings.
- Publish project archives and checksums together without overwriting existing files.

## 2026.12.30.02

- Keep native recovery available with damaged health helpers. Verify login job registration before reporting a repair.
- Protect queued updates during removal and validate installer contents against the same inventory used by Theme health.
- Treat ambiguous Docker port ownership as a warning. Detect empty and orphan-only lists promptly and qualify performance reports by workload and build.
- Repair damaged fonts, preserve font choices on Discard and check upload availability before loading saved appearances.
- Keep effects presets consistent across resets, imports and recovery. Restore holiday previews after interrupted loads and match light mode.
- Fall back to the regular appearance on calendar damage. Match uploaded header motion in previews and stop panning invisible artwork.
- Verify release checksum files consistently on Windows and Linux.

## 2026.12.30.01

- Restore native login styling even when theme dependencies are damaged. Recreate missing preferences on explicit recovery.
- Safeguard pending updates and preserve recognized damaged installers outside the next-boot queue.
- Keep profile clocks and upload history valid, confirm discarding unsaved changes on restore and update the named palette login preview.
- Preserve holiday exclusions across regions, refresh the calendar at midnight and respect login preview frame-rate limits.
- Report missing holiday and port assets, identify incomplete companion installs, and prune unused scheduled integration flags.
- Wait for real Docker and VM results before measuring, and report FolderView Pro and Docker Folders costs separately.

## 2026.12.29.07

- Redraw all 41 holiday banners and login backgrounds with full-width landscapes, local landmarks and motion unique to the occasion.
- Play the real artwork in holiday previews and match sign-in effects to the scene at lower frame rates. Respect reduced motion, idle and visibility controls.

## 2026.12.29.06

- Choose from 31 country calendars and International, with local dates for 185 areas in nine countries. Existing holiday skips carry forward.
- Browse the calendar by month and year, filter upcoming and skipped dates, adjust categories and preview header and login artwork without changing your saved theme.
- Adds 19 illustrated themes for a total of 41. Actual, observed and multi-day options use the same offline calendar for the WebGUI and login screen.
- Loads the full holiday editor and regional illustrations on demand and respects reduced motion.

## 2026.12.29.05

- Add 28 companion integrations for storage, backups, Docker, monitoring, networking and utilities. Keep their styles off unrelated pages.
- Organize 50 switches by category with local detection, version and attention indicators, settings shortcuts and bulk actions.
- Refresh Compose Manager Plus, ZFS Master NG, User Scripts Enhanced, CA Next and native File Manager coverage. Support both FanCtrl Plus editions and preserve FolderView Plus priority.

## 2026.12.29.04

- Open Upload background image and Upload fonts by default in Settings. Both sections can still be collapsed.

## 2026.12.29.03

- Upload multiple fonts from one Typography section with no fixed font count. Duplicate files reuse their existing entry, and the original three font assignments carry over.
- Preview uploaded fonts in the Body typeface gallery or choose them from any typography dropdown. Gallery previews load as you scroll.

## 2026.12.29.02

- Remove the release history panel from Settings Overview and keep release notes in the changelog and GitHub releases.

## 2026.12.29.01

- Upload a WebGUI background image, preview it at screen size and adjust its opacity independently of the header and login screen.
- Store up to three WOFF2, WOFF, TTF or OTF fonts on the server and assign them to body text, headings, numbers and code.
- Name a second custom palette and choose its border, accent and secondary accent. Save combinations with your looks while keeping the original single-accent option.

## 2026.12.27.10

- Resume development after 2026.12.27.09. This build has the same theme features and settings as the stable release and follows the Dev update channel.

## 2026.12.27.09

- Feature — Choose Dark, Light, Follow system or Scheduled under Colors. Set light hours using the Unraid clock independently of profile schedules. Existing installations stay dark. The WebGUI and sign-in page adapt custom accents, holiday artwork and status colors.
- Feature — Keep Unraid’s navigation or switch to Sidebar or Icons only under Layout. Each browser remembers its choice. Use arrow keys on desktop and a drawer on smaller screens. Native links remain available if the sidebar fails to load, and plugin icons can arrive after the page opens.
- Feature — Check Docker host ports while adding or editing containers from Docker or Apps. Crimson Core checks TCP and UDP separately, catches invalid and duplicate ranges, and flags active listeners. Amber means ownership or availability needs review. Unraid keeps control of Apply.
- Feature — Search and sort Docker allocations by container, network, address or port. Searching for one port also finds ranges that contain it. Review overlaps alongside the editor’s inline hints.
- Feature — Compare Docker or VMs over three native and three themed visits. Review medians, percentage changes, a performance grade and the largest delay. Cancel without changing preferences or download all six samples.
- Diagnostics — Advanced can measure the page request, list download, processing and first frame. See PHP theme work, paint, long tasks, resource groups, folder creation and supported layout timings. Inactive comparisons stop collecting samples. Exports omit server identifiers and script paths.
- Compatibility — FolderView 1, 2 and 3 gain graph colors and list timing support alongside native FolderView Plus integration. Counts include collapsed and nested members and exclude preview copies. Plus releases the theme during native comparison and restores it once afterward.
- Performance — Docker and VM lists take priority over optional animation. The static header stays visible while rows load. Smaller startup scripts, page-specific styles and narrower table selectors reduce repeated work during switch setup and folder creation. VM folder labels use the font Plus measures.
- Performance — Choose Adaptive, 15 fps, 30 fps or Display rate for artwork. Adaptive targets 30 fps on typical screens and 15 fps on large or high-density displays. Lighter particles and localized login effects reduce continuous graphics work. Display rate keeps the original animated scenes.
- Performance — Header motion, ambient effects and the login preview pause after one idle minute by default. Choose 30 seconds, 1, 5 or 15 minutes, or Never. A click or tap restarts sign-in motion, including holiday scenes and uploaded backgrounds.
- Feature — Preview all 16 WebGUI backgrounds at full size before saving. Technical grid has both axes again, Blueprint lines align and all six Starfield layers repeat. Circuit board traces and Topography contours now connect across tile edges.
- Fix — The background picker, expanded preview and WebGUI use matching artwork. Zero opacity and High contrast hide effects. Floating particles scale together. Zoomed header uploads stay within the page and custom Unraid banners remain visible.
- Feature — Pause styling in one signed-in browser without changing the server or sign-in page. Resume from Settings or sign out. Overview shows the installed channel and recent changes, including skipped updates.
- Feature — Search Tools and Users locally, retain account portraits with fallback initials and see VM detail state. Slow navigation shows a quiet progress indicator. The native Settings index stays clear and the Crimson Core editor keeps its own search.
- Localization — Settings, previews, health reports, port hints, holiday notices and navigation follow Unraid’s Spanish or Simplified Chinese selection. Search accepts translated and English control names. Extended Latin, italic and Chinese font coverage improves readability.
- Design — Dashboard charts, native controls, dialogs, tooltips and companion panels follow the palette. Drive health, array activity, logs and dense Dashboard metrics are easier to read. Disk Location gains optional bay contrast. Keyboard focus and CPU pinning remain visible in forced colors.
- Fix — Apps descriptions, paging, badges and Docker and VM editors fit narrow screens. Spotlight badge layout runs only where needed. Unused store styles and covered previews skip work. Artwork galleries load nearby thumbnails and the login preview loads on demand.
- Reliability — Theme health groups status details, identifies FolderView providers and recognizes dotted Unraid prerelease versions. Repair login styling retries the saved appearance and refreshes its schedule without rewriting preferences. Failed registration and temporarily missing artwork can recover.
- Recovery — Restore the native theme even when schedule times coincide or settings reach the size limit. Crimson Core backs up oversized preferences, verifies saved recovery contents and protects the last good appearance during theme conflicts. Login cleanup handles mixed line endings.
- Fix — Enter in a profile name no longer saves server-wide changes. Resetting a performance preset updates its effects together. Undo, redo, search and native comparison preserve the intended draft. The offline preview supports local images and returns to the selected theme.
- Reliability — Cancel a stalled image request or let the editor stop waiting after 30 seconds. Revisions are checked before selecting the image. Reload Settings if the outcome is uncertain, since the server may already have completed the change.
- Maintenance — Hidden tabs suspend scheduled profile changes and calendar retries back off after failures. The Settings script is smaller. Updated guides, screenshots, the offline preview and regression tests cover recovery, uploads, rendering and integrations.

## 2026.12.27.08

- Prevent Enter in a profile name from saving the server theme. Reset effects presets together and keep search and comparison shortcuts independent.
- Repair login styling from Theme health without changing settings. Retry failed schedule registration, preserve recovery copies and clean up login styles across line endings.
- Cancel stalled uploads and check image revisions. Preview local images offline and return reliably to the native preview.
- Flag uncertain Docker host port ownership for review. Skip inactive Docker and VM comparisons and recognize dotted Unraid prerelease versions.
- Pause scheduled profile switches in hidden tabs, limit calendar retries and translate holiday notices in Spanish and Simplified Chinese.

## 2026.12.27.07

- Restore the native theme even when schedules have identical times or a settings file reaches the size limit. Preserve a backup before falling back to defaults.
- Improve form borders, checkboxes, scrollbar and link contrast in dark and light mode. Make CPU pinning selections and keyboard focus visible in forced colors.
- Release the FolderView Plus theme when comparing with Unraid. Prevent duplicate theme notifications when restoring it.
- Keep native navigation usable when a sidebar download fails. Refresh fallback letters when plugins change their names or load icons later.

## 2026.12.27.06

- Choose Unraid default, Sidebar or Icons only under Layout. Each browser remembers its own choice without changing server profiles.
- Switch between labeled and compact navigation, open the drawer on smaller screens and use arrow keys to move between tasks.
- Keep native task links, plugin icons and utility actions available across base themes, holiday palettes and light or dark mode.

## 2026.12.27.05

- Choose Dark, Light, Follow system or Scheduled under Colors. Existing installations stay dark. Light hours follow the Unraid clock independently of saved profile schedules.
- Preview light palettes, custom accents and holiday artwork across the WebGUI and login screen. Text, status colors and controls adapt for contrast.
- Coordinate Dashboard charts, Docker and VM folders, Apps and plugin controls when the mode changes. Keep zoomed header uploads within the page.

## 2026.12.27.04

- Use Unraid’s Spanish or Simplified Chinese selection for theme settings, live previews, health checks, Docker port feedback and navigation. Keep saved preferences and diagnostic keys stable.
- Remove the extra search bar from the native Settings index. Retain optional Tools and Users filtering and the theme editor’s own search.
- Improve extended Latin, italic and Chinese font coverage. Load the login preview only when opened.

## 2026.12.27.03

- Search and sort Docker port allocations by container, network, address and port range. Review possible overlaps alongside existing port hints.
- Filter native Settings, Tools and Users locally. Keep user portraits, add fallback initials and announce VM detail state.
- Show a quiet indicator for slow menu navigation and pause styling for just your signed-in browser session.
- See the Dev channel and recent changes in Settings, including updates skipped since you last opened the notes.

## 2026.12.27.02

- Match native widgets, tooltip arrows, dialog actions, custom banners and Dashboard charts to the active palette. Support short hex colors and improve login states.
- Fit App Store descriptions, paging, navigation and Docker and VM editors on narrow screens. Clarify drive health, array activity and logs.
- Add opt-in Disk Location bay contrast, denser Dashboard metrics and FolderView provider details in Theme health. Keep chart drawing and list ownership with Unraid.
- Exercise FolderView 1–3 and Plus, App Store layouts, dense widgets, plugin dialogs and artwork upload recovery.

## 2026.12.27.01

- Reduce active graphics work with adaptive frame pacing for WebGUI artwork and lighter particle layers. Adaptive targets 30 fps or 15 fps on large and high-density screens.
- Keep login illustrations sharp with localized moving effects, including holidays. Choose Display rate to keep the original animated SVG scenes.
- Choose Adaptive, 15 fps, 30 fps or Display rate under Performance. The effects presets, previews, shared looks and schedules carry the selection.

## 2026.12.26.13

- Pause header artwork, ambient effects and the login preview after one minute of inactivity. Choose 30 seconds, 1, 5 or 15 minutes, or Never under Performance.
- Let sign-in artwork settle into a still scene on the same timer, including holidays and uploaded backgrounds. Click or tap to restart motion.
- Include the idle delay in diagnostics and keep it independent of scheduled and shared profiles.

## 2026.12.26.12

- Avoid repeated VM folder resizing by matching the font FolderView Plus uses to measure labels. Keep tabular numbers on native metrics.
- Pause covered previews and artwork in Settings, load gallery thumbnails near the viewport and skip redundant search updates.
- Limit badge positioning to Spotlight cards and skip unnecessary App Store resources when integrations are off.

## 2026.12.26.11

- Align Theme health labels and values to the left, reduce row spacing and wrap long diagnostic messages on narrow screens.

## 2026.12.26.10

- Keep the settings dialog check off Docker and VM pages. Narrow background and table rules to reduce repeated style calculation during native switch setup and folder creation.
- Support FolderView 1, 2 and 3 graph colors, expanded rows and diagnostics while preserving native FolderView Plus theme detection and notifications.
- Show percentage changes, a performance grade and the largest extra delay in Docker and VM comparisons. Separate script and resource details for readability.

## 2026.12.26.09

- Load only the active WebGUI views and companion styles. Use a smaller startup script on ordinary days and prepare the full holiday design before it is needed.
- Reduce repeated settings, profile and App Store work. Pause hidden artwork and reuse scene styles without delaying Docker or VM lists.
- Add opt-in PHP, appearance and integration timings plus browser-supported long frame and layout measurements to Docker and VM comparisons. Exports omit paths, scripts and server identifiers.

## 2026.12.26.08

- Replace broken Circuit board tiles with connected traces, chips and contact pads. Draw continuous Topography contours across tile boundaries.
- Use the same artwork in the background picker, live preview, expanded preview and WebGUI. Refresh cached copies of both patterns.

## 2026.12.26.07

- Open Background for a live preview of all 16 options. Expand it to see the pattern at window size before saving.
- Restore both axes of Technical grid, align the major and minor Blueprint lines and repeat all six Starfield layers.
- Hide background effects at zero opacity and in High contrast. Scale both layers of Floating particles together.

## 2026.12.26.06

- Compare Docker or VMs across three native and three themed visits. Review medians, download the six samples or cancel without changing preferences.
- Count visible, collapsed and nested FolderView Plus members accurately. Inspect HTML sizes, paint timings, long tasks by phase, slow resource types and folder and animation milestones.
- Reduce startup work, delay optional animation and repaint notifications during folder creation, and guard list performance with 24-folder navigation, toggle and long-task checks.

## 2026.12.26.05

- Measure Docker and VM loads from navigation to the list frame, including request setup, document readiness, listing height, row counts, long tasks, resource transfers and FolderView Plus milestones.
- Keep the static header visible while native lists initialize. Load only the needed appearance and App Store code, reuse unchanged assets and avoid redundant schedule events.
- Reduce style recalculation on large lists and add cold and cached regression checks for 25 to 200 rows, both listing heights and paired FolderView Plus navigation.

## 2026.12.26.04

- Speed up Docker and VM lists by scoping Auto Update table styling and loading companion styles on their own pages.
- Add opt-in Docker and VM timing to Advanced, with separate request, processing and frame measurements in diagnostics.
- Exercise 100-row Docker switch setup, companion routing and FolderView Plus interaction on Docker and VMs.

## 2026.12.26.03

- Show inline Docker port checks in Add Container, Edit and Apps, with feedback for invalid values, duplicate ranges, active listeners and uncertain mappings.
- Check TCP and UDP separately using an editor-only local snapshot. Keep Unraid in control of all values and Apply.

## 2026.12.26.02

- Resume development after 2026.12.26.01. This build has the same theme features and settings as the stable release and follows the Dev update channel.

## 2026.12.26.01

- Feature — Open any settings category from Overview. The full-width editor has 13 searchable tabs, 12 quick links and a phone-friendly category menu. Moving between tabs keeps your draft.
- Feature — Preview Dashboard, Main, Docker, VMs, Apps, Settings, notifications and login. Compare with the native WebGUI, undo or redo edits and reset one control or an entire tab.
- Feature — Start with ten presets and save up to ten profiles. Copy, rename, import or export a look, schedule day and night by server time or follow the device’s light and dark modes. Browser-only choices can override color, spacing and motion after sign-in.
- Customization — Generate matching colors from an accent or adjust individual colors and contrast. Choose from 15 typefaces, including Inter, IBM Plex Sans, IBM Plex Mono, Fira Code, Rajdhani, Orbitron, Source Sans 3 and Exo 2. Adjust panel spacing, alternating rows and background patterns.
- Artwork — Ten new scenes bring the total to 16 headers and 16 login backgrounds. Explore Stormfront, Neon District, Event Horizon, Ghost Station, Midnight Divide, Iron Cathedral, The Grid, Silent Forest, Orbital Station and Data Stream. Choose one of seven header presentations or rotate favorites by day, hour, 15 minutes or browser session.
- Feature — Upload separate PNG, JPEG or WebP images for the header and login screen. Adjust framing for desktop and mobile, zoom, tint and movement. Timed rotation can also change the login background. Anyone who can reach the login page can see that image.
- Feature — Choose the US, Canadian, Australian or International holiday calendar, skip individual holidays and set seasonal motion. Holiday colors and artwork take priority over scheduled looks and rotation on eligible dates.
- Compatibility — Control 21 companion integrations individually. Try Compact cards in Community Applications stable and beta or Modern App Store. FolderView Plus follows palette changes. Improved styling covers Users, Shares, File Manager, ZFS Master, dialogs and notifications.
- Fix — Correct font previews and narrow layouts, keep login options disabled when login styling is off and preserve reduced motion and high contrast when applying profiles. Keyboard focus follows settings navigation and hidden controls stay out of the tab order.
- Performance — Select Maximum, Balanced or Lightweight effects. Animated scenes load on demand, reuse repeated scenery and release old animations when switching. Hidden scenes pause and unchanged login styles are reused.
- Reliability — Prevent stale tabs from overwriting settings or replacing newer uploads. Protect files needed by active schedules, strip common image metadata and recover from interrupted settings or login updates.
- Recovery — Open Advanced to check theme health, download diagnostics or preview the previous or last good appearance. Recovery shows the time, palette and artwork and checks that the images are available. You can restore native login separately.
- Upgrade — Existing preferences carry forward, including a disabled theme. Back up /boot/config/plugins/crimson-core/ before upgrading if you might return to 2026.12.25.05. That version falls back to native styling after you save the expanded settings.
- Maintenance — Updated the offline preview, screenshots, wiki and release tooling. Added browser, performance, installer and recovery checks, including the upgrade and rollback path from the first stable release.

## 2026.12.25.10

- Open all 12 settings categories from Overview with themed icons, short descriptions and a compact layout for smaller screens.
- Keep draft edits when using quick links, focus the destination heading and keep shortcut descriptions out of settings search.

## 2026.12.25.09

- Reduce repeated scenery and release animations when switching headers. Add performance checks for Dashboard, Apps and Settings.
- Protect settings and image changes across tabs. Strip common upload metadata and keep active artwork available to scheduled profiles.
- Show recovery times, colors and scenes. Check artwork before restoring and improve login recovery after interrupted updates.
- Fix font previews, narrow layouts and disabled controls. Keep accessibility choices when applying profiles.
- Improve Users, Shares, dialogs, notifications, Apps cards and FolderView Plus palette updates.

## 2026.12.25.08

- Use all available WebGUI width for Crimson Core settings and show only the selected tab, with the controls above the preview on phones.
- Keep pending changes across tabs, search by setting name and switch tabs with the keyboard or the mobile category menu.
- Keep login controls visible after Discard and resume animated previews after rapid visibility changes.

## 2026.12.25.07

- Explore a searchable settings editor with eight live previews, undo and redo, native layout comparison and controls for resetting one choice or a whole section.
- Start with ten presets, save up to ten profiles, import or export appearances, schedule day and night looks and keep optional browser preferences.
- Fine-tune colors and contrast, choose from 15 typefaces and adjust panels, widget spacing, alternating rows and background textures.
- Add ten animated panoramas and matching login scenes, seven presentation modes, scene rotation and separate header and login image uploads.
- Choose a holiday region, exclude dates and apply seasonal artwork and colors across the WebGUI and login screen.
- Customize 21 companion integrations, including Community Applications, and improve navigation, native dialogs, responsive tables and high contrast.
- Load animated scenes on demand, pause hidden artwork, reuse unchanged login styling and choose a performance preset.
- Check theme health, export diagnostics and preview previous or last good appearance settings before saving.

## 2026.12.25.06

- Resume development after 2026.12.25.05.

## 2026.12.25.05

- First stable release of Crimson Core for Unraid 7.2.0 and later.
- Customize the WebGUI with animated panoramic headers, login scenes, nine palettes, custom colors, typography and optional holiday artwork.
- Style Community Applications and FolderView Plus, adjust motion and restore the native interface from Settings.

## 2026.12.25.04

- Keep Unraid usable if a theme helper is missing. Protect settings recovery, update locks and login styling during upgrades.
- Avoid unnecessary login preview refreshes and repeated Community Applications badge processing.

## 2026.12.25.03

- Register login scheduling after installation, keep automatic recovery through temporary settings loss and prevent removal races.
- Back up unsupported preferences, honor explicit opt-outs and reload saved settings with a warning if login styling needs repair.
- Protect queued updates on failure, reconcile channel changes and restrict installer contents to declared runtime files.
- Correct header timing and seven seasonal rings. Refresh reused App Store badges and respect forced colors.

## 2026.12.25.02

- Enable login styling with Signal lake on fresh installs and preserve existing login preferences.
- Add moving reflections and ripples to Signal lake, transmitting waves to Lunar relay and orbiting moons to Deep orbit.
- Animate all 20 seasonal login scenes with flowing water, drifting particles and seasonal effects, with still versions for reduced motion.

## 2026.12.24.27

- Preview and enable six animated login scenes with three panel finishes, placement and dimming controls.
- Let Holidays temporarily replace the login artwork and palette, then restore your usual design.
- Preserve native Unraid sign-in and password recovery, with static artwork for reduced motion.

## 2026.12.24.26

- Save custom colors with Enter, protect newer preferences from older tabs and pause editing while saving.
- Keep your activation choice during recovery, flag damaged installations and improve theme conflict detection.
- Restore header glow, stop invisible animation and reapply every design setting in the offline preview.
- Keep first-install defaults intact when retrying a failed preference write.

## 2026.12.24.25

- Rename the User Utilities tile and settings page to Crimson Core (Theme).

## 2026.12.24.24

- Vertically center App Store badge labels and Spotlight dates with their icons on cards and in the details drawer.

## 2026.12.24.23

- Pause Crimson Core when another installed WebGUI theme can conflict. List the themes in Settings and lock activation until they are removed.
- Keep appearance edits and the saved on/off choice while paused. Restore native theme still opts out.

## 2026.12.24.22

- Rename No artwork to Use Custom banner. Show the banner from Unraid Display Settings in the header and preview while preserving existing selections.

## 2026.12.24.21

- Replace large Spotlight artwork with a compact dated star badge and add status and publisher icons to Community Applications cards and details.
- Match Classic, Enhanced and Glass to the active Crimson Core palette. Keep CA labels, badge order and card actions intact on stable and beta.

## 2026.12.24.20

- Stop the colored outline from following the mouse between the Community Applications menu, catalog and details drawer. Keep keyboard scrolling and focus indicators on controls.

## 2026.12.24.19

- Center Dismiss in completed and failed task dialogs in Plugins and Community Applications, including the beta store.
- Improve Dismiss label contrast on light palette colors and preserve automatic dismissal.

## 2026.12.24.18

- Add palette-aware SVG icons to all eleven native Unraid tabs in the top bar and sidebar.
- Keep translated labels, existing plugin icons and utility controls intact, with offline preview support.

## 2026.12.24.17

- Keep Dashboard readings in sync with Unraid and reduce page startup work, including during holidays.
- Smooth animated headers, floating particles and Glass cards while preserving native controls and artwork.
- Batch settings previews, reuse palette colors and load store styles only on Apps.

## 2026.12.24.16

- Theme the Community Applications beta search bar, mobile suggestions, stacked status badges, pinned apps and detail drawers.
- Improve readability of confirmation dialogs, updates, removal actions, settings, live gauges and change comparisons while preserving native controls.

## 2026.12.24.15

- Start directly in the holiday palette and banner on page loads and reloads. Keep the saved appearance ready for midnight or when Holidays is switched off.

## 2026.12.24.14

- Build a custom palette from a color or hex value and keep text readable across standard, custom and holiday themes.
- Choose Classic, Modern, Glass or Terminal surfaces, independent fonts, ambient backgrounds and artwork controls.
- Match Unraid web components, buttons, meters, Community Applications and Modern App Store to the current theme. Try the Apps view in the offline preview.

## 2026.12.24.13

- Add an optional Holidays switch with 19 date-specific palettes and panoramic banners. Holiday designs appear only on the matching server date.
- Switch automatically at midnight, preserve the usual appearance and respect animation preferences. Holidays starts off on fresh installs and upgrades.

## 2026.12.24.12

- Animate all six full-width panoramas with moving scenery, light and atmospheric particles in your selected palette.
- Preview motion live and tune its intensity, speed and particles. New installs use Subtle and Normal. Upgrades follow your existing signal flicker preference.
- Pause motion in hidden tabs and honor reduced motion. Signal flicker remains separately adjustable.

## 2026.12.24.11

- Fresh installs now open with the Crimson palette, Signal tower, Monospace, accent glow, CRT scanlines, signal flicker and plugin integration. The title and compact spacing start off.
- Updates and reinstalls preserve existing preferences, including previous installations that never enabled the theme.

## 2026.12.24.10

- Apply the selected palette to the settings panel, preview, and all six header illustrations, including the optional title.
- Preview colors immediately on the active page. Discard restores the saved palette.

## 2026.12.24.09

- Vertically center each icon and label together in Settings, Tools and Favorites, including rows with wrapped labels.

## 2026.12.24.08

- Add Emerald, Teal, Cobalt, Violet, Rose and Frost to the color palette picker and interactive preview.
- Give the full-width Signal tower artwork a new filename so upgrades bypass the cached center-only image.

## 2026.12.24.07

- Blend the Signal tower mountains, sky and lake into one continuous panorama and keep the tower centered over its reflection.

## 2026.12.24.06

- Highlight the panoramic headers, color palettes and fonts in the Plugins list.

## 2026.12.24.05

- Extend all six illustrations across the full header and dim the artwork behind Unraid controls.
- Add Show Crimson Core title to hide the name independently of the artwork. Existing preferences keep the title enabled.

## 2026.12.24.04

- Fit the entire illustration inside the Unraid header and settings preview, including the Signal tower reflection.
- Add Relay array, Core reactor, Deep orbit and Red horizon to Header artwork.
- Add Oxanium, Space Grotesk, JetBrains Mono, System UI and Serif to Typography. Fonts and artwork work offline.

## 2026.12.24.03

- Show Crimson Core - Dev on development builds and Crimson Core on stable builds, with the same short description in Plugins.

## 2026.12.24.02

- Register separate dev and main update URLs and show the installed channel in Plugins.
- Use Plugins > Check for Updates to discover newer builds on your channel. Versions 2026.12.24 and 2026.12.24.01 need one manual upgrade via Install Plugin.
- Preserve saved preferences and the Settings > User Utilities entry during upgrades.

## 2026.12.24.01

- Moved the Crimson Core icon from System Settings to User Utilities on the Settings page. The settings URL and saved preferences stay the same.

## 2026.12.24

- Initial Crimson Core build for Unraid 7.2 and later. Fresh installs start disabled.
- Adds native theme overrides, two profile illustrations, three palettes and a live settings preview.
- Includes a FolderView Plus bridge, optional companion styles, reduced motion and a recovery bypass.
- Includes an offline installer, test suite and release workflow. Physical server validation is pending.
