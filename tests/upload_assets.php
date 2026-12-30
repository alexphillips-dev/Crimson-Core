<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__.'/../src/lib/Theme.php';

function checkAsset(bool $ok, string $label): void
{
    if (!$ok) throw new \RuntimeException($label);
}

// Minimal table directories for exercising the container checks without
// depending on the operating system's fonts. Browser tests use actual fonts.
function fontContainer(bool $cff, bool $web): string
{
    $flavor = $cff ? 'OTTO' : "\0\1\0\0";
    $tables = ['head'=>54,'hhea'=>36,'hmtx'=>4,'cmap'=>12,'maxp'=>6,'name'=>6,'post'=>32,'OS/2'=>78]
        + ($cff ? ['CFF '=>16] : ['glyf'=>16,'loca'=>8]);
    ksort($tables);
    $count = count($tables);
    $base = $web ? 44 + $count * 20 : 12 + $count * 16;
    $directory = $body = '';
    foreach ($tables as $tag=>$length) {
        $offset = $base + strlen($body);
        $directory .= $tag . ($web ? pack('N4',$offset,$length,$length,0) : pack('N3',0,$offset,$length));
        $bytes = str_repeat("\0", ($length + 3) & ~3);
        $body .= $tag === 'head' ? substr_replace($bytes,"\x5f\x0f\x3c\xf5",12,4) : $bytes;
    }
    $header = $web ? 'wOFF'.$flavor.pack('NnnN',$base + strlen($body),$count,0,12 + 16 * $count + strlen($body))
        . str_repeat("\0",24) : $flavor.pack('n4',$count,128,3,$count*16 - 128);
    return $header.$directory.$body;
}

$woff = fontContainer(false,true);
$ttf = fontContainer(false,false);
$otf = fontContainer(true,false);
$woff2 = file_get_contents(__DIR__.'/../src/assets/fonts/inter.woff2');
foreach (['font/woff'=>$woff, 'font/ttf'=>$ttf, 'font/otf'=>$otf, 'font/woff2'=>$woff2] as $mime=>$bytes) {
    checkAsset(validatedFont($bytes) === [$mime,$bytes], $mime);
    checkAsset(!validatedFont(substr($bytes,0,-8)) && !validatedFont($bytes.'extra'), 'Invalid extent '.$mime);
    checkAsset(!sanitizedImage($bytes), 'Font in image slot');
}
$png = file_get_contents(__DIR__.'/../src/crimson-core.png');
foreach ([
    $png, '<svg></svg>', 'wOF2'.str_repeat("\0",52), str_pad($woff2,IMAGE_LIMIT+1),
    substr_replace($woff2,pack('N',0xffffffff),20,4), // oversized compressed stream
    substr_replace($woff2,"\x80",49,1), // noncanonical UIntBase128 size
    substr_replace($woff,pack('N',48),24,4), // metadata offset without metadata
    substr_replace($woff,pack('N',0xffffffff),16,4), // unbounded expansion
    substr_replace($ttf,substr($ttf,12,4),28,4), // duplicate table
    substr_replace($ttf,substr($ttf,20,4),36,4), // overlapping tables
    str_replace('CFF ', 'ABCD', $otf),
] as $index=>$bytes) checkAsset(!validatedFont($bytes), 'Invalid font '.$index);

