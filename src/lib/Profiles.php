<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/CalendarIndex.php';
if (!defined(__NAMESPACE__ . '\\CALENDARINDEX_READY')) throw new \RuntimeException('Incomplete calendar index');

const NEW_ART = ['storm'=>'Stormfront', 'neon'=>'Neon District', 'singularity'=>'Event Horizon',
    'ghost'=>'Ghost Station', 'divide'=>'Midnight Divide', 'iron'=>'Iron Cathedral', 'grid'=>'The Grid',
    'forest'=>'Silent Forest', 'station'=>'Orbital Station', 'stream'=>'Data Stream'];
// Older settings and saved looks used the display rate for custom effects.
const PRESET_RATES = ['balanced'=>'auto','light'=>'15','maximum'=>'full','custom'=>'full'];
const SCHEME_DEFAULTS = ['scheme'=>'dark','lightStart'=>'07:00','darkStart'=>'19:00'];
const NAMED_PALETTE = ['paletteName'=>'My palette','paletteBorder'=>'#28526b','paletteAccent'=>'#38bdf8','paletteSoft'=>'#92dcff'];
const EXTRA_DEFAULTS = [
    ...NAMED_PALETTE,
    'deviceFont'=>'',
    ...SCHEME_DEFAULTS,
    'performance'=>'balanced', 'motionRate'=>PRESET_RATES['balanced'], 'idleMotion'=>'60',
    'presentation'=>'panorama', 'ambientOpacity'=>100, 'ambientScale'=>100,
    'ambientMotion'=>true, 'region'=>'us', 'holidaySkip'=>'', 'holidayMotion'=>'normal',
    'profiles'=>'[]', 'colors'=>'{}', 'schedule'=>'off', 'clockDay'=>'07:00', 'clockNight'=>'19:00',
    'dayProfile'=>'', 'nightProfile'=>'', 'rotation'=>'off', 'rotationList'=>'',/* CC_COMBINED_ONLY */ 'rotateLogin'=>false,/* CC_END_COMBINED */
    'imageX'=>50, 'imageY'=>50, 'mobileX'=>50, 'mobileY'=>50, 'zoom'=>100, 'imageTint'=>false, 'imageMove'=>false,
];
const EXTRA_CHOICES = [
    'scheme'=>['dark'=>'Dark','light'=>'Light','system'=>'Follow system','time'=>'Scheduled'],
    'performance'=>['maximum'=>'Maximum', 'balanced'=>'Balanced', 'light'=>'Lightweight','custom'=>'Custom'],
    'motionRate'=>['auto'=>'Adaptive', 15=>'15 fps', 30=>'30 fps', 'full'=>'Display rate'],
    'idleMotion'=>[30=>'30 seconds', 60=>'1 minute', 300=>'5 minutes', 900=>'15 minutes', 'off'=>'Never'],
    'schedule'=>['off'=>'Off', 'time'=>'Server clock','system'=>'Device light and dark mode'],
    'rotation'=>['off'=>'Off', 'daily'=>'Daily', 'session'=>'Browser session', 'hour'=>'Hourly', 'quarter'=>'Every 15 minutes'],
    'presentation'=>['panorama'=>'Full panoramic','centered'=>'Centered illustration','minimal'=>'Minimal silhouette',
        'cinematic'=>'Cinematic','mono'=>'Monochrome','duo'=>'Duotone','original'=>'Original colors'],
    'region'=>HOLIDAY_REGIONS,
    'holidayMotion'=>['normal'=>'Follow header','still'=>'Still','subtle'=>'Subtle','cinematic'=>'Cinematic','dynamic'=>'Dynamic'],
];
const EXTRA_RANGES = ['ambientOpacity'=>[0,100], 'ambientScale'=>[50,200], 'zoom'=>[100,200],
    'imageX'=>[0,100], 'imageY'=>[0,100], 'mobileX'=>[0,100], 'mobileY'=>[0,100]];
