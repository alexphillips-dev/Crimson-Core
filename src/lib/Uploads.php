<?php
declare(strict_types=1);

namespace CrimsonCore;

const IMAGE_LIMIT = 1536 * 1024;
const UNREADABLE_UPLOAD = 'unreadable';
final class UnavailableUpload extends \RuntimeException {}
const IMAGE_SLOTS = ['header',/* CC_COMBINED_ONLY */'login',/* CC_END_COMBINED */'background'];
const FONT_SLOTS = ['font1','font2','font3'];
const UPLOAD_SLOTS = [...IMAGE_SLOTS, ...FONT_SLOTS];

// Keep only rendering data. In particular, never embed the original EXIF,
// XMP, comments or thumbnails into the public sign-in stylesheet. No GD
// extension is required on the server. Browsers decode before submitting.
function cleanPng(string $bytes): ?string
{
    $n = strlen($bytes);
    $out = substr($bytes, 0, 8);
    $pixels = false;
    for ($i = 8; $i + 12 <= $n; $i += $len + 12) {
        $len = unpack('N', $bytes, $i)[1];
        $tag = substr($bytes, $i + 4, 4);
        if ($i + $len + 12 > $n || $tag === 'acTL' || $tag === 'fcTL' || $tag === 'fdAT') return null;
        if (($i === 8) !== ($tag === 'IHDR') || ($tag === 'IHDR' && $len !== 13)) return null;
        if (crc32(substr($bytes, $i + 4, $len + 4)) !== unpack('N', $bytes, $i + 8 + $len)[1]) return null;
        if (in_array($tag, ['IHDR','PLTE','IDAT','IEND','tRNS','sRGB','gAMA','cHRM'], true)) {
            $out .= substr($bytes, $i, $len + 12);
        } elseif (!(ord($tag[0]) & 32)) return null;
        if ($tag === 'IDAT' && $len) $pixels = true;
        if ($tag === 'IEND') return $pixels && !$len && $i + 12 === $n ? $out : null;
    }
    return null;
}

function cleanWebp(string $bytes): ?string
{
    $n = strlen($bytes);
    if (unpack('V', $bytes, 4)[1] !== $n - 8) return null;
    $out = 'WEBP';
    $canvas = null;
    $pixels = false;
    for ($i = 12; $i + 8 <= $n; $i += 8 + $len + ($len & 1)) {
        $tag = substr($bytes, $i, 4);
        $len = unpack('V', $bytes, $i + 4)[1];
        if ($i + 8 + $len > $n || $tag === 'ANIM' || $tag === 'ANMF') return null;
        if (!in_array($tag, ['VP8X','VP8 ','VP8L','ALPH'], true)) continue;
        $chunk = substr($bytes, $i, 8 + $len);
        if ($tag === 'VP8X') {
            if ($i !== 12 || $len !== 10 || (ord($chunk[8]) & 2)) return null;
            $canvas = substr($chunk, 12, 6);
            $chunk[8] = chr(ord($chunk[8]) & 16); // Retain alpha, clear metadata flags.
        } elseif ($tag === 'VP8 ' || $tag === 'VP8L') {
            if ($pixels || $len < ($tag === 'VP8 ' ? 10 : 5)) return null;
            if ($tag === 'VP8 ') {
                if (substr($chunk, 11, 3) !== "\x9d\x01\x2a") return null;
                [$width,$height] = array_values(unpack('v2', $chunk, 14));
                $width &= 0x3fff;
                $height &= 0x3fff;
            } else {
                if ($chunk[8] !== "\x2f") return null;
                $size = unpack('V', $chunk, 9)[1];
                $width = 1 + ($size & 0x3fff);
                $height = 1 + (($size >> 14) & 0x3fff);
            }
            // Extended WebP has a second size in the frame itself.
            if (!$width || !$height || ($canvas !== null &&
                $canvas !== substr(pack('V', $width - 1), 0, 3) . substr(pack('V', $height - 1), 0, 3))) return null;
            $pixels = true;
        }
        $out .= $chunk . (($len & 1) ? "\0" : '');
    }
    return $pixels && $i === $n ? 'RIFF' . pack('V', strlen($out)) . $out : null;
}

