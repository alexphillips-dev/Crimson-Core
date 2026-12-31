<?php
declare(strict_types=1);

namespace CrimsonCore;

// Both sensor and filesystem limits use zero to disable a warning and
// negative values to inherit the corresponding server limit.
function deviceLimit(mixed $value, int $fallback, int $max = 300): int
{
    if (is_string($value) && preg_match('/^[0-9]{1,3}$/D', $value)) $value = (int)$value;
    return is_int($value) && $value >= 0 && $value <= $max ? $value : $fallback;
}

function capacityPolicy(array $display): array
{
    // Native defaults come from dynamix/default.cfg. Unraid has separate
    // per-device overrides. Alert percentages refer to space used.
    $number = is_string($display['number'] ?? null) ? $display['number'] : '.,';
    $group = $number[1] ?? '';
    return [
        'warning' => deviceLimit($display['warning'] ?? null, 70, 100),
        'critical' => deviceLimit($display['critical'] ?? null, 90, 100),
        'decimal' => ($number[0] ?? '') === ',' ? ',' : '.',
        // my_scale() omits units for scale=0. Null means units are required.
        'byteGroup' => in_array($display['scale'] ?? null, [0, '0'], true)
            ? (in_array($group, ['.', ',', ' '], true) ? $group : '') : null,
        'drives' => [],
        'labels' => [
            'disk'=>tr('Disk'), 'total'=>tr('Total'), 'capacity'=>tr('Capacity'),
            'used'=>tr('Used'), 'free'=>tr('Free'), 'utilization'=>tr('Utilization'),
            'warning'=>tr('Warning'), 'critical'=>tr('Critical'), 'healthy'=>tr('Healthy'), 'disabled'=>tr('Disabled'),
        ],
    ];
}

function temperatureLimits(array $display, array $disks = [], array $devs = [], bool $includeCapacity = false): array
{
    // dynamix/default.cfg supplies these defaults. Inherit each SSD threshold
    // separately when the corresponding override is unset in Disk Settings.
    $hdd = [deviceLimit($display['hot'] ?? null, 45), deviceLimit($display['max'] ?? null, 55)];
    $ssd = [
        deviceLimit($display['hotssd'] ?? 60, $hdd[0]),
        deviceLimit($display['maxssd'] ?? 70, $hdd[1]),
    ];
    $drives = [];
    $solid = [];
    if ($includeCapacity) $capacity = capacityPolicy($display);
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
                deviceLimit($disk['hotTemp'] ?? null, $base[0]),
                deviceLimit($disk['maxTemp'] ?? null, $base[1]),
            ];
            // Never cache free bytes here. Main and Dashboard replace their
            // live measurements without refreshing this page-level policy.
            if ($includeCapacity) $capacity['drives'][$name] = [
                deviceLimit($disk['warning'] ?? null, $capacity['warning'], 100),
                deviceLimit($disk['critical'] ?? null, $capacity['critical'], 100),
            ];
        }
    }
    return [
        'unit' => ($display['unit'] ?? '') === 'F' ? 'F' : 'C',
        'top' => deviceLimit($display['top'] ?? null, 120),
        'hdd' => $hdd, 'ssd' => $ssd, 'drives' => $drives, 'solid' => $solid,
        'cpu' => [TEMP_DEFAULTS['cpuWarn'], TEMP_DEFAULTS['cpuCrit']],
        'board' => [TEMP_DEFAULTS['boardWarn'], TEMP_DEFAULTS['boardCrit']],
        'gpu' => [TEMP_DEFAULTS['gpuWarn'], TEMP_DEFAULTS['gpuCrit']],
        ...($includeCapacity ? ['capacity'=>$capacity] : []),
    ];
}

const TEMPERATURES_READY = true;
