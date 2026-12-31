<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\{DEFAULTS, WORKLOAD_DEFAULTS};
use function CrimsonCore\{decodeSettings, scheduledProfiles, validate};

require_once __DIR__ . '/../src/lib/Theme.php';

function expectWorkload(bool $ok, string $message): void
{
    if (!$ok) throw new \RuntimeException($message);
}

$prior = ['enabled'=>false, 'graph'=>'mono', 'widgetAlerts'=>false, 'integration'=>false]
    + array_diff_key(DEFAULTS, WORKLOAD_DEFAULTS);
expectWorkload(decodeSettings(json_encode($prior, JSON_THROW_ON_ERROR)) === array_replace(DEFAULTS, $prior),
    'Existing servers gain both style options without changing their activation or other settings');
foreach (WORKLOAD_DEFAULTS as $name=>$default) {
    expectWorkload($default === true, "Enable $name by default");
    expectWorkload(decodeSettings(json_encode($prior + [$name=>true], JSON_THROW_ON_ERROR)) === null,
        "Reject a partial schema containing only $name");
    foreach (['true', 0, null] as $bad) {
        expectWorkload(validate([$name=>$bad] + DEFAULTS) === null, "Require a boolean for $name");
    }
}

$looks = [
    ['id'=>'1111111111111111', 'name'=>'Day', 'values'=>['networkLabels'=>false]],
    ['id'=>'2222222222222222', 'name'=>'Night', 'values'=>['workloadIcons'=>false]],
];
$cfg = validate(['profiles'=>json_encode($looks, JSON_THROW_ON_ERROR), 'schedule'=>'system',
    'dayProfile'=>$looks[0]['id'], 'nightProfile'=>$looks[1]['id']] + DEFAULTS);
expectWorkload($cfg !== null, 'Accept independent visual workload preferences in stored profiles');
$slots = scheduledProfiles($cfg);
foreach (['dayProfile','nightProfile'] as $index=>$key) {
    foreach ($looks[$index]['values'] + WORKLOAD_DEFAULTS as $name=>$value) {
        expectWorkload($slots[$key][$name] === $value, "Respect $name opt-out or inherited default in $key");
    }
}
$looks[0]['values']['networkLabels'] = 'false';
expectWorkload(validate(['profiles'=>json_encode($looks, JSON_THROW_ON_ERROR)] + DEFAULTS) === null,
    'Reject invalid workload preference types inside imported profiles');

echo "PASS Docker and VM settings, upgrades and scheduled profiles\n";
