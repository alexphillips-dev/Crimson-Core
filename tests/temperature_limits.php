<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\{DEFAULTS, TEMP_DEFAULTS, PROFILE_EXCLUDE};
use function CrimsonCore\{decodeSettings, loadModule, temperatureLimits, validate};

require_once __DIR__ . '/../src/lib/Theme.php';

function check(bool $ok, string $message): void
{
    if (!$ok) throw new \RuntimeException($message);
}

check(loadModule('Temperatures'), 'Load temperature limits through the optional module loader');
$prior = array_diff_key(DEFAULTS, TEMP_DEFAULTS);
$prior['enabled'] = false;
$prior['palette'] = 'violet';
$migrated = decodeSettings(json_encode($prior, JSON_THROW_ON_ERROR));
check($migrated === array_replace(DEFAULTS, $prior), 'Upgrade keeps existing appearance and activation');
check(!array_diff(array_keys(TEMP_DEFAULTS), PROFILE_EXCLUDE), 'Visual profiles preserve all temperature controls');
foreach (['tempStyle'=>'invalid', 'tempEnabled'=>1, 'tempLimits'=>'bad', 'cpuWarn'=>90, 'gpuCrit'=>151,
          'boardWarn'=>0, 'ssdCrit'=>'80', 'hddCrit'=>44] as $name=>$bad) {
    check(validate([$name=>$bad] + DEFAULTS) === null, 'Invalid temperature setting accepted for '.$name);
}
$default = temperatureLimits([]);
check($default === ['unit'=>'C', 'top'=>120, 'hdd'=>[45,55], 'ssd'=>[60,70], 'drives'=>[], 'solid'=>[],
    'cpu'=>[75,90], 'board'=>[55,70], 'gpu'=>[75,90]],
    'Dynamix defaults without any installed disks');
$display = ['unit'=>'F', 'hot'=>'42', 'max'=>'51', 'hotssd'=>'-1', 'maxssd'=>'68', 'top'=>'110'];
$devices = [
    ['name'=>'parity', 'rotational'=>'1', 'id'=>'SECRET_SERIAL', 'device'=>'sdprivate'],
    ['name'=>'disk1', 'hotTemp'=>'0', 'maxTemp'=>'47'],
    ['name'=>'disk2', 'hotTemp'=>'39', 'maxTemp'=>'-1'],
    ['name'=>'pool-1~cache2', 'rotational'=>'0', 'hotTemp'=>'58'],
    ['name'=>'cache', 'transport'=>'nvme', 'maxTemp'=>0],
    ['name'=>'flash', 'rotational'=>0],
];
$limits = temperatureLimits($display, $devices, [
    ['name'=>'dev1', 'transport'=>'nvme', 'hotTemp'=>'64', 'maxTemp'=>'74'],
    ['name'=>'disk1', 'maxTemp'=>99],
    ['id'=>'SECRET_ID', 'device'=>'sdprivate'],
    ['name'=>'<script>', 'hotTemp'=>45],
    ['name'=>['nested']],
    false,
]);
check($limits['unit'] === 'F' && $limits['top'] === 110 && $limits['hdd'] === [42,51] &&
    $limits['ssd'] === [42,68], 'Thresholds stay in Celsius and each SSD value inherits independently');
check($limits['drives'] === [
    'parity'=>[42,51], 'disk1'=>[0,47], 'disk2'=>[39,51], 'pool-1~cache2'=>[58,68],
    'cache'=>[42,0], 'flash'=>[42,68], 'dev1'=>[64,74],
], 'Individual limits, disabled alarms, subpools, boot, NVMe and extra devices');
check($limits['solid'] === ['pool-1~cache2', 'cache', 'flash', 'dev1'],
    'Custom mode identifies solid-state drives even when they have individual limits');
check(!preg_match('/SECRET|sdprivate|script/', json_encode($limits, JSON_THROW_ON_ERROR)),
    'No hardware identity or untrusted markup in the browser payload');
$safe = temperatureLimits(['unit'=>[], 'hot'=>'', 'max'=>900, 'hotssd'=>'0', 'maxssd'=>'-1', 'top'=>'bad'],
    [['name'=>'disk4', 'hotTemp'=>'52 deg', 'maxTemp'=>[]]]);
check($safe['unit'] === 'C' && $safe['top'] === 120 && $safe['ssd'] === [0,55] &&
    $safe['drives']['disk4'] === [45,55], 'Malformed limits inherit without disabling warnings');
echo "PASS  Unraid device temperature thresholds, overrides, unit and privacy\n";