function cleanJpeg(string $bytes): ?string
{
    $n = strlen($bytes);
    $out = "\xff\xd8";
    $pixels = false;
    for ($i = 2; $i < $n;) {
        if ($bytes[$i] !== "\xff") return null;
        $i += strspn($bytes, "\xff", $i);
        if ($i >= $n) return null;
        $code = ord($bytes[$i++]);
        if ($code === 0xd9) return $pixels && $i === $n ? $out . "\xff\xd9" : null;
        if ($i + 2 > $n || $code < 0xc0 || ($code >= 0xd0 && $code <= 0xd8)) return null;
        $len = unpack('n', $bytes, $i)[1];
        if ($len < 2 || $i + $len > $n) return null;
        // Drop APP0–APP15 and COM, including between progressive scans.
        if ($code < 0xe0 || ($code > 0xef && $code !== 0xfe)) {
            $out .= "\xff" . chr($code) . substr($bytes, $i, $len);
        }
        $i += $len;
        if ($code === 0xda) {
            $start = $i;
            // Entropy data may contain stuffed FF bytes or restart markers.
            while (($i = strpos($bytes, "\xff", $i)) !== false && $i + 1 < $n) {
                $marker = ord($bytes[$i + 1]);
                if ($marker && ($marker < 0xd0 || $marker > 0xd7)) break;
                $i += 2;
            }
            if ($i === false || $i <= $start) return null;
            $out .= substr($bytes, $start, $i - $start);
            $pixels = true;
        }
    }
    return null;
}

function sanitizedImage(string $data): ?array
{
    if (!$data || strlen($data) > IMAGE_LIMIT) return null;
    $info = @getimagesizefromstring($data);
    if (!$info || !$info[0] || !$info[1] || max($info[0],$info[1])>8192 || $info[0]*$info[1]>16777216) return null;
    $clean = match ($info[2]) {
        IMAGETYPE_PNG => cleanPng($data),
        IMAGETYPE_JPEG => cleanJpeg($data),
        IMAGETYPE_WEBP => cleanWebp($data),
        default => null,
    };
    if (!$clean || @getimagesizefromstring($clean) !== $info) return null;
    return [$info['mime'], $clean];
}

function isFontSlot(string $slot): bool
{
    return validFontId($slot);
}

function isUploadSlot(string $slot): bool
{
    return in_array($slot, IMAGE_SLOTS, true) || isFontSlot($slot);
}

// WOFF2 directory sizes use a variable-width UIntBase128 encoding.
function fontSizeField(string $data, int &$pos): ?int
{
    $value = 0;
    for ($i = 0; $i < 5 && isset($data[$pos]); $i++) {
        $byte = ord($data[$pos++]);
        if (($i === 0 && $byte === 0x80) || $value > 0x1ffffff) return null;
        $value = ($value << 7) | ($byte & 127);
        if ($byte < 128) return $value;
    }
    return null;
}

