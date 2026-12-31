"""Maintain the checked-in country calendars with holidays==0.111 (build time only).

The calendar compiler and installed plugin have no third-party dependency.
Run this script with --check to compare the curated country files to their sources.
National date tables and English source labels come from
https://github.com/vacanza/holidays/tree/v0.111/holidays/countries
Additional cultural sources appear alongside their definitions.
"""
import argparse
from datetime import date, timedelta
import json
from pathlib import Path

import holidays

OUTPUT = Path(__file__).resolve().parents[1] / 'calendars' / 'countries'
YEARS = range(2024, 2051)
NAMES = {
    'us': 'United States', 'ca': 'Canada', 'au': 'Australia', 'gb': 'United Kingdom',
    'ie': 'Ireland', 'de': 'Germany', 'fr': 'France', 'nl': 'Netherlands',
    'be': 'Belgium', 'ch': 'Switzerland', 'at': 'Austria', 'es': 'Spain',
    'pt': 'Portugal', 'it': 'Italy', 'pl': 'Poland', 'se': 'Sweden', 'no': 'Norway',
    'dk': 'Denmark', 'fi': 'Finland', 'mx': 'Mexico', 'nz': 'New Zealand',
    'jp': 'Japan', 'kr': 'South Korea', 'cn': 'China', 'tw': 'Taiwan', 'sg': 'Singapore',
    'in': 'India', 'ph': 'Philippines', 'br': 'Brazil', 'ar': 'Argentina',
    'za': 'South Africa', 'international': 'International',
}
EXTRA_CATEGORIES = {'ca': 'government', 'br': 'optional', 'nl': 'unofficial',
                    'dk': 'optional', 'se': 'de_facto'}
CORE = {
    'us': {'juneteenth': 'Juneteenth National Independence Day', 'fourth': 'Independence Day',
           'veterans': 'Veterans Day'},
    'ca': {'canada': 'Canada Day'},
    'au': {'australia': 'Australia Day'},
    'ie': {'patrick': "Saint Patrick's Day"},
}

