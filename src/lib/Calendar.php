<?php
declare(strict_types=1);

namespace CrimsonCore;

require_once __DIR__ . '/CalendarIndex.php';

function holidayCalendar(string $code): array
{
    static $cache = [];
    if (!isset(HOLIDAY_REGIONS[$code])) return [];
    if (!isset($cache[$code])) {
        // A parseable but incomplete event must never escape into the page hook
        // or login job. Check the compiled single-line document once per request.
        $text = rtrim((string) @file_get_contents(dirname(__DIR__)."/calendars/$code.json"), "\r\n");
        $cache[$code] = defined(__NAMESPACE__ . '\\HOLIDAY_DIGESTS') && hash('sha256', $text) === (HOLIDAY_DIGESTS[$code] ?? null)
            ? json_decode($text, true) : [];
    }
    return $cache[$code];
}

// Old documents contain comma-separated event IDs. Only the editor upgrades
// them on an explicit edit, so boot, recovery and preview never rewrite flash.
function holidayPreferences(string $raw, string $code): array
{
    return str_starts_with($raw, '{') ? (json_decode($raw, true)[$code] ?? []) : ['off'=>$raw];
}

// The initial document needs only the active area's rules. Keep the full list
// of divisions and editor metadata out of Docker, VM and Dashboard responses.
function activeCalendar(string $code, string $raw): array
{
    $data = holidayCalendar($code);
    if (!$data) return [];
    $area = holidayPreferences($raw, $code)['area'] ?? '';
    $events = [];
    foreach ($data['events'] as $event) {
        if (isset($event['areas']) && !in_array($area, $event['areas'], true)) continue;
        unset($event['areas']);
        $events[] = $event;
    }
    return ['region'=>$code,'events'=>$events,'partial'=>true];
}

function validHolidayPreferences(string $raw): bool
{
    if (!str_starts_with($raw, '{')) return validList($raw, HOLIDAY_LABELS);
    if (strlen($raw) > 16384 || !is_object($prefs = json_decode($raw, false, 4))) return false;
    foreach ($prefs as $code=>$row) {
        if (!isset(HOLIDAY_REGIONS[$code]) || !is_object($row)) return false;
        foreach ($row as $key=>$value) {
            if (!is_string($value)) return false;
            if ($key === 'area' && ($value === '' || in_array($value, explode(',', HOLIDAY_AREAS[$code] ?? ''), true))) continue;
            if ($key === 'mode' && in_array($value, ['actual','observed','both'], true)) continue;
            if ($key === 'span' && in_array($value, ['first','full'], true)) continue;
            if ($key === 'groups' && validList($value, array_flip(['national','regional','international','cultural','family','seasonal','memorial']))) continue;
            if (!in_array($key, ['off','on'], true) || !validList($value, array_flip(explode(',', HOLIDAY_EVENTS[$code])))) return false;
        }
        if (!empty($row->on) && !empty($row->off) && array_intersect(explode(',', $row->on), explode(',', $row->off))) {
            return false;
        }
    }
    return true;
}

function holidayDate(int|string|array $rule, int $year): int
{
    if (is_array($rule)) return $rule[$year-2024] ?? 0;
    if (is_int($rule)) return $rule;
    if ($rule === 'easter') {
        // Western Gregorian Easter (Meeus/Jones/Butcher).
        $a = $year % 19;
        $b = intdiv($year, 100);
        $c = $year % 100;
        $g = intdiv($b - intdiv($b + 8, 25) + 1, 3);
        $h = (19*$a + $b - intdiv($b, 4) - $g + 15) % 30;
        $l = (32 + 2*($b % 4) + 2*intdiv($c, 4) - $h - $c % 4) % 7;
        $e = $h + $l - 7*intdiv($a + 11*$h + 22*$l, 451) + 114;
        return intdiv($e, 31)*100 + $e%31 + 1;
    }
    // month:weekday:occurrence. Zero means the last such weekday.
    [$m,$w,$n] = array_map('intval', explode(':', $rule));
    $first = new \DateTimeImmutable("$year-$m-01", new \DateTimeZone('UTC'));
    $day = 1 + ($w + 7 - (int)$first->format('w'))%7;
    return $m*100 + $day + 7*($n ? $n-1 : intdiv((int)$first->format('t') - $day, 7));
}

// Observed entries are MMDD, or YYYYMMDD when the substitute falls in
// another calendar year. A zero means there is no verified substitute.
function holidayDates(array $event, int $year, array $prefs): array
{
    $actual = holidayDate($event['date'], $year);
    $mode = $prefs['mode'] ?? 'actual';
    $sub = $mode !== 'actual' ? ($event['observed'][$year-2024] ?? 0) : 0;
    $dates = [];
    if ($actual && (!$sub || $mode !== 'observed')) {
        $dates[] = $actual;
        if (isset($event['days']) && ($prefs['span'] ?? '') !== 'first') {
            $start = new \DateTimeImmutable(sprintf('%04d-%02d-%02d', $year, intdiv($actual,100), $actual%100) . ' 12:00', new \DateTimeZone('UTC'));
            for ($i=1; $i<$event['days']; $i++) {
                $next = $start->modify("+$i days");
                if ((int)$next->format('Y') === $year) $dates[] = (int)$next->format('md');
            }
        }
    }
    if ($mode !== 'actual' && isset($event['observed'])) {
        if ($sub > 0 && $sub <= 1231) $dates[] = $sub;
        foreach ([$year-1,$year+1] as $other) {
            $adjacent = $event['observed'][$other-2024] ?? 0;
            if (intdiv($adjacent,10000) === $year) $dates[] = $adjacent % 10000;
        }
    }
    sort($dates);
    return array_values(array_unique($dates));
}

function loginHoliday(\DateTimeImmutable $date, array $settings = []): ?string
{
    $region = $settings['region'] ?? 'us';
    $prefs = holidayPreferences($settings['holidaySkip'] ?? '', $region);
    $skip = explode(',', $prefs['off'] ?? '');
    $include = explode(',', $prefs['on'] ?? '');
    $groups = explode(',', $prefs['groups'] ?? 'international');
    $year = (int)$date->format('Y');
    $day = (int)$date->format('md');
    $hits = [];
    $best = null;
    $rank = -1;
    foreach (holidayCalendar($region)['events'] ?? [] as $event) {
        if (isset($event['areas']) && !in_array($prefs['area'] ?? '', $event['areas'], true)) continue;
        if (in_array($event['id'], $skip, true)) continue;
        if (in_array($event['category'], $groups, true) && !in_array($event['id'], $include, true)) continue;
        if (!in_array($day, holidayDates($event,$year,$prefs), true)) continue;
        $hits[$event['id']] = true;
        $priority = match ($event['category']) {
            'regional'=>4, 'national'=>3, 'international'=>0, default=>1
        };
        if ($priority === 1 && in_array($event['id'], ['newyear','christmas'], true)) $priority = 2;
        if ($priority > $rank) {
            $best = $event['art'];
            $rank = $priority;
        }
    }
    if (isset($hits['juneteenth'], $hits['fathers'])) return 'joint';
    return $best;
}