$dir = sys_get_temp_dir().'/cc-upload-'.bin2hex(random_bytes(8));
mkdir($dir,0700);
$added = [];
try {
    $revision = changeImage('background',$png,$dir,'');
    checkAsset(readImage('background',$dir) === ['image/png',$png] && !readFont('background',$dir), 'Background read');
    checkAsset(!readUpload('../background',$dir) && !readUpload('font4',$dir), 'Unknown slots');
    // Both oversized files report the same non-revision. Neither replacing
    // nor removing a different file based on that marker may succeed.
    $file = "$dir/background.image";
    file_put_contents($file, str_repeat('A', IMAGE_LIMIT + 1));
    clearstatcache();
    $marker = imageRevision('background', $dir);
    checkAsset($marker === UNREADABLE_UPLOAD, 'Oversized upload has no usable revision');
    $oversized = str_repeat('B', IMAGE_LIMIT + 2);
    file_put_contents($file, $oversized);
    foreach ([null, $png] as $replacement) {
        try {
            changeImage('background', $replacement, $dir, $marker);
            throw new \RuntimeException('Changed unreadable file using a shared marker');
        } catch (UnavailableUpload) {}
        checkAsset(file_get_contents($file) === $oversized, 'Preserve oversized content');
    }
    file_put_contents($file, $png);
    foreach (FONT_SLOTS as $slot) {
        $key = changeImage($slot,$woff2,$dir,'');
        checkAsset($key === hash('sha256',$woff2) && $key === imageRevision($slot,$dir), 'Revision');
        checkAsset(readFont($slot,$dir) === ['font/woff2',$woff2] && !readImage($slot,$dir), 'Font read');
        try {
            changeImage($slot,$ttf,$dir,'');
            throw new \RuntimeException('Stale font replacement accepted');
        } catch (StaleConfig) {}
        checkAsset(readUpload($slot,$dir)[1] === $woff2, 'Replacement changed stored font');
    }
    $legacy = addFont($woff2,'renamed.woff2',$dir);
    checkAsset($legacy === ['id'=>'font1','name'=>'Uploaded font 1','revision'=>$key]
        && count(fontLibrary($dir)) === 3, 'Reuse legacy file and label without migrating it');
    ob_start();
    headerUploadStyle($dir);
    $style = ob_get_clean();
    checkAsset(str_contains($style,'--cc-background-upload:') && str_contains($style,'picture.php?slot=background&v=')
        && !str_contains($style,$dir) && !str_contains($style,'data:'), 'Authenticated media URLs');
    $id = 'fedcba0987654321';
    $profile = ['id'=>$id, 'name'=>'Evening', 'values'=>['code'=>'font3','ambient'=>'upload']];
    $cfg = ['font'=>'font1','numbers'=>'font2','schedule'=>'time','nightProfile'=>$id,
            'profiles'=>json_encode([$profile],JSON_THROW_ON_ERROR)] + DEFAULTS;
    file_put_contents("$dir/settings.json", json_encode($cfg,JSON_THROW_ON_ERROR));
    checkAsset(readConfig($dir)[0]['enabled'] && !missingUpload($cfg,$dir), 'Base and scheduled uploads available');
    foreach (['background', ...FONT_SLOTS] as $slot) {
        try {
            changeImage($slot,null,$dir,imageRevision($slot,$dir));
            throw new \RuntimeException('Removed active upload '.$slot);
        } catch (MissingUpload) {}
    }
    foreach (['{', json_encode($cfg + ['newerSetting'=>true])] as $invalid) {
        file_put_contents("$dir/settings.json", $invalid);
        foreach ([['background',null,$revision],['font1',null,$key],['font1',$ttf,$key]] as [$slot,$data,$expected]) {
            try {
                changeImage($slot,$data,$dir,$expected);
                throw new \RuntimeException('Changed a file while stored references were unknown');
            } catch (UnavailableUpload) {}
            checkAsset(imageRevision($slot,$dir)===$expected, 'Protect potentially referenced uploads');
        }
    }
    // Device schedules can use a profile's header, background and fonts,
    // but never its login screen. Server-clock schedules can use both.
    $profile['values']['loginArt'] = 'upload';
    $device = ['schedule'=>'system', 'profiles'=>json_encode([$profile])] + $cfg;
    checkAsset(!missingUpload($device,$dir) && isset(usedUploads($device)['font3'])
        && isset(usedUploads($device)['background']), 'Device schedule protects WebGUI media only');
    checkAsset(missingUpload(['schedule'=>'time'] + $device,$dir) === 'login'
        && missingUpload(['loginArt'=>'upload'] + $device,$dir) === 'login',
        'Base login and timed profile login both need the selected image');
    file_put_contents("$dir/settings.json",json_encode($device));
    $login = changeImage('login',$png,$dir,'');
    checkAsset(changeImage('login',null,$dir,$login)==='', 'Device-only login reference does not block removal');
    unlink("$dir/settings.json");
    foreach (FONT_SLOTS as $i=>$slot) {
        checkAsset(str_contains($style,'id="cc-file-'.$slot.'"') && str_contains($style,'Crimson Upload '.($i+1))
            && str_contains($style,'picture.php?slot='.$slot.'&v='), 'Font family '.$slot);
        checkAsset(changeImage($slot,null,$dir,$key) === '' && !readUpload($slot,$dir), 'Clear font');
    }
    checkAsset(!fontLibrary($dir), 'Empty library');
    foreach (['inter', 'fira-code', 'oxanium', 'ibm-plex-mono', 'space-grotesk', 'rajdhani'] as $index=>$file) {
        $font = file_get_contents(__DIR__."/../src/assets/fonts/$file.woff2");
        $hash = hash('sha256',$font);
        $slot = 'font-'.substr($hash,0,32);
        $added[] = $slot;
        $name = "München 简体 $index".($index === 1 ? '.ttf' : '');
        $entry = addFont($font, "C:\\private\\folder/$name.WOFF2", $dir);
        checkAsset($entry === ['id'=>$slot,'name'=>$name,'revision'=>$hash], 'Safe font identity');
        checkAsset(addFont($font,'rename.woff2',$dir) === $entry, 'Identical upload preserves name');
        checkAsset(readFont($slot,$dir) === ['font/woff2',$font], 'Read by ID');
        checkAsset(!str_contains(file_get_contents("$dir/$slot.name"),'private'), 'Private filename path excluded');
    }
    $catalog = fontLibrary($dir);
    checkAsset(count($catalog) === 6, 'More than three fonts');
    foreach ($added as $index=>$slot) {
        $expectedName = "München 简体 $index".($index === 1 ? '.ttf' : '');
        checkAsset($catalog[$slot] === ['name'=>$expectedName,'revision'=>imageRevision($slot,$dir)],
            'Filename and revision after rediscovery');
    }
    $primary = $added[0];
    checkAsset(!str_contains(fontLabel('../<script>alert(1)</script>.ttf',$primary),'<'), 'Plain label');
    checkAsset(strlen(fontLabel(str_repeat('A',400).'.otf',$primary)) <= 64, 'Bounded filename');
    ob_start();
    headerUploadStyle($dir, [$primary,$primary,'font-</style>', '../'.$slot]);
    $style = ob_get_clean();
    checkAsset(substr_count($style,'@font-face') === 1 && !str_contains($style,$slot)
        && !str_contains($style,'München') && str_contains($style,'Crimson Upload '.substr($primary,5))
        && str_contains($style,'id="cc-file-'.$primary.'"') && str_contains($style,'--crimson-core-face-'.$primary)
        && str_contains($style,'[data-crimson-core-font="'.$primary.'"]'), 'Only requested bindings and safe IDs');
    $profile['values'] = ['code'=>$added[3]];
    $cfg = ['font'=>$primary,'numbers'=>$added[1], 'heading'=>$added[2], 'schedule'=>'time','nightProfile'=>$id,
            'profiles'=>json_encode([$profile],JSON_THROW_ON_ERROR)] + DEFAULTS;
    file_put_contents("$dir/settings.json",json_encode($cfg,JSON_THROW_ON_ERROR));
    checkAsset(!readConfig($dir)[1] && !missingUpload($cfg,$dir), 'Dynamic fonts in saved and scheduled settings');
    foreach (array_slice($added,0,4) as $slot) {
        try {
            changeImage($slot,null,$dir,$catalog[$slot]['revision']);
            throw new \RuntimeException('Removed active font '.$slot);
        } catch (MissingUpload) {}
    }
    unlink("$dir/settings.json");
    try {
        changeImage($primary,null,$dir,$catalog[$added[1]]['revision']);
        throw new \RuntimeException('Stale deletion accepted');
    } catch (StaleConfig) {}
    try {
        changeImage($primary,$otf,$dir,$catalog[$primary]['revision']);
        throw new \RuntimeException('Overwrote immutable font ID');
    } catch (\InvalidArgumentException) {}
    try {
        addFont($png,'not-a-font.woff2',$dir);
        throw new \RuntimeException('Invalid addition accepted');
    } catch (\InvalidArgumentException) {}
    checkAsset(fontLibrary($dir) === $catalog, 'Rejected operations preserve library contents');
    $old = file_get_contents("$dir/$primary.image");
    file_put_contents("$dir/$primary.image",$ttf);
    checkAsset(!readUpload($primary,$dir), 'Reject a mismatched font under an existing ID');
    try {
        addFont($old,'ignored.woff2',$dir);
        throw new \RuntimeException('Duplicate with mismatched contents accepted');
    } catch (StaleConfig) {}
    file_put_contents("$dir/$primary.image",$old);
    unlink("$dir/$primary.name");
    checkAsset(fontLibrary($dir)[$primary]['revision'] === hash('sha256',$old), 'Missing label fallback');
    foreach ($added as $slot) {
        checkAsset(changeImage($slot,null,$dir,$catalog[$slot]['revision']) === ''
            && !file_exists("$dir/$slot.image") && !file_exists("$dir/$slot.name"), 'Remove font and label');
    }
    checkAsset(!fontLibrary($dir), 'Removed entries disappear from library');
    checkAsset(changeImage('background',null,$dir,$revision) === '', 'Clear background');
    file_put_contents("$dir/font1.image",$png);
    file_put_contents("$dir/background.image",$woff2);
    checkAsset(!readUpload('font1',$dir) && !readUpload('background',$dir), 'Cross-type contents');
    checkAsset(missingUpload(['font'=>'font1'] + DEFAULTS,$dir) === 'font1', 'Damaged font identified');
    checkAsset(missingUpload(['ambient'=>'upload'] + DEFAULTS,$dir) === 'background', 'Damaged background identified');
    if (PHP_OS_FAMILY !== 'Windows') {
        symlink("$dir/background.image","$dir/$primary.name");
        try {
            addFont($woff2,'name.woff2',$dir);
            throw new \RuntimeException('Followed a linked font label');
        } catch (StaleConfig) {}
        checkAsset(!file_exists("$dir/$primary.image") && is_link("$dir/$primary.name"), 'Partial upload protection');
        symlink("$dir/background.image","$dir/font2.image");
        checkAsset(!readUpload('font2',$dir), 'Font symlink');
        try {
            changeImage('font2',$woff2,$dir,'');
            throw new \RuntimeException('Uploaded through a symlink');
        } catch (StaleConfig) {}
    }
} finally {
    foreach ($added as $slot) {
        @unlink("$dir/$slot.image");
        @unlink("$dir/$slot.name");
    }
    foreach (UPLOAD_SLOTS as $slot) @unlink("$dir/$slot.image");
    @unlink("$dir/settings.json");
    @unlink("$dir/login.image");
    @unlink("$dir/.settings.lock");
    rmdir($dir);
}
echo "PASS  Background images, font containers, legacy slots, dynamic font library and scheduled font protection\n";