const COLOR_LABELS = ['soft'=>'Secondary accent','bg'=>'Background','panel'=>'Panel','raised'=>'Elevated surface',
    'border'=>'Borders','text'=>'Text','muted'=>'Secondary text','link'=>'Links','tab'=>'Active navigation',
    'artTint'=>'Artwork tint','light'=>'Glow','selection'=>'Selection','scroll'=>'Scrollbar',
    'success'=>'Success','warning'=>'Warning','danger'=>'Critical','info'=>'Information'];
// Usage, sensor and storage thresholds belong to the server, independent of visual profiles.
const WIDGET_RANGES = ['cpuWarm'=>[1,99], 'cpuHot'=>[2,100], 'ramWarm'=>[1,99], 'ramHot'=>[2,100]];
const CAPACITY_DEFAULTS = [
    'capEnabled'=>true, 'capStyle'=>'slim', 'capColor'=>'spectrum', 'capLimits'=>'auto',
    'capWarn'=>80, 'capCrit'=>90, 'capAbsolute'=>false, 'capGB'=>100,
    'capBlend'=>true, 'capUsed'=>true, 'capFree'=>true, 'capTint'=>true, 'capMute'=>true,
    'capBold'=>true, 'capGlow'=>true, 'capTips'=>true, 'capPercent'=>false,
];
const CAPACITY_RANGES = ['capWarn'=>[1,99], 'capCrit'=>[2,100], 'capGB'=>[1,1000000]];
const TEMP_DEFAULTS = [
    'tempEnabled'=>true, 'tempStyle'=>'spectrum', 'tempLimits'=>'auto',
    'tempBlend'=>true, 'tempGlow'=>true, 'tempBold'=>true, 'tempMute'=>true,
    'hddWarn'=>45, 'hddCrit'=>55, 'ssdWarn'=>60, 'ssdCrit'=>70,
    'cpuWarn'=>75, 'cpuCrit'=>90, 'boardWarn'=>55, 'boardCrit'=>70, 'gpuWarn'=>75, 'gpuCrit'=>90,
];
const TEMP_SENSORS = ['hdd'=>'Hard drives','ssd'=>'SSD / NVMe','cpu'=>'CPU','board'=>'Motherboard','gpu'=>'GPU'];
const PROFILE_EXCLUDE = ['cpuWarm','cpuHot','ramWarm','ramHot',
    'tempEnabled','tempStyle','tempLimits','tempBlend','tempGlow','tempBold','tempMute',
    'hddWarn','hddCrit','ssdWarn','ssdCrit','cpuWarn','cpuCrit','boardWarn','boardCrit','gpuWarn','gpuCrit',
    'capEnabled','capStyle','capColor','capLimits','capWarn','capCrit','capAbsolute','capGB',
    'capBlend','capUsed','capFree','capTint','capMute','capBold','capGlow','capTips','capPercent',
    'profiles','enabled','login','integration','idleMotion','loginIdle','loginHoliday','panelSearch','holidays','region','holidaySkip','holidayMotion',
    'scheme','lightStart','darkStart','schedule','clockDay','clockNight','dayProfile','nightProfile','rotation','rotationList','rotateLogin'];

function validList(mixed $raw, array $options): bool
{
    if (!is_string($raw)) return false;
    if ($raw === '') return true;
    $items = explode(',', $raw);
    return count($items) === count(array_unique($items)) && !array_diff($items, array_keys($options));
}

// Keep stored preferences readable during a calendar renderer repair.
function validHolidayPreferences(string $raw): bool
{
    if (!str_starts_with($raw, '{')) return validList($raw, HOLIDAY_LABELS);
    if (strlen($raw) > 16384 || !is_object($prefs = json_decode($raw, false, 4))) return false;
    foreach ($prefs as $code=>$row) {
        if (!isset(HOLIDAY_REGIONS[$code]) || !is_object($row)) return false;
        foreach ($row as $key=>$value) {
            if (!is_string($value)) return false;
            if ($key === 'area' && ($value === '' || in_array($value, explode(',', HOLIDAY_AREAS[$code] ?? ''), true))) continue;
            if ($key === 'mode' && in_array($value, ['actual','observed','both'], true)) continue;
            if ($key === 'span' && in_array($value, ['first','full'], true)) continue;
            if ($key === 'groups' && validList($value, array_flip(['national','regional','international','cultural','family','seasonal','memorial']))) continue;
            if (!in_array($key, ['off','on'], true) || !validList($value, array_flip(explode(',', HOLIDAY_EVENTS[$code])))) return false;
        }
        if (!empty($row->on) && !empty($row->off) && array_intersect(explode(',', $row->on), explode(',', $row->off))) {
            return false;
        }
    }
    return true;
}

