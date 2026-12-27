<?php
declare(strict_types=1);

namespace CrimsonCore;

const IMAGE_LIMIT = 1536 * 1024;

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

function imageRevision(string $slot, string $dir): string
{
    $path = "$dir/$slot.image";
    if (is_link($dir) || is_link($path) || !is_file($path)) return '';
    $data = @file_get_contents($path, false, null, 0, IMAGE_LIMIT + 1);
    return $data === false || strlen($data) > IMAGE_LIMIT ? 'unreadable' : hash('sha256', $data);
}

function readImage(string $slot, string $dir): ?array
{
    if (!in_array($slot, ['header','login'], true)) return null;
    $path = "$dir/$slot.image";
    if (is_link($dir) || is_link($path) || !is_file($path)) return null;
    $data = @file_get_contents($path, false, null, 0, IMAGE_LIMIT + 1);
    return $data ? sanitizedImage($data) : null;
}

function customLoginImage(array $config, string $dir): string
{
    $image = readImage('login',$dir);
    if (!$image) throw new \RuntimeException('Upload a valid login background first.');
    return 'data:'.$image[0].';base64,'.base64_encode($image[1]);
}

function headerUploadStyle(string $dir): void
{
    $file = $dir.'/header.image';
    if (is_file($file) && !is_link($file)) {
        echo '<style>html{--cc-upload:url("',URL,'picture.php?slot=header&v=',(int)filemtime($file),'")}</style>';
    }
}

// Serialize image changes with preference saves. Release the settings lock
// before refreshing login, which takes its own lock and rereads preferences.
function changeImage(string $slot, ?string $data, string $dir, string $expected): string
{
    $path = "$dir/$slot.image";
    $lock = "$dir/.settings.lock";
    if (is_link($dir) || !is_dir($dir) || is_link($lock) || is_link($path)) throw new StaleConfig();
    $handle = @fopen($lock, 'c');
    if (!$handle) throw new \RuntimeException();
    $temp = null;
    try {
        if (!flock($handle, LOCK_EX)) throw new \RuntimeException();
        clearstatcache();
        if (is_link($path) || imageRevision($slot, $dir) !== $expected) throw new StaleConfig();
        if ($data === null) {
            [$config] = readConfig($dir);
            if (isset(usedUploads($config)[$slot])) throw new MissingUpload($slot);
            if (is_file($path) && !@unlink($path)) throw new \RuntimeException();
            return '';
        }
        $revision = hash('sha256', $data);
        if ($revision === $expected) return $revision;
        $name = $path.'.'.bin2hex(random_bytes(12));
        $stream = @fopen($name, 'xb');
        if (!$stream) throw new \RuntimeException();
        $temp = $name;
        $ok = fwrite($stream,$data) === strlen($data) && fflush($stream);
        if (!fclose($stream) || !$ok || @hash_file('sha256', $temp) !== $revision || !@rename($temp,$path)) {
            throw new \RuntimeException();
        }
        $temp = null;
        return $revision;
    } finally {
        if ($temp !== null) @unlink($temp);
        fclose($handle);
    }
}

function handleUpload(): never
{
    $slot = $_POST['slot'] ?? '';
    if (!in_array($slot,['header','login'],true)) reply(422,'Choose a header or login image.');
    $data = null;
    if (($_POST['clear'] ?? '') !== 'yes') {
        $file = $_FILES['image'] ?? [];
        if (($file['error'] ?? -1)!==UPLOAD_ERR_OK || !is_uploaded_file($file['tmp_name'])) reply(422,'Check upload size and try again.');
        $bytes = @file_get_contents($file['tmp_name'],false,null,0,IMAGE_LIMIT+1);
        $image = $bytes ? sanitizedImage($bytes) : null;
        if (!$image) reply(422,'Use a still PNG, JPEG or WebP up to 1.5 MiB and 16 megapixels.');
        $data = $image[1];
    }
    try {
        $expected = $_POST['imageRevision'] ?? null;
        if (!is_string($expected)) throw new StaleConfig();
        $revision = changeImage($slot, $data, DIRECTORY, $expected);
    } catch (StaleConfig) {
        reply(409,'The image changed or is unavailable. Reload before replacing it.');
    } catch (MissingUpload) {
        reply(409,'This image is in use. Save a different scene for the base appearance and any scheduled profiles before removing it.');
    } catch (\Throwable) {
        reply(500,'Could not update the image. Check the boot device and free space.');
    }
    $warning = false;
    if ($slot === 'login') {
        try {
            require_once __DIR__.'/Login.php';
            $state = @parse_ini_file('/var/local/emhttp/var.ini',false,INI_SCANNER_RAW) ?: [];
            syncLogin(DIRECTORY,$state);
        } catch (\Throwable) { $warning = true; }
    }
    $message = $data === null ? 'Image removed.' : 'Image stored on this server. Save your selection to apply.';
    if ($warning) $message = tr($message) . ' ' . tr('Check login styling in Advanced before signing out.');
    reply(200, $message, [], $warning, $revision);
}