# Event ID, exact reference name or fixed cultural date, display name,
# illustrated scene, category and optional number of consecutive days.
BOXING = ('boxing', 'Boxing Day', 'Boxing Day', 'boxing', 'seasonal')
ANZAC = ('anzac', 'ANZAC Day', 'Anzac Day', 'anzac', 'memorial')
MIDSUMMER = ('midsummer', 'Midsummer Eve', 'Midsummer', 'midsummer', 'seasonal', 2)
MOON = ('midautumn', 'Mid-Autumn Festival', 'Mid-Autumn Festival', 'midautumn', 'cultural')
DRAGON = ('dragonboat', 'Dragon Boat Festival', 'Dragon Boat Festival', 'dragonboat', 'cultural')
EVENTS = {
    'ca': [('remembrance', 'Remembrance Day', 'Remembrance Day', 'remember', 'memorial'),
           ('victoria', 'Victoria Day', 'Victoria Day', 'heritage', 'national'), BOXING],
    'au': [ANZAC, BOXING],
    'gb': [BOXING, ('mayday', 'May Day', 'May Day', 'spring', 'seasonal'),
           # https://www.visitbritain.com/en/things-to-do/halloween-and-bonfire-night-britain
           ('bonfire', 1105, 'Bonfire Night', 'bonfire', 'cultural')],
    'ie': [('brigid', "Saint Brigid's Day", 'St. Brigid’s Day', 'spring', 'cultural'),
           ('stephen', "Saint Stephen's Day", 'St. Stephen’s Day', 'winter', 'cultural')],
    'de': [('unity', 'German Unity Day', 'German Unity Day', 'heritage', 'national'),
           # https://www.oktoberfest.de/informationen/service-fuer-besucher/faq-fragen-antworten-fuer-besucher
           ('oktoberfest', 'oktoberfest', 'Oktoberfest opening', 'oktoberfest', 'cultural')],
    'fr': [('bastille', 'National Day', 'Bastille Day', 'bastille', 'national'),
           ('armistice', 'Armistice Day', 'Armistice Day', 'remember', 'memorial')],
    'nl': [('kingsday', "King's Day", 'King’s Day', 'kingsday', 'national'),
           ('sinterklaas', "Saint Nicholas' Eve", 'Sinterklaas Eve', 'lights', 'cultural'),
           ('mothers', "Mother's Day", 'Mother’s Day', 'mothers', 'family'),
           ('fathers', "Father's Day", 'Father’s Day', 'fathers', 'family')],
    'be': [('belgium', 'National Day', 'Belgian National Day', 'festive', 'national'),
           ('armistice', 'Armistice Day', 'Armistice Day', 'remember', 'memorial')],
    'ch': [('swiss', 'National Day', 'Swiss National Day', 'heritage', 'national')],
    'at': [('austria', 'National Day', 'Austrian National Day', 'heritage', 'national'),
           ('epiphany', 'Epiphany', 'Epiphany', 'epiphany', 'cultural')],
    'es': [('spain', 'National Day', 'National Day of Spain', 'festive', 'national'),
           ('threekings', 'Epiphany', 'Three Kings Day', 'epiphany', 'cultural')],
    'pt': [('portugal', 'Day of Portugal, Camões, and the Portuguese Communities', 'Portugal Day', 'heritage', 'national'),
           ('freedom', 'Freedom Day', 'Freedom Day', 'spring', 'national')],
    'it': [('republic', 'Republic Day', 'Republic Day', 'heritage', 'national'),
           ('ferragosto', 'Assumption Of Mary Day', 'Ferragosto', 'midsummer', 'cultural')],
    'pl': [('constitution', 'National Day of the Third of May', 'Constitution Day', 'heritage', 'national'),
           ('independence', 'National Independence Day', 'National Independence Day', 'festive', 'national')],
    'se': [('sweden', 'National Day', 'National Day of Sweden', 'heritage', 'national'), MIDSUMMER],
    'no': [('constitution', 'Constitution Day', 'Constitution Day', 'festive', 'national')],
    'dk': [('constitution', 'Constitution Day', 'Constitution Day', 'heritage', 'national')],
    'fi': [('independence', 'Independence Day', 'Independence Day', 'winter', 'national'), MIDSUMMER],
    'mx': [('independence', 'Independence Day', 'Mexican Independence Day', 'festive', 'national'),
           ('revolution', 'Revolution Day', 'Revolution Day', 'heritage', 'national'),
           # https://www.gob.mx/inafed/es/articulos/dia-de-muertos-tradicion-mexicana-que-trasciende-en-el-tiempo
           ('muertos', 1101, 'Día de los Muertos', 'muertos', 'cultural', 2)],
    'nz': [('waitangi', 'Waitangi Day', 'Waitangi Day', 'heritage', 'national'), ANZAC,
           ('matariki', 'Matariki', 'Matariki', 'matariki', 'cultural'), BOXING],
    'jp': [('showa', 'Showa Day', 'Golden Week · Shōwa Day', 'goldenweek', 'national'),
           ('goldenweek', 'Constitution Day', 'Golden Week · May holidays', 'goldenweek', 'national', 3),
           # https://www.japan.travel/en/spot/423/
           ('tanabata', 707, 'Tanabata', 'tanabata', 'cultural')],
    'kr': [('seollal', 'The day preceding Korean New Year', 'Seollal', 'seollal', 'cultural', 3),
           ('chuseok', 'The day preceding Chuseok', 'Chuseok', 'chuseok', 'cultural', 3),
           ('hangul', 'Hangul Day', 'Hangul Day', 'heritage', 'national')],
    'cn': [('lunar', 'Chinese New Year (Spring Festival)', 'Lunar New Year', 'lunar', 'cultural', 3),
           MOON, DRAGON, ('china', 'National Day', 'National Day', 'festive', 'national', 3)],
    'tw': [('lunar', 'Chinese New Year', 'Lunar New Year', 'lunar', 'cultural', 3), MOON, DRAGON,
           # https://eng.taiwan.net.tw/m1.aspx?sNo=0002020
           ('lanternfestival', 'lanternfestival', 'Lantern Festival', 'lanterns', 'cultural'),
           ('taiwan', 'National Day', 'National Day', 'heritage', 'national')],
    'sg': [('singapore', 'National Day', 'National Day', 'festive', 'national'),
           ('diwali', 'Diwali', 'Deepavali', 'diwali', 'cultural'),
           ('lunar', 'Chinese New Year', 'Lunar New Year', 'lunar', 'cultural', 2)],
    'in': [('diwali', 'Diwali', 'Diwali', 'diwali', 'cultural'),
           ('holi', 'Holi', 'Holi', 'holi', 'cultural'),
           ('republic', 126, 'Republic Day', 'heritage', 'national'),
           ('independence', 815, 'Independence Day', 'festive', 'national')],
    'ph': [('independence', 'Independence Day', 'Independence Day', 'festive', 'national'),
           ('heroes', 'National Heroes Day', 'National Heroes Day', 'remember', 'memorial'),
           ('saints', "All Saints' Day", 'All Saints’ Day', 'saints', 'cultural')],
    'br': [('carnival', 'Carnival', 'Carnival', 'carnival', 'cultural', 2),
           ('independence', 'Independence Day', 'Independence Day', 'festive', 'national')],
    'ar': [('revolution', 'May Revolution Day', 'May Revolution Day', 'heritage', 'national'),
           ('independence', 'Independence Day', 'Independence Day', 'festive', 'national'),
           ('carnival', 'Carnival Monday', 'Carnival', 'carnival', 'cultural', 2)],
    'za': [('freedom', 'Freedom Day', 'Freedom Day', 'festive', 'national'),
           ('heritage', 'Heritage Day', 'Heritage Day', 'heritage', 'national'),
           ('family', 'Family Day', 'Family Day', 'family', 'family')],
}

