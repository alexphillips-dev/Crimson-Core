<?php
declare(strict_types=1);

namespace CrimsonCore\Tests;

use const CrimsonCore\{DEFAULTS, FINISH_DEFAULTS};
use function CrimsonCore\{decodeSettings, profileAppearance, validate};

require_once __DIR__ . '/../src/lib/Theme.php';

function expectFinish(bool $ok, string $message): void
{
    if (!$ok) throw new \RuntimeException($message);
}

$prior = ['enabled'=>false, 'compact'=>true, 'surface'=>'terminal', 'palette'=>'custom']
    + array_diff_key(DEFAULTS, FINISH_DEFAULTS);
expectFinish(decodeSettings(json_encode($prior, JSON_THROW_ON_ERROR)) === array_replace(DEFAULTS, $prior),
    'Migrate a complete prior schema without changing activation or design choices');
expectFinish(decodeSettings(json_encode($prior + ['edge'=>100], JSON_THROW_ON_ERROR)) === null,
    'Do not repair incomplete finish preferences silently');
expectFinish(array_intersect_key(profileAppearance(['surface'=>'glass'], DEFAULTS), FINISH_DEFAULTS) === FINISH_DEFAULTS,
    'Existing profiles inherit neutral finish settings');

foreach (['edge', 'tint', 'chroma'] as $key) {
    foreach ([0, 100, 150] as $n) {
        expectFinish(validate([$key=>$n] + DEFAULTS)[$key] === $n, "Accept $key at $n%");
    }
    foreach ([-1, 151, '100', 50.5, false] as $bad) {
        expectFinish(validate([$key=>$bad] + DEFAULTS) === null, "Reject invalid $key");
    }
}
foreach ([
    'surface'=>['carbon', 'midnight', 'minimal', 'industrial', 'oled', 'frosted'],
    'shadow'=>['auto', 'none', 'subtle', 'standard', 'strong'],
    'density'=>['standard', 'comfortable', 'dense'],
    'corners'=>['fine', 'medium', 'large'],
] as $key=>$choices) {
    foreach ($choices as $value) {
        expectFinish(validate([$key=>$value] + DEFAULTS)[$key] === $value, "Accept $key $value");
    }
    expectFinish(validate([$key=>'unknown'] + DEFAULTS) === null, "Reject unknown $key");
}

$colors = ['success'=>'#005544', 'warning'=>'#eebb00', 'danger'=>'#ff3344', 'info'=>'#55ccff'];
$values = ['colors'=>json_encode($colors, JSON_THROW_ON_ERROR), 'density'=>'comfortable', 'compact'=>true,
    'edge'=>0, 'tint'=>150, 'chroma'=>32, 'surface'=>'midnight', 'corners'=>'fine', 'shadow'=>'strong'];
$profile = static fn(array $patch): string => json_encode([
    ['name'=>'Midnight', 'id'=>'0123456789abcdef', 'values'=>$patch],
], JSON_THROW_ON_ERROR);
expectFinish(validate(['profiles'=>$profile($values)] + DEFAULTS) !== null, 'Save all finish controls in profiles');
expectFinish(array_intersect_key(profileAppearance($values, DEFAULTS), $values) === $values,
    'Apply every saved finish control including the base spacing under compact mode');
foreach (['{"success":"#f00"}', '{"danger":false}', '{"unknown":"#000000"}'] as $json) {
    expectFinish(validate(['profiles'=>$profile(['colors'=>$json])] + DEFAULTS) === null,
        'Reject malformed or unrecognized semantic color overrides inside profiles');
}

echo "PASS surface settings, semantic colors, profile validation and upgrades\n";