// The editor decodes glyphs with FontFace before upload. Check the container
// independently here, without trusting the filename or inflating font data.
function validatedFont(string $data): ?array
{
    $size = strlen($data);
    if ($size < 48 || $size > IMAGE_LIMIT) return null;
    $magic = substr($data, 0, 4);
    $woff2 = $magic === 'wOF2';
    $web = $woff2 || $magic === 'wOFF';
    $flavor = $web ? substr($data, 4, 4) : $magic;
    if (!in_array($flavor, ["\0\1\0\0",'OTTO'], true)) return null;
    $count = unpack('n', $data, $web ? 12 : 4)[1];
    if ($count < 9 || $count > 256) return null;
    $limit = 16 * 1024 * 1024;
    $sfnt = 12 + 16 * $count;
    $end = $web ? 44 + 20 * $count : $sfnt;
    $tables = [];
    if ($web) {
        $head = unpack('Nsize/ntables/nreserved/Nraw/Ncompressed', $data, 8);
        if ($head['size'] !== $size || $head['reserved'] || $head['raw'] > $limit) return null;
    }
    if ($woff2) {
        // Standard tag indices from the WOFF2 table directory. Custom tags
        // (index 63) are four literal bytes, including any trailing spaces.
        $tags = 'cmapheadhheahmtxmaxpnameOS/2postcvt fpgmglyflocaprepCFF VORGEBDT'
              . 'EBLCgasphdmxkernLTSHPCLTVDMXvheavmtxBASEGDEFGPOSGSUBEBSCJSTFMATH'
              . 'CBDTCBLCCOLRCPALSVG sbixacntavarbdatblocbslncvarfdscfeatfmtxfvar'
              . 'gvarhstyjustlcarmortmorxopbdproptrakZapfSilfGlatGlocFeatSill';
        $pos = 48;
        $expanded = 0;
        for ($i = 0; $i < $count; $i++) {
            if (!isset($data[$pos])) return null;
            $flags = ord($data[$pos++]);
            $index = $flags & 63;
            $tag = $index === 63 ? substr($data, $pos, 4) : substr($tags, $index * 4, 4);
            if ($index === 63) $pos += 4;
            $length = fontSizeField($data, $pos);
            if ($length === null || isset($tables[$tag]) || !preg_match('/^[ -~]{4}$/D', $tag)) return null;
            $tables[$tag] = $length;
            $sfnt += ($length + 3) & ~3;
            $version = $flags >> 6;
            $outline = $tag === 'glyf' || $tag === 'loca';
            if ($version !== ($outline ? 3 : 0)) {
                if ($outline ? $version !== 0 : ($tag !== 'hmtx' || $version !== 1)) return null;
                $length = fontSizeField($data, $pos);
                if ($length === null || ($tag === 'loca' && $length !== 0)) return null;
            }
            $expanded += $length;
        }
        if (!$head['compressed'] || $expanded > $limit) return null;
        $end = $pos + $head['compressed'];
    } else {
        if ($end > $size) return null;
        $ranges = [];
        for ($i = 0; $i < $count; $i++) {
            $pos = $web ? 44 + 20 * $i : 12 + 16 * $i;
            $tag = substr($data, $pos, 4);
            if (!preg_match('/^[ -~]{4}$/D', $tag) || isset($tables[$tag])) return null;
            $offset = unpack('N', $data, $pos + ($web ? 4 : 8))[1];
            $length = unpack('N', $data, $pos + 12)[1];
            $stored = $web ? unpack('N', $data, $pos + 8)[1] : $length;
            if ($offset % 4 || $offset + $stored > $size || $stored > $length || ($length && !$stored)) return null;
            if ($tag === 'head' && $stored === $length &&
                substr($data, $offset + 12, 4) !== "\x5f\x0f\x3c\xf5") return null;
            $tables[$tag] = $length;
            $sfnt += ($length + 3) & ~3;
            if ($stored) $ranges[] = [$offset, $stored];
        }
        sort($ranges);
        foreach ($ranges as [$offset, $stored]) {
            if ($offset < $end) return null;
            $end = $offset + $stored;
        }
    }
    if ($web) {
        if ($sfnt !== $head['raw']) return null;
        $extra = unpack('Nmeta/Nlength/Nraw/Nprivate/Nbytes', $data, $woff2 ? 28 : 24);
        if ((!$extra['raw']) !== (!$extra['length']) || $extra['raw'] > $limit) return null;
        foreach ([[$extra['meta'],$extra['length']],[$extra['private'],$extra['bytes']]] as [$offset,$length]) {
            if (!$offset && !$length) continue;
            if (!$length || $offset !== (($end + 3) & ~3)) return null;
            $end = $offset + $length;
        }
    }
    if ($end > $size || $size > (($end + 3) & ~3) || trim(substr($data, $end), "\0") !== '') return null;
    foreach (['head'=>54,'cmap'=>4,'hhea'=>36,'hmtx'=>4,'maxp'=>6,'name'=>6,'post'=>32,'OS/2'=>68] as $tag=>$min) {
        if (($tables[$tag] ?? 0) < $min) return null;
    }
    if ($flavor === 'OTTO' ? empty($tables['CFF ']) && empty($tables['CFF2']) :
        empty($tables['glyf']) || empty($tables['loca'])) return null;
    return [$woff2 ? 'font/woff2' : ($web ? 'font/woff' : ($flavor === 'OTTO' ? 'font/otf' : 'font/ttf')), $data];
}