def compact(values):
    return values[0] if len(set(values)) == 1 else values


def encode(day, year):
    return (0 if day.year == year else day.year * 10000) + day.month * 100 + day.day


def sources(code):
    # India's Hindu holiday tables have a shorter published range.
    kwargs = dict(years=range(2024, 2036) if code == 'in' else YEARS, language='en_US',
                  expand=False, categories=['public'] + ([EXTRA_CATEGORIES[code]] if code in EXTRA_CATEGORIES else []))
    actual, substitutes = {}, {}
    for observed in (False, True):
        calendar = holidays.country_holidays(code.upper(), observed=observed, **kwargs)
        for day in sorted(calendar):
            for label in calendar.get_list(day):
                if not observed:
                    actual.setdefault((day.year, label), day)
                elif code == 'nl' and label == "King's Day":
                    # The national celebration itself moves to Saturday.
                    actual[day.year, label] = day
                elif label.endswith(' (observed)') or label.startswith('Alternative holiday for '):
                    name = label.removesuffix(' (observed)').removeprefix('Alternative holiday for ')
                    substitutes.setdefault(name, []).append(day)
    if code == 'au':
        # The country calendar omits substitute days. Include only those
        # agreed by all six states and both mainland territories.
        states = [holidays.country_holidays('AU', subdiv=state, observed=True, **kwargs)
                  for state in ('ACT', 'NSW', 'NT', 'QLD', 'SA', 'TAS', 'VIC', 'WA')]
        for (year, label), day in actual.items():
            if label not in ("New Year's Day", 'Australia Day', 'Christmas Day'):
                continue
            for offset in (1, 2):
                shift = day + timedelta(days=offset)
                if all(any(name.removesuffix(' (observed)') == label for name in state.get_list(shift))
                       for state in states):
                    substitutes.setdefault(label, []).append(shift)
    return actual, substitutes


def occurrence(actual, year, label):
    if isinstance(label, int):
        return date(year, label // 100, label % 100)
    if label == 'oktoberfest':
        start = date(year, 9, 16)
        return start + timedelta(days=(5 - start.weekday()) % 7)
    if label == 'lanternfestival':
        first = actual.get((year, 'Chinese New Year'))
        return first + timedelta(days=14) if first else None
    return actual.get((year, label))


def country(code):
    result = {'name': NAMES[code], 'events': [], 'observed': {}}
    if code == 'international':
        return result
    actual, substitutes = sources(code)
    labels = {'newyear': "New Year's Day", 'christmas': 'Christmas Day', **CORE.get(code, {})}
    for key, label, name, art, category, *days in EVENTS.get(code, []):
        dates = [encode(day, year) if (day := occurrence(actual, year, label)) else 0 for year in YEARS]
        if not any(dates):
            raise ValueError((code, label))
        event = dict(id=key, name=name, date=compact(dates), art=art, category=category)
        if days:
            event['days'] = days[0]
        else:
            labels[key] = label
        result['events'].append(event)
    # Require an explicit association with the source holiday, including
    # Friday substitutes for Saturday New Year's Day in the preceding year.
    for key, label in labels.items():
        if label not in substitutes:
            continue
        shifts = []
        for year in YEARS:
            day = occurrence(actual, year, label)
            observed = next((d for d in substitutes[label] if day and 0 < abs((d-day).days) <= 6), None)
            shifts.append(encode(observed, year) if observed else 0)
        if any(shifts):
            result['observed'][key] = compact(shifts)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if holidays.__version__ != '0.111':
        raise SystemExit('Install holidays==0.111 to update the reference calendars.')
    if not args.check:
        OUTPUT.mkdir(parents=True, exist_ok=True)
    for code in NAMES:
        path = OUTPUT / (code + '.json')
        payload = json.dumps(country(code), ensure_ascii=False, indent=2) + '\n'
        if args.check:
            if path.read_text(encoding='utf-8') != payload:
                raise SystemExit(f'Outdated calendar {path}')
        else:
            path.write_bytes(payload.encode('utf-8'))


if __name__ == '__main__':
    main()
