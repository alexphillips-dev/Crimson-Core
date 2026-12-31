<?php
declare(strict_types=1);

namespace CrimsonCore;

// One real date per illustration, including opt-in groups and area rules.
function artworkDates(): array
{
    $utc = new \DateTimeZone('UTC');
    $result = [];
    foreach ([2026, 2027, 2033] as $year) {
        foreach (array_keys(HOLIDAY_REGIONS) as $region) {
            foreach (holidayCalendar($region)['events'] as $event) {
                $id = $event['art'];
                if (isset($result[$id]) && $id !== 'fathers') continue;
                $day = holidayDate($event['date'], $year);
                if (!$day) continue;
                $date = new \DateTimeImmutable(sprintf('%04d-%02d-%02d 12:00', $year, intdiv($day, 100), $day%100), $utc);
                $prefs = [];
                if (isset($event['areas'])) $prefs['area'] = $event['areas'][0];
                if ($event['category'] === 'international') $prefs['on'] = $event['id'];
                $skip = $prefs ? json_encode([$region=>$prefs], JSON_THROW_ON_ERROR) : '';
                $cfg = ['region'=>$region, 'holidaySkip'=>$skip, 'holidays'=>true] + DEFAULTS;
                $actual = loginHoliday($date, $cfg);
                if ($actual) $result[$actual] ??= [$cfg, $date];
            }
        }
    }
    return $result;
}