function imageRevision(string $slot, string $dir): string
{
    if (!isUploadSlot($slot)) return '';
    $path = "$dir/$slot.image";
    if (is_link($dir) || is_link($path) || !is_file($path)) return '';
    $size = @filesize($path);
    if ($size === false || $size > IMAGE_LIMIT) return UNREADABLE_UPLOAD;
    $data = @file_get_contents($path, false, null, 0, IMAGE_LIMIT + 1);
    return $data === false || strlen($data) !== $size ? UNREADABLE_UPLOAD : hash('sha256', $data);
}

// Called under the shared settings lock. A failed read is not a revision:
// multiple different files can produce the same diagnostic marker.
function writableUploadRevision(string $slot, string $dir): string
{
    $revision = imageRevision($slot, $dir);
    if ($revision === UNREADABLE_UPLOAD) {
        throw new UnavailableUpload(tr('The stored file is unreadable or too large. Check the file on the boot device before retrying.'));
    }
    return $revision;
}

function uploadPreferences(string $dir): array
{
    [$config, $invalid] = readConfig($dir);
    // Login always has an installed settings document. Its absence is not
    // confirmation that a previously selected sign-in image is unused.
    if ($invalid || (LOGIN_COMPANION && !is_file($dir . '/settings.json'))) {
        throw new UnavailableUpload(tr('Recover the saved preferences before removing or replacing files.'));
    }
    return $config;
}

function readUpload(string $slot, string $dir): ?array
{
    if (!isUploadSlot($slot)) return null;
    $path = "$dir/$slot.image";
    if (is_link($dir) || is_link($path) || !is_file($path)) return null;
    $data = @file_get_contents($path, false, null, 0, IMAGE_LIMIT + 1);
    if (!$data) return null;
    if (str_starts_with($slot, 'font-') && $slot !== fontIdForRevision(hash('sha256', $data))) return null;
    return isFontSlot($slot) ? validatedFont($data) : sanitizedImage($data);
}

function readImage(string $slot, string $dir): ?array
{
    return in_array($slot, IMAGE_SLOTS, true) ? readUpload($slot, $dir) : null;
}

function readFont(string $slot, string $dir): ?array
{
    return isFontSlot($slot) ? readUpload($slot, $dir) : null;
}

/* CC_COMBINED_ONLY */function customLoginImage(array $config, string $dir): string
{
    $image = readImage('login',$dir);
    if (!$image) throw new \RuntimeException('Upload a valid login background first.');
    return 'data:'.$image[0].';base64,'.base64_encode($image[1]);
}

/* CC_END_COMBINED */function fontIdForRevision(string $revision): string
{
    return 'font-'.substr($revision, 0, 32);
}

function fontLabel(string $name, string $id): string
{
    // A browser may supply a name with a local path. Never retain that path
    // or use any part of the name in a filename, URL, CSS rule or identifier.
    $name = preg_replace('~^.*/~s', '', str_replace('\\', '/', $name));
    $name = preg_replace('/[^\pL\pN\pM._()-]+/u', ' ', $name) ?? '';
    preg_match('/^.{0,64}/u', trim($name, ' ._-'), $matches);
    $name = trim($matches[0], ' ._-');
    return preg_match('/[\pL\pN]/u', $name) ? $name : 'Font '.substr($id, 5, 8);
}

function readFontRecord(string $meta): array
{
    $raw = !is_link($meta) && is_file($meta) ? @file_get_contents($meta,false,null,0,1024) : false;
    $entry = $raw ? json_decode($raw, true, 3) : null;
    return is_array($entry) ? $entry : [];
}

function storeFontRecord(string $meta, array $record): void
{
    $json = json_encode($record, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);
    publishUpload($meta, $json, hash('sha256',$json));
}