function validExtra(string $key, mixed $raw): bool
{
    if (!is_string($raw)) return false;
    if ($key === 'deviceFont') return $raw === '' || (bool)preg_match('/^[\pL\pN][\pL\pM\pN .()_-]{0,63}$/uD', $raw);
    if ($key === 'paletteName') return (bool)preg_match('/^[\pL\pN][\pL\pM\pN .()_-]{0,31}$/uD', $raw);
    if (isset(NAMED_PALETTE[$key])) return (bool)preg_match('/^#[\da-f]{6}$/iD', $raw);
    if ($key === 'holidaySkip') return validHolidayPreferences($raw);
    if ($key === 'rotationList') return validList($raw, array_diff_key(CHOICES['art'], ['none'=>1,'upload'=>1]));
    if (str_starts_with($key, 'clock') || in_array($key, ['lightStart','darkStart'], true)) return (bool)preg_match('/^(?:[01]\d|2[0-3]):[0-5]\d$/D', $raw);
    if (str_ends_with($key,'Profile')) return $raw === '' || (bool)preg_match('/^[a-f0-9]{16}$/D',$raw);
    if ($key === 'profiles' && $raw === '[]') return true;
    $data = json_decode($raw, false, 5);
    if ($key === 'colors') {
        if (!is_object($data)) return false;
        foreach ($data as $token => $hex) {
            if (!isset(COLOR_LABELS[$token]) || !is_string($hex) || !preg_match('/^#[\da-f]{6}$/iD',$hex)) return false;
            if (in_array($token, ['bg','panel','raised'],true) && max(sscanf($hex,'#%02x%02x%02x')) > 112) return false;
        }
        return true;
    }
    if (!is_array($data) || count($data)>10 || strlen($raw)>18000) return false;
    $seen = [];
    foreach ($data as $row) {
        if (!is_object($row) || count((array)$row)!==3 || !is_object($row->values ?? null)
            || !is_string($row->id ?? null) || !$row->id || !validExtra('dayProfile',$row->id)
            || isset($seen[$row->id]) || !is_string($row->name ?? null)
            || !preg_match('/^[\pL\pN][\pL\pN .()_-]{0,35}$/uD',$row->name)) return false;
        $patch = (array)$row->values;
        if (array_intersect(array_keys($patch),PROFILE_EXCLUDE) || !validate($patch + DEFAULTS)) return false;
        $seen[$row->id] = true;
    }
    return true;
}

final class MissingUpload extends \RuntimeException {}

// The server renders sign-in before it knows a browser's light/dark preference.
// Only a clock schedule can select a different login scene. Both schedules
// can select a WebGUI look, and a timed or seasonal override can end at any
// moment, so always include the base look.
function mediaLooks(array $config): array
{
    $selected = [$config];
    if ($config['schedule'] !== 'off') {
        foreach (json_decode($config['profiles'], true) as $profile) {
            if (in_array($profile['id'], [$config['dayProfile'], $config['nightProfile']], true)) {
                $look = $profile['values'] + DEFAULTS;
                /* CC_COMBINED_ONLY */if ($config['schedule'] !== 'time') $look['loginArt'] = $config['loginArt'];/* CC_END_COMBINED */
                $selected[] = $look;
            }
        }
    }
    return $selected;
}

