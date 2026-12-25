<?php
declare(strict_types=1);

namespace CrimsonCore;

// Derived overlaps have no selector. Each constituent remains independently excludable.
const HOLIDAY_LABELS = [
    'newyear' => 'New Year’s Day',
    'king' => 'Martin Luther King Jr. Day',
    'valentine' => 'Valentine’s Day',
    'presidents' => 'Presidents’ Day',
    'patrick' => 'St. Patrick’s Day',
    'easter' => 'Easter',
    'mothers' => 'Mother’s Day',
    'memorial' => 'Memorial Day',
    'fathers' => 'Father’s Day',
    'juneteenth' => 'Juneteenth',
    'fourth' => 'Independence Day',
    'labor' => 'Labor Day',
    'october' => 'Indigenous Peoples’ Day',
    'halloween' => 'Halloween',
    'veterans' => 'Veterans Day',
    'thanksgiving' => 'Thanksgiving',
    'eve' => 'Christmas Eve',
    'christmas' => 'Christmas Day',
    'countdown' => 'New Year’s Eve',
    'canada' => 'Canada Day',
    'australia' => 'Australia Day',
];

function baseHoliday(\DateTimeImmutable $date): ?string
{
    [$year, $month, $day, $weekday] = array_map('intval', explode('-', $date->format('Y-n-j-w')));
    $week = intdiv($day - 1, 7) + 1;
    if ($weekday === 1) {
        if ($month === 5 && $day >= 25) return 'memorial';
        $monday = [13 => 'king', 23 => 'presidents', 91 => 'labor', 102 => 'october'][$month * 10 + $week] ?? null;
        if ($monday) return $monday;
    }
    if ($month === 11 && $weekday === 4 && $week === 4) return 'thanksgiving';
    if ($weekday === 0) {
        if ($month === 5 && $week === 2) return 'mothers';
        if ($month === 6 && $week === 3) return $day === 19 ? 'joint' : 'fathers';
        if ($month === 3 || $month === 4) {
            $a = $year % 19;
            $b = intdiv($year, 100);
            $c = $year % 100;
            $g = intdiv($b - intdiv($b + 8, 25) + 1, 3);
            $h = (19*$a + $b - intdiv($b, 4) - $g + 15) % 30;
            $l = (32 + 2*($b % 4) + 2*intdiv($c, 4) - $h - $c % 4) % 7;
            $easter = $h + $l - 7*intdiv($a + 11*$h + 22*$l, 451) + 114;
            if ($month === intdiv($easter, 31) && $day === $easter % 31 + 1) return 'easter';
        }
    }
    return [
        101 => 'newyear', 214 => 'valentine', 317 => 'patrick', 619 => 'juneteenth',
        704 => 'fourth', 1031 => 'halloween', 1111 => 'veterans', 1224 => 'eve',
        1225 => 'christmas', 1231 => 'countdown',
    ][$month * 100 + $day] ?? null;
}

// A curated calendar of illustrated dates. Match scripts/holidays.js.
function loginHoliday(\DateTimeImmutable $date, array $settings = []): ?string
{
    $region = $settings['region'] ?? 'us';
    $skip = explode(',', $settings['holidaySkip'] ?? '');
    $id = baseHoliday($date);
    if ($id === 'joint') {
        $dad = !in_array('fathers', $skip, true);
        $june = $region === 'us' && !in_array('juneteenth', $skip, true);
        $id = $dad ? ($june ? 'joint' : 'fathers') : ($june ? 'juneteenth' : null);
    }
    if ($region !== 'us') {
        $md = $date->format('m-d');
        $day = (int)$date->format('j');
        $weekday = (int)$date->format('w');
        $family = $id === 'mothers' || ($id === 'fathers' && $region === 'ca');
        if (!(($family && $region !== 'international') ||
              in_array($id, ['newyear','valentine','patrick','easter','halloween','eve','christmas','countdown'], true))) {
            if ($region === 'ca') {
                $id = match (true) {
                    $md === '07-01' => 'canada',
                    $id === 'labor' => 'labor',
                    $id === 'october' => 'thanksgiving',
                    default => null,
                };
            } elseif ($region === 'au') {
                $id = match (true) {
                    $md === '01-26' => 'australia',
                    $date->format('m') === '09' && $weekday === 0 && $day <= 7 => 'fathers',
                    default => null,
                };
            } else {
                $id = null;
            }
        }
    }
    return in_array($id, $skip, true) ? null : $id;
}
