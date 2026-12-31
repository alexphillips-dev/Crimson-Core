<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\{DEFAULTS, WIDGET_DEFAULTS, WIDGET_RANGES};
use function CrimsonCore\{decodeSettings, effectiveTheme, scheduledProfiles, validate};

require_once __DIR__ . '/../src/lib/Theme.php';

function expectWidget(bool $ok, string $message): void
{
    if (!$ok) throw new \RuntimeException($message);
}

$prior = ['widgeticons'=>false, 'widgetgap'=>'tight', 'density'=>'comfortable', 'cpuWarn'=>55]
    + array_diff_key(DEFAULTS, WIDGET_DEFAULTS);
expectWidget(decodeSettings(json_encode($prior, JSON_THROW_ON_ERROR)) === array_replace(DEFAULTS, $prior),
    'Upgrade without altering existing Dashboard styling or CPU temperature thresholds');
expectWidget(decodeSettings(json_encode($prior + ['graph'=>'gradient'], JSON_THROW_ON_ERROR)) === null,
    'Do not silently fill in damaged Dashboard preferences');

foreach (['cpu','ram'] as $prefix) {
    $warm = $prefix.'Warm';
    $hot = $prefix.'Hot';
    foreach ([[1,2], [99,100]] as [$a,$b]) {
        expectWidget(validate([$warm=>$a, $hot=>$b] + DEFAULTS) !== null, "Accept $prefix percentage bounds");
    }
    foreach ([[0,90], [10,101], [70,70], [91,90], [70.5,90], ['70',90], [70,false]] as [$a,$b]) {
        expectWidget(validate([$warm=>$a, $hot=>$b] + DEFAULTS) === null, "Reject unordered or invalid $prefix thresholds");
    }
}
foreach (['graph'=>['classic','minimal','gradient','mono'], 'widgetLine'=>['left','top','bottom','none']] as $key=>$values) {
    foreach ($values as $value) expectWidget(validate([$key=>$value] + DEFAULTS) !== null, "Accept $key $value");
    expectWidget(validate([$key=>'invalid'] + DEFAULTS) === null, "Reject unknown $key");
}
expectWidget(validate(['widgetAlerts'=>'on'] + DEFAULTS) === null, 'Widget highlights require a boolean');

$id = '0123456789abcdef';
$profile = static fn(array $patch): string => json_encode([
    ['name'=>'Servers', 'id'=>$id, 'values'=>$patch],
], JSON_THROW_ON_ERROR);
$visual = ['widgetAlerts'=>false, 'widgetLine'=>'top', 'graph'=>'mono'];
$limits = ['cpuWarm'=>60, 'cpuHot'=>76, 'ramWarm'=>82, 'ramHot'=>97];
$config = validate(['schedule'=>'time', 'dayProfile'=>$id, 'profiles'=>$profile($visual),
    'clockDay'=>'07:00', 'clockNight'=>'19:00'] + $limits + DEFAULTS);
expectWidget($config !== null, 'Accept a visual Dashboard profile');
$active = effectiveTheme($config, __DIR__, new \DateTimeImmutable('2026-01-03 12:00'));
expectWidget(!array_diff_assoc($visual + $limits, $active), 'Apply the look and keep server-specific thresholds');
$slots = scheduledProfiles($config);
expectWidget(!array_diff_assoc($visual, $slots['dayProfile']) && !array_intersect_key($slots['dayProfile'], WIDGET_RANGES),
    'Browser scheduling receives only the visual Dashboard controls');
foreach (['cpuWarm'=>62, 'cpuHot'=>87, 'ramWarm'=>80, 'ramHot'=>93, 'graph'=>'other', 'widgetAlerts'=>1] as $key=>$value) {
    expectWidget(validate(['profiles'=>$profile([$key=>$value])] + DEFAULTS) === null, "Reject $key in profile import");
}

echo "PASS Dashboard settings, independent thresholds, migration and scheduled profiles\n";
