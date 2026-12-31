<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\{CAPACITY_DEFAULTS, DEFAULTS, PROFILE_EXCLUDE};
use function CrimsonCore\{decodeSettings, loadModule, runtimeAssets, temperatureLimits, validate};

require_once __DIR__ . '/../src/lib/Theme.php';

function expectCapacity(bool $ok, string $message): void
{
    if (!$ok) throw new \RuntimeException($message);
}

expectCapacity(loadModule('Temperatures'), 'Load the shared storage and sensor controller');
$prior = array_diff_key(DEFAULTS, CAPACITY_DEFAULTS);
$prior['enabled'] = false;
$prior['tempStyle'] = 'accent';
$prior['palette'] = 'teal';
expectCapacity(decodeSettings(json_encode($prior, JSON_THROW_ON_ERROR)) === array_replace(DEFAULTS, $prior),
    'Upgrades preserve activation, sensor style and palette');
expectCapacity(decodeSettings(json_encode($prior + ['capEnabled'=>true], JSON_THROW_ON_ERROR)) === null,
    'Do not silently fill in partially damaged preferences');
expectCapacity(!array_diff(array_keys(CAPACITY_DEFAULTS), PROFILE_EXCLUDE),
    'Scheduled profiles cannot overwrite storage settings');
foreach (['capWarn'=>90, 'capCrit'=>79, 'capGB'=>0, 'capStyle'=>'unknown', 'capLimits'=>'native',
          'capAbsolute'=>1, 'capColor'=>true, 'capPercent'=>'false'] as $name=>$invalid) {
    expectCapacity(validate([$name=>$invalid] + DEFAULTS) === null, 'Invalid storage option accepted for '.$name);
}
expectCapacity(validate(['capWarn'=>99, 'capCrit'=>100, 'capGB'=>1000000] + DEFAULTS) !== null,
    'The boundary values are valid');

$default = temperatureLimits([], includeCapacity: true)['capacity'];
expectCapacity($default['warning'] === 70 && $default['critical'] === 90 && $default['decimal'] === '.'
    && $default['byteGroup'] === null && !$default['drives'], 'Use the native Dynamix disk limits in automatic mode');
foreach ([['0','.,',','], [0,',.','.'], [0,'. ',' '], [0,',',''], ['-1','.,',null], [1,',.',null], [false,',.',null]] as [$scale,$number,$group]) {
    $policy = temperatureLimits(compact('scale','number'), includeCapacity: true)['capacity'];
    expectCapacity($policy['byteGroup'] === $group, 'Accept unitless bytes only for disabled scaling');
}
$limits = temperatureLimits(['warning'=>'72', 'critical'=>'95', 'number'=>',.'], [
    ['name'=>'disk1', 'warning'=>'0', 'critical'=>'91', 'id'=>'SERIAL', 'device'=>'DEVICE', 'fsFree'=>123456789],
    ['name'=>'disk2', 'warning'=>'78', 'critical'=>'-1'],
    ['name'=>'pool-1~cache', 'warning'=>-1, 'critical'=>0],
    ['name'=>'flash', 'warning'=>101, 'critical'=>'bad'],
    ['name'=>'<untrusted>'], ['name'=>[]], false,
], [
    ['name'=>'dev1', 'warning'=>0, 'critical'=>0],
    ['name'=>'disk2', 'critical'=>10],
], includeCapacity: true);
expectCapacity($limits['capacity']['decimal'] === ',' && $limits['capacity']['drives'] === [
    'disk1'=>[0,91], 'disk2'=>[78,95], 'pool-1~cache'=>[72,0], 'flash'=>[72,95], 'dev1'=>[0,0],
], 'Per-device inheritance, disabled alerts, subpools, invalid limits and duplicate slots');
expectCapacity(!preg_match('/SERIAL|DEVICE|untrusted|123456789/', json_encode($limits, JSON_THROW_ON_ERROR)),
    'Exclude identifiers and stale storage samples from the policy');
foreach (['es_ES'=>'Libre', 'zh_CN'=>'可用'] as $locale=>$label) {
    $_SESSION['locale'] = $locale;
    $capacity = temperatureLimits(['warning'=>0, 'critical'=>'0'], includeCapacity: true)['capacity'];
    expectCapacity($capacity['labels']['free'] === $label && $capacity['warning'] === 0 && $capacity['critical'] === 0,
        'Respect the active locale and disabled server thresholds');
}
unset($_SESSION['locale']);
foreach (['Main', 'Dashboard', 'Docker', 'VMs', 'Apps'] as $page) {
    foreach ([[true,false], [false,true], [true,true], [false,false]] as [$temperature, $capacity]) {
        $config = ['tempEnabled'=>$temperature, 'capEnabled'=>$capacity] + DEFAULTS;
        [$css] = runtimeAssets($config, $page === 'Apps', false, [$page]);
        $needed = in_array($page, ['Main','Dashboard'], true) && ($temperature || $capacity);
        expectCapacity(in_array('temperatures.css', $css, true) === $needed, 'Check device controller scope on '.$page);
    }
}
[$css] = runtimeAssets(['tempStyle'=>'native', 'capStyle'=>'native'] + DEFAULTS, false, false, ['Main']);
expectCapacity(!in_array('temperatures.css', $css, true), 'Native modes omit the controller');
echo "PASS  Storage settings, drive overrides, controller scope, localization and privacy\n";
