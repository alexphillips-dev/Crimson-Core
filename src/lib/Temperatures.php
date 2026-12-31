<?php
declare(strict_types=1);

namespace CrimsonCore;

// Unraid stores the limits in Celsius even when its display unit is Fahrenheit.
// A zero disables that individual warning. A negative value means inherit.
function temperatureLimit(mixed $value, int $fallback): int
{
    if (is_string($value) && preg_match('/^[0-9]{1,3}$/D', $value)) $value = (int)$value;
    return is_int($value) && $value >= 0 && $value <= 300 ? $value : $fallback;
}

function temperatureLimits(array $display, array $disks = [], array $devs = []): array
{
    // dynamix/default.cfg supplies these defaults. Inherit each SSD threshold
    // separately when the corresponding override is unset in Disk Settings.
    $hdd = [temperatureLimit($display['hot'] ?? null, 45), temperatureLimit($display['max'] ?? null, 55)];
    $ssd = [
        temperatureLimit($display['hotssd'] ?? 60, $hdd[0]),
        temperatureLimit($display['maxssd'] ?? 70, $hdd[1]),
    ];
    $drives = [];
    $solid = [];
    // template.php already merged the individual SMART settings into these
    // records. Use only logical slot names present in Unraid's device links.
    // Never call get_nvme_info(): it executes nvme on each device. Where
    // firmware limits aren't represented in the markup, use the SSD policy.
    foreach ([$disks, $devs] as $list) {
        foreach ($list as $disk) {
            if (!is_array($disk)) continue;
            $name = $disk['name'] ?? null;
            if (!is_string($name) || !preg_match('/^[a-z][a-z0-9~._-]{0,127}$/D', $name) || isset($drives[$name])) continue;
            $isSolid = in_array($disk['rotational'] ?? null, [0, '0', false], true) || ($disk['transport'] ?? '') === 'nvme';
            if ($isSolid) $solid[] = $name;
            $base = $isSolid ? $ssd : $hdd;
            $drives[$name] = [
                temperatureLimit($disk['hotTemp'] ?? null, $base[0]),
                temperatureLimit($disk['maxTemp'] ?? null, $base[1]),
            ];
        }
    }
    return [
        'unit' => ($display['unit'] ?? '') === 'F' ? 'F' : 'C',
        'top' => temperatureLimit($display['top'] ?? null, 120),
        'hdd' => $hdd, 'ssd' => $ssd, 'drives' => $drives, 'solid' => $solid,
        'cpu' => [TEMP_DEFAULTS['cpuWarn'], TEMP_DEFAULTS['cpuCrit']],
        'board' => [TEMP_DEFAULTS['boardWarn'], TEMP_DEFAULTS['boardCrit']],
        'gpu' => [TEMP_DEFAULTS['gpuWarn'], TEMP_DEFAULTS['gpuCrit']],
    ];
}

const TEMPERATURES_READY = true;