function fontEntry(string $id, string $dir): ?array
{
    $path = "$dir/$id.image";
    if (!isFontSlot($id) || is_link($dir) || is_link($path) || !is_file($path)) return null;
    if (in_array($id, FONT_SLOTS, true)) {
        return ['name'=>'Uploaded font '.substr($id, -1), 'revision'=>imageRevision($id,$dir)];
    }
    // Only the three original slots have mutable content. New files use
    // their digest as an identity and cache the full revision with the label.
    $meta = "$dir/$id.name";
    $entry = readFontRecord($meta);
    $revision = $entry['revision'] ?? null;
    if (!is_string($revision) || !preg_match('/^[a-f0-9]{64}$/D',$revision) || fontIdForRevision($revision) !== $id
        || !empty($entry['stale']) || (isset($entry['size']) && $entry['size'] !== @filesize($path))
        || @filemtime($path) > @filemtime($meta)) {
        // Never send a known-stale revision to Remove. Old backups can lack
        // a label and a truncated file can retain an otherwise valid sidecar.
        $revision = imageRevision($id, $dir);
    }
    $name = is_string($entry['name'] ?? null) ? $entry['name'] : '';
    return ['name'=>fontLabel($name, $id), 'revision'=>$revision];
}

function storedFontIds(string $dir): array
{
    if (is_link($dir) || !is_dir($dir)) return [];
    $ids = [];
    foreach (@scandir($dir) ?: [] as $file) {
        if (!str_ends_with($file, '.image')) continue;
        $id = substr($file, 0, -6);
        if (isFontSlot($id)) $ids[] = $id;
    }
    return $ids;
}

function fontLibrary(string $dir): array
{
    $fonts = [];
    foreach (storedFontIds($dir) as $id) {
        $entry = fontEntry($id, $dir);
        if ($entry) $fonts[$id] = $entry;
    }
    uasort($fonts, static fn($a, $b) => strnatcasecmp($a['name'],$b['name']));
    return $fonts;
}

function headerUploadStyle(string $dir, ?array $fonts = null): void
{
    if (is_link($dir)) return;
    foreach (['header','background'] as $slot) {
        $file = "$dir/$slot.image";
        if (!is_file($file) || is_link($file)) continue;
        $url = URL.'picture.php?slot='.$slot.'&v='.(int)@filemtime($file);
        $variable = $slot === 'header' ? '--cc-upload' : '--cc-background-upload';
        echo '<style>html{',$variable,':url("',$url,'")}</style>';
    }
    // Non-editor pages supply just the selected and scheduled IDs.
    $selector = ':is(html[data-crimson-core],#crimson-core-settings,#crimson-core-sample)';
    $seen = [];
    foreach ($fonts ?? storedFontIds($dir) as $id) {
        if (!is_string($id) || !isFontSlot($id) || isset($seen[$id])) continue;
        $seen[$id] = true;
        $file = "$dir/$id.image";
        if (!is_file($file) || is_link($file)) continue;
        $suffix = str_starts_with($id,'font-') ? substr($id,5) : substr($id,-1);
        $family = '"Crimson Upload '.$suffix.'"';
        $variable = '--crimson-core-face-'.$id;
        echo '<style id="cc-file-',$id,'">@font-face{font-family:',$family,';src:url("',URL,
             'picture.php?slot=',$id,'&v=',(int)@filemtime($file),'");font-weight:100 900;font-display:swap}',
             $selector,'{',$variable,':',$family,',system-ui,var(--crimson-core-cjk),sans-serif}',
             $selector,'[data-crimson-core-font="',$id,'"]{--crimson-core-font:var(',$variable,')}</style>';
    }
}

// Serialize content and preference changes. Release this lock before
// refreshing login, which takes its own lock and rereads preferences.
function withUploadLock(string $dir, callable $operation): mixed
{
    $lock = "$dir/.settings.lock";
    if (is_link($dir) || !is_dir($dir) || is_link($lock)) throw new StaleConfig();
    $handle = @fopen($lock, 'c');
    if (!$handle) throw new \RuntimeException();
    try {
        if (!flock($handle, LOCK_EX)) throw new \RuntimeException();
        clearstatcache();
        return $operation();
    } finally {
        fclose($handle);
    }
}