// A disabled theme releases the files but keeps its selections. Settings
// can still warn about missing references before the next activation.
function usedUploads(array $config): array
{
    return $config['enabled'] ? referencedUploads($config, mediaLooks($config)) : [];
}

function referencedUploads(array $config, array $selected): array
{
    $used = [];
    if (in_array('upload', array_column($selected, 'art'), true)) $used['header'] = true;
/* CC_COMBINED_ONLY */    if ($config['login'] && in_array('upload', array_column($selected, 'loginArt'), true)) $used['login'] = true;/* CC_END_COMBINED */
    if (in_array('upload', array_column($selected, 'ambient'), true)) $used['background'] = true;
    foreach ($selected as $look) {
        foreach (FONT_ROLES as $role) {
            if (validFontId($look[$role])) $used[$look[$role]] = true;
        }
    }
    return $used;
}

function missingUpload(array $config, string $dir): ?string
{
    foreach (usedUploads($config) as $slot => $_) {
        if (!function_exists(__NAMESPACE__ . '\\readUpload') || !readUpload($slot, $dir)) return $slot;
    }
    return null;
}

// Resolve scheduled appearance once for login and performance reports.
// System mode stays browser-specific. Never expose the server schedule.
function loginScheme(array $config, \DateTimeImmutable $date): string
{
    $mode = $config['scheme'] ?? 'dark';
    if ($mode !== 'time') return $mode;
    $now = $date->format('H:i');
    $start = $config['lightStart'];
    $end = $config['darkStart'];
    $light = $start <= $end ? $now >= $start && $now < $end : $now >= $start || $now < $end;
    return $light ? 'light' : 'dark';
}

function rotationOrder(array $cfg): array
{
    $ids = $cfg['rotationList'] ? explode(',', $cfg['rotationList']) :
        array_keys(array_diff_key(CHOICES['art'], ['none'=>1,'upload'=>1]));
    // A reproducible shuffle keeps every screen on the same scene without a flash write.
    usort($ids, static fn($a,$b)=>strcmp(hash('sha256',$cfg['rotationList'].$a),hash('sha256',$cfg['rotationList'].$b)));
    return $ids;
}

function legacyMotionRate(array $values): string
{
    $preset = $values['performance'] ?? DEFAULTS['performance'];
    return is_string($preset) ? (PRESET_RATES[$preset] ?? DEFAULTS['motionRate']) : DEFAULTS['motionRate'];
}

// A stored look can request less motion or stronger contrast, but should
// never silently turn off an accessibility preference on the server.
function profileAppearance(array $values, array $base): array
{
    if (($values['apps'] ?? null) === 'classic') $values['apps'] = 'native';
    $look = $values + ['motionRate'=>legacyMotionRate($values)/* CC_COMBINED_ONLY */, 'loginRate'=>'follow'/* CC_END_COMBINED */]
        + array_diff_key(DEFAULTS, array_flip(PROFILE_EXCLUDE));
    foreach (['reduce','contrast'] as $key) $look[$key] = $look[$key] || $base[$key];
    return $look;
}

function effectiveTheme(array $cfg, string $dir, ?\DateTimeImmutable $now = null): array
{
    $now ??= new \DateTimeImmutable();
    if ($cfg['schedule']==='time') {
        $d = $cfg['clockDay']; $n = $cfg['clockNight']; $t = $now->format('H:i');
        $day = $d < $n ? $t >= $d && $t < $n : $t >= $d || $t < $n;
        $id = $cfg[$day ? 'dayProfile' : 'nightProfile'];
        foreach (json_decode($cfg['profiles'], true) as $row) {
            if ($row['id']===$id) $cfg = profileAppearance($row['values'], $cfg) + $cfg;
        }
    }
    if (in_array($cfg['rotation'],['daily','hour','quarter'],true)) {
        $order = rotationOrder($cfg);
        $slot = $cfg['rotation']==='daily' ? intdiv($now->getTimestamp()+$now->getOffset(),86400)
            : intdiv($now->getTimestamp(), $cfg['rotation']==='hour' ? 3600 : 900);
        $cfg['art'] = $order[$slot % count($order)];
        /* CC_COMBINED_ONLY */if ($cfg['rotateLogin']) $cfg['loginArt'] = $cfg['art'];/* CC_END_COMBINED */
    }
    return $cfg;
}

