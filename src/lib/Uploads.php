<?php
declare(strict_types=1);

namespace CrimsonCore;

const IMAGE_LIMIT = 1536 * 1024;

function imageType(string $data): ?string
{
    if (strlen($data) > IMAGE_LIMIT) return null;
    $info = @getimagesizefromstring($data);
    if (!$info || !$info[0] || !$info[1] || max($info[0],$info[1])>8192 || $info[0]*$info[1]>16777216) return null;
    return match ($info[2]) {
        IMAGETYPE_PNG => str_ends_with($data, "IEND\xaeB\x60\x82") && !str_contains($data,'acTL') ? 'image/png' : null,
        IMAGETYPE_JPEG => str_ends_with($data, "\xff\xd9") ? 'image/jpeg' : null,
        IMAGETYPE_WEBP => !str_contains(substr($data, 0, 96),'ANIM') ? 'image/webp' : null,
        default => null,
    };
}

function readImage(string $slot, string $dir): ?array
{
    if (!in_array($slot, ['header','login'], true)) return null;
    $path = "$dir/$slot.image";
    if (is_link($dir) || is_link($path) || !is_file($path)) return null;
    $data = @file_get_contents($path, false, null, 0, IMAGE_LIMIT + 1);
    $type = $data ? imageType($data) : null;
    return $type ? [$type, $data] : null;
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

function refreshImage(string $slot): void
{
    if ($slot !== 'login') return;
    try {
        require_once __DIR__.'/Login.php';
        $state = @parse_ini_file('/var/local/emhttp/var.ini',false,INI_SCANNER_RAW) ?: [];
        syncLogin(DIRECTORY,$state);
    } catch (\Throwable) {
        reply(200,'Image changed. Check login styling in Advanced before signing out.',[],true);
    }
}

function handleUpload(): never
{
    $slot = $_POST['slot'] ?? '';
    if (!in_array($slot,['header','login'],true)) reply(422,'Choose a header or login image.');
    $dir = DIRECTORY;
    $path = "$dir/$slot.image";
    if (is_link($dir) || is_link($path) || !is_dir($dir)) reply(409,'The settings directory is unavailable.');
    if (($_POST['clear'] ?? '') === 'yes') {
        if (is_file($path) && !@unlink($path)) reply(500,'Could not remove image.');
        refreshImage($slot);
        reply(200,'Image removed. Select a built-in design and save.');
    }
    $file = $_FILES['image'] ?? [];
    if (($file['error'] ?? -1)!==UPLOAD_ERR_OK || !is_uploaded_file($file['tmp_name'])) reply(422,'Check upload size and try again.');
    $data = file_get_contents($file['tmp_name'],false,null,0,IMAGE_LIMIT+1);
    if (!$data || !imageType($data)) reply(422,'Use a still PNG, JPEG or WebP up to 1.5 MiB and 16 megapixels.');
    $temp = $path.'.'.bin2hex(random_bytes(12));
    $stream = @fopen($temp,'xb');
    if (!$stream) reply(500,'Could not create image.');
    $ok = fwrite($stream,$data) === strlen($data) && fflush($stream);
    if (!fclose($stream) || !$ok || !@rename($temp,$path)) {
        @unlink($temp);
        reply(500,'Could not save image. Check the boot device.');
    }
    refreshImage($slot);
    reply(200,'Image stored on this server. Save your selection to apply.');
}