function publishUpload(string $path, string $data, string $revision): void
{
    if (is_link($path)) throw new StaleConfig();
    $temp = $path.'.'.bin2hex(random_bytes(12));
    $stream = @fopen($temp, 'xb');
    if (!$stream) throw new \RuntimeException();
    try {
        $ok = fwrite($stream,$data) === strlen($data) && fflush($stream);
        if (!fclose($stream) || !$ok || @hash_file('sha256', $temp) !== $revision || !@rename($temp,$path)) {
            throw new \RuntimeException();
        }
    } finally {
        if (is_resource($stream)) fclose($stream);
        if (is_file($temp)) @unlink($temp);
    }
}

function addFont(string $data, string $filename, string $dir): array
{
    if (!validatedFont($data)) throw new \InvalidArgumentException('Invalid font');
    $revision = hash('sha256', $data);
    $id = fontIdForRevision($revision);
    return withUploadLock($dir, static function() use ($data, $filename, $dir, $revision, $id) {
        $path = "$dir/$id.image";
        $meta = "$dir/$id.name";
        if (is_link($path) || is_link($meta)) throw new StaleConfig();
        if (file_exists($path)) {
            if (!is_file($path)) throw new StaleConfig();
            $current = writableUploadRevision($id, $dir);
            $entry = fontEntry($id, $dir);
            if (!$entry) throw new StaleConfig();
            if ($current !== $revision) {
                // Restore only the exact original, with an intact record of
                // its full digest. Never replace a different valid font.
                $record = readFontRecord($meta);
                $old = @file_get_contents($path, false, null, 0, IMAGE_LIMIT + 1);
                if (($record['revision'] ?? null) !== $revision || $old === false || validatedFont($old)) {
                    throw new StaleConfig();
                }
                uploadPreferences($dir);
                publishUpload($path, $data, $revision);
                $entry['revision'] = $revision;
                // Repair committed above. The old label already identifies
                // this digest, so a failed cache refresh can safely warn.
                try {
                    storeFontRecord($meta, $entry + ['size'=>strlen($data)]);
                } catch (\Throwable) {
                    $entry['fontWarning'] = true;
                }
            }
            return ['id'=>$id] + $entry;
        }
        // Reuse an existing installed slot without changing its label, file
        // or any preferences that use it.
        foreach (FONT_SLOTS as $legacy) {
            $entry = fontEntry($legacy, $dir);
            if ($entry && $entry['revision'] === $revision) return ['id'=>$legacy] + $entry;
        }
        $stem = preg_replace('/\.(?:woff2?|[ot]tf)$/iD', '', $filename);
        $entry = ['name'=>fontLabel($stem,$id), 'revision'=>$revision];
        // Only an .image file makes the entry visible. Publish the sidecar
        // first so a reader cannot discover a half-written pair.
        storeFontRecord($meta, $entry + ['size'=>strlen($data)]);
        try {
            publishUpload($path, $data, $revision);
        } catch (\Throwable $e) {
            @unlink($meta);
            throw $e;
        }
        return ['id'=>$id] + $entry;
    });
}

function changeImage(string $slot, ?string $data, string $dir, string $expected, bool &$labelPending = false): string
{
    $labelPending = false;
    if (!isUploadSlot($slot) || ($data !== null && str_starts_with($slot, 'font-'))) {
        throw new \InvalidArgumentException('Unknown or immutable upload slot');
    }
    return withUploadLock($dir, static function() use ($slot, $data, $dir, $expected, &$labelPending) {
        $path = "$dir/$slot.image";
        $meta = "$dir/$slot.name";
        $libraryFont = str_starts_with($slot, 'font-');
        if (is_link($path) || ($libraryFont && is_link($meta))) throw new StaleConfig();
        if (writableUploadRevision($slot, $dir) !== $expected) {
            // Same-size damage within the filesystem timestamp resolution,
            // or legacy metadata without a size, can defeat the stat check.
            // Invalidate only our cache so a reload returns the real digest.
            if ($libraryFont && is_file($meta) && is_file($path)) {
                $record = readFontRecord($meta);
                if (empty($record['stale']) && ($record['revision'] ?? null) === $expected) {
                    storeFontRecord($meta, ['stale'=>true] + $record);
                }
            }
            throw new StaleConfig();
        }
        if ($data === null) {
            $config = uploadPreferences($dir);
            if (isset(usedUploads($config)[$slot])) throw new MissingUpload($slot);
            if (is_file($path) && !@unlink($path)) throw new \RuntimeException();
            // The .image file defines library membership. Removing it commits
            // the deletion. An orphan label gets replaced on the next upload.
            $labelPending = $libraryFont && is_file($meta) && !@unlink($meta);
            return '';
        }
        $revision = hash('sha256', $data);
        if ($revision !== $expected) {
            if ($expected !== '') uploadPreferences($dir);
            publishUpload($path, $data, $revision);
        }
        return $revision;
    });
}