// Rendering and diagnostics must resolve the same fallback for either slot.
function scheduledProfiles(array $normal): array
{
    $base = array_intersect_key($normal, array_diff_key(DEFAULTS, array_flip(PROFILE_EXCLUDE)));
    $slots = ['dayProfile'=>$base, 'nightProfile'=>$base];
    foreach (json_decode($normal['profiles'], true) as $row) {
        foreach (['dayProfile','nightProfile'] as $key) {
            if ($normal[$key] === $row['id']) $slots[$key] = profileAppearance($row['values'], $normal);
        }
    }
    return $slots;
}

// The browser applies scheduled WebGUI values before rotating the header.
// Device schedules never replace the server-side login configuration.
function browserLooks(array $config): array
{
    if ($config['schedule'] !== 'system') return [];
    $looks = [];
    foreach (scheduledProfiles($config) as $slot=>$profile) {
        $look = array_diff_key($profile, LOGIN_DEFAULTS) + $config;
        if ($config['rotation'] !== 'off') $look['art'] = $config['art'];
        $looks[$slot] = $look;
    }
    return $looks;
}

function extraHead(array $cfg, string $dir, array $normal, bool $editor = false, array $mounted = []): void
{
    if ($cfg['schedule'] !== 'off' || $cfg['rotation'] !== 'off') {
        $options = ['order'=>rotationOrder($cfg)];
        if ($cfg['schedule'] !== 'off') {
            $options += scheduledProfiles($normal);
            // A scheduled change must not restore unmounted companion flags.
            // Labels and login settings are never used by the page renderer.
            $omit = ['paletteName'=>true] + LOGIN_DEFAULTS + array_diff_key(NEW_INTEGRATIONS, $mounted);
            foreach (['dayProfile','nightProfile'] as $key) {
                $options[$key] = array_diff_key($options[$key], $omit);
            }
        }
        echo '<script type="application/json" id="cc-schedule">',json_encode($options,JSON_HEX_TAG|JSON_THROW_ON_ERROR),'</script>';
    }
    if (!function_exists(__NAMESPACE__ . '\\headerUploadStyle')) return;
    // Only Settings needs a catalog. Other pages need the current and scheduled
    // choices, even if a different look takes effect while the page stays open.
    if ($editor) {
        headerUploadStyle($dir);
    } elseif ($cfg['schedule'] !== 'off') {
        headerUploadStyle($dir, array_filter(array_keys(usedUploads($normal)), __NAMESPACE__ . '\\validFontId'));
    } else {
        $fonts = array_filter(array_intersect_key($cfg, array_flip(FONT_ROLES)), __NAMESPACE__ . '\\validFontId');
        if ($fonts || $cfg['art'] === 'upload' || $cfg['ambient'] === 'upload') {
            headerUploadStyle($dir, array_unique(array_values($fonts)));
        }
    }
}

function panelExtras(string $section, array $config, string $dir, array $extensionImages = []): void
{
    $field = static function(string $key) use ($config) {
        echo '<input type="text" hidden name="',$key,'" value="',esc($config[$key]),'">';
    };
    if ($section === 'profiles') {
        $field('profiles');
        $images = $extensionImages;
        if (function_exists(__NAMESPACE__ . '\\imageRevision')) {
            foreach (IMAGE_SLOTS as $slot) $images[$slot] = imageRevision($slot, $dir);
        }
        ?>
        <div id="cc-profile-tools" data-limit="<?= MAX_SETTINGS ?>" data-images="<?= esc(json_encode((object)$images)) ?>" data-exclude="<?= esc(json_encode(PROFILE_EXCLUDE)) ?>"
             data-motion-rates="<?= esc(json_encode(PRESET_RATES)) ?>"
             data-colors="<?= esc(json_encode(COLOR_LABELS)) ?>">
          <small><?= esc(tr('Choose a starting point, then save changes to apply it. Profiles leave activation, scheduling and holiday preferences alone.')) ?></small>
          <div class="cc-presets" id="cc-presets"></div>
          <h4><?= esc(tr('Saved looks')) ?></h4>
          <div id="cc-saved"></div>
          <div class="cc-tools">
            <input type="text" aria-label="<?= esc(tr('Profile name')) ?>" id="cc-name" maxlength="36" placeholder="<?= esc(tr('Name this look')) ?>">
            <button type="button" id="cc-capture"><?= esc(tr('Save as profile')) ?></button>
          </div>
          <div class="cc-tools">
            <button type="button" id="cc-export"><?= esc(tr('Export appearance')) ?></button>
            <button type="button" id="cc-import"><?= esc(tr('Import JSON')) ?></button>
            <input type="file" id="cc-file" accept=".json,application/json" hidden>
          </div>
          <small role="status" id="cc-profile-message"></small>
          <h4><?= esc(tr('Day and night')) ?></h4>
          <?php dropdown($config,'schedule','Switch profiles'); ?>
          <small><?= esc(tr('Server time follows Unraid. Device mode follows the browser after sign-in. The regular settings panel always edits your base look.')) ?></small>
          <?php foreach (['day'=>'Day','night'=>'Night'] as $id=>$name):
              $clock='clock'.$name; $key=$id.'Profile';
              $field($key); ?>
            <div class="cc-tools">
              <label><?= esc(tr($name)) ?> <input type="time" name="<?= $clock ?>" value="<?= esc($config[$clock]) ?>"></label>
              <select aria-label="<?= esc(tr($name . ' profile')) ?>" id="cc-<?= $key ?>"></select>
            </div>
          <?php endforeach; ?>
        </div>
        <?php
    } elseif ($section === 'colors') {
        $field('colors'); ?>
        <div class="cc-tools"><button type="button" id="cc-generate"><?= esc(tr('Generate matching colors')) ?></button>
        <button type="button" id="cc-clear-colors"><?= esc(tr('Reset color overrides')) ?></button></div>
        <small><?= esc(tr('Surface overrides set the dark colors. Light mode derives matching tints. Text and status colors adjust for contrast.')) ?></small>
        <div id="cc-colors"></div><small role="status" id="cc-contrast"></small>
        <?php
    } elseif ($section === 'typography') {
        echo '<div class="cc-type-proof"><b>',esc(tr('Storage overview')),'</b><span>28 °C · 74% · 11.42 TB</span><code>/mnt/user/media/  [',esc(tr('online')),']</code></div>';
        ?>
        <details id="cc-font-library" open>
          <summary><?= esc(tr('Upload fonts')) ?></summary>
          <small><?= esc(tr('Choose one or more WOFF2, WOFF, TTF or OTF files up to 1.5 MiB each. Uploads are stored immediately. Choose a typeface and save changes to apply it. The offline demo only previews files.')) ?></small>
          <div class="cc-tools">
            <input type="file" multiple aria-label="<?= esc(tr('Choose font files')) ?>" accept=".woff2,.woff,.ttf,.otf">
            <button type="button" data-upload><?= esc(tr('Upload fonts')) ?></button>
          </div>
          <small role="status"></small>
          <div id="cc-font-list"></div>
        </details>
        <?php
    } elseif ($section === 'header') {
        $field('rotationList');
        dropdown($config,'rotation','Rotate scenes');
/* CC_COMBINED_ONLY */        toggle($config,'rotateLogin','Match login artwork','Timed rotation only. Sessions use this browser tab.');/* CC_END_COMBINED */
        ?>
        <details><summary><?= esc(tr('Rotation selection')) ?></summary>
          <small><?= esc(tr('Leave all unchecked to rotate through every built-in scene. Holidays take priority.')) ?></small>
          <div class="cc-rotation" data-default-order="<?= esc(implode(',', rotationOrder(DEFAULTS))) ?>"
               data-saved-order="<?= esc($config['rotationList'] === '' ? '' : implode(',', rotationOrder($config))) ?>">
          <?php foreach (array_diff_key(CHOICES['art'],['none'=>1,'upload'=>1]) as $id=>$label): ?>
            <label><input type="checkbox" data-cc-rotate="<?= esc($id) ?>"> <?= esc(tr($label)) ?></label>
          <?php endforeach; ?>
          </div>
        </details>
        <details><summary><?= esc(tr('Uploaded image framing')) ?></summary>
          <small><?= esc(tr('Adjust the framing of the uploaded header.')) ?></small>
          <?php
          foreach (['zoom'=>'Zoom','imageX'=>'Horizontal focus','imageY'=>'Vertical focus',
                    'mobileX'=>'Mobile horizontal focus','mobileY'=>'Mobile vertical focus'] as $key=>$label) slider($config,$key,$label);
          toggle($config,'imageTint','Palette tint','Blend a subtle accent over uploaded images.');
          toggle($config,'imageMove','Gentle movement','Pan uploaded images when motion is enabled.');
          ?>
        </details>
        <?php
    } elseif ($section === 'performance') {
        dropdown($config,'performance','Effects preset');
        ?>
        <small><?= esc(tr('Presets adjust effects and the artwork frame rate. You can still change each setting. Reduced motion takes priority.')) ?></small>
        <?php dropdown($config,'motionRate','Artwork frame rate'); ?>
        <small><?= esc(tr('Adaptive targets 30 fps, or 15 fps on large or high-density displays.')) ?></small>
        <?php dropdown($config,'idleMotion','Pause motion when idle'); ?>
        <small><?= esc(tr('Move the pointer, scroll, tap or press a key to resume WebGUI artwork.')) ?></small>
        <h4><?= esc(tr('This browser only')) ?></h4>
        <small><?= esc(tr('Apply a local palette, compact layout or static artwork after sign-in. Reload open pages to see changes. These overrides never change login or activation.')) ?></small>
        <div class="cc-tools">
          <select id="cc-device-palette" aria-label="<?= esc(tr('Local palette')) ?>">
            <option value=""><?= esc(tr('Server palette')) ?></option>
            <?php foreach (CHOICES['palette'] as $id=>$label) if (!in_array($id,['custom','named'],true)): ?>
              <option value="<?= esc($id) ?>"><?= esc(tr($label)) ?></option>
            <?php endif; ?>
          </select>
          <label><input type="checkbox" id="cc-device-compact"> <?= esc(tr('Compact')) ?></label>
          <label><input type="checkbox" id="cc-device-still"> <?= esc(tr('Static')) ?></label>
          <button type="button" id="cc-device-save"><?= esc(tr('Apply locally')) ?></button>
        </div>
        <small id="cc-device-status" role="status"></small>
        <?php
    }
    if (function_exists(__NAMESPACE__ . '\imageRevision') && (isset($extensionImages[$section]) || in_array($section, IMAGE_SLOTS, true))) {
        ?>
        <details class="cc-upload" data-slot="<?= $section ?>"<?= $section === 'background' ? ' open' : '' ?>>
          <summary><?= esc(tr('Upload ' . $section . ' image')) ?></summary>
          <small><?= esc(tr('PNG, JPEG or WebP up to 1.5 MiB, 16 megapixels. Upload immediately replaces this server’s stored image. Embedded comments and camera metadata are removed. Check the stored preview for orientation. To remove an active image, select and save a replacement scene first. The offline demo only previews files.')) ?></small>
          <div class="cc-tools">
            <input type="file" aria-label="<?= esc(tr(ucfirst($section) . ' image')) ?>" accept="image/png,image/jpeg,image/webp">
            <button type="button" data-upload><?= esc(tr('Upload image')) ?></button>
            <button type="button" data-clear><?= esc(tr('Remove')) ?></button>
          </div>
          <small role="status"></small>
        </details>
        <?php
    }
}

const PROFILES_READY = true;