function handleUpload(): never
{
    $slot = $_POST['slot'] ?? '';
    $adding = $slot === 'font';
    $clear = ($_POST['clear'] ?? '') === 'yes';
    if (!is_string($slot) || ($adding ? $clear : !isUploadSlot($slot)) ||
        (!$clear && str_starts_with($slot,'font-'))) reply(422,'Choose an upload slot.');
    $font = $adding || isFontSlot($slot);
    $data = null;
    try {
        if (!$clear) {
            $file = $_FILES['image'] ?? [];
            if (($file['error'] ?? -1)!==UPLOAD_ERR_OK || !is_uploaded_file($file['tmp_name'])) reply(422,'Check upload size and try again.');
            $bytes = @file_get_contents($file['tmp_name'],false,null,0,IMAGE_LIMIT+1);
            if ($adding) {
                $entry = addFont($bytes ?: '', $file['name'], DIRECTORY);
                $warning = $entry['fontWarning'] ?? false;
                reply(200, $warning ? 'Font restored. Could not refresh its label. Check the boot device.' :
                    'Font stored on this server. Save your selection to apply.',
                    imageRevision:$entry['revision'], fontId:$entry['id'], fontName:$entry['name'], fontWarning:$warning);
            }
            $fileData = $bytes ? ($font ? validatedFont($bytes) : sanitizedImage($bytes)) : null;
            if (!$fileData) throw new \InvalidArgumentException();
            $data = $fileData[1];
        }
        $expected = $_POST['imageRevision'] ?? null;
        if (!is_string($expected)) throw new StaleConfig();
        $labelPending = false;
        $revision = changeImage($slot, $data, DIRECTORY, $expected, $labelPending);
    } catch (\InvalidArgumentException) {
        reply(422,$font ? 'Use a WOFF2, WOFF, TTF or OTF font up to 1.5 MiB.' :
              'Use a still PNG, JPEG or WebP up to 1.5 MiB and 16 megapixels.');
    } catch (UnavailableUpload $failure) {
        reply(409, $failure->getMessage());
    } catch (StaleConfig) {
        if ($font) reply(409,'The font changed or is unavailable. Reload before replacing it.');
        reply(409,'The image changed or is unavailable. Reload before replacing it.');
    } catch (MissingUpload) {
        if ($font) reply(409,'This font is in use. Save a different font for the base appearance and any scheduled profiles before removing it.');
        reply(409,'This image is in use. Save a different scene for the base appearance and any scheduled profiles before removing it.');
    } catch (\Throwable) {
        if ($font) reply(500,'Could not update the font. Check the boot device and free space.');
        reply(500,'Could not update the image. Check the boot device and free space.');
    }
    $warning = false;
/* CC_COMBINED_ONLY */    if ($slot === 'login') {
        try {
            if (!loadModule('LoginRecovery')) throw new \RuntimeException('Incomplete login recovery');
            $state = @parse_ini_file('/var/local/emhttp/var.ini',false,INI_SCANNER_RAW) ?: [];
            refreshLogin(DIRECTORY,$state);
        } catch (\Throwable) { $warning = true; }
    }
/* CC_END_COMBINED */    $message = $data === null ? 'Image removed.' : 'Image stored on this server. Save your selection to apply.';
    if ($font) $message = $data === null ? 'Font removed.' : 'Font stored on this server. Save your selection to apply.';
    if ($labelPending) $message = 'Font removed. Its label could not be deleted. Check the boot device.';
/* CC_COMBINED_ONLY */    if ($warning) $message = tr($message) . ' ' . tr('Check login styling in Advanced before signing out.');/* CC_END_COMBINED */
    reply(200, $message, [], $warning, $revision);
}

const UPLOADS_READY = true;
