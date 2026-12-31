"""Refresh the optional regional illustrations. Requires holidays==0.111 at generation only.

Use published public observances from https://github.com/vacanza/holidays/tree/v0.111
with a small allowlist per country. This is a design calendar, not a payroll calendar.
See also https://www.gov.uk/bank-holidays and the provincial anniversary table at
https://www.employment.govt.nz/leave-and-holidays/public-holidays/public-holidays-and-anniversary-dates

Upstream python-holidays license (MIT)
Copyright (c) Vacanza Team and individual contributors (see CONTRIBUTORS file)
Copyright (c) dr-prodigy <dr.prodigy.github@gmail.com>, 2017-2023
Copyright (c) ryanss <ryanssdev@icloud.com>, 2014-2017

All rights reserved.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
"""
from collections import defaultdict
from datetime import date
import json
from pathlib import Path
import sys

import holidays

OUTPUT = Path(__file__).resolve().parents[1] / 'calendars/subdivisions'
YEARS = range(2024, 2051)
NZ = 'AUK CAN CIT HKB MBH NSN OTA STL TKI WGN WTC SCN'.split()

# Dates of statehood from the Congressional Research Service, R47747, table 1.
# https://www.everycrsreport.com/files/2026-01-06_R47747_3953c5c92f2090c240242b5d4ddff8c6863ca1cd.html
STATEHOOD = {
    'DE':1207, 'PA':1212, 'NJ':1218, 'GA':102, 'CT':109, 'MA':206, 'MD':428,
    'SC':523, 'NH':621, 'VA':625, 'NY':726, 'NC':1121, 'RI':529, 'VT':304, 'KY':601,
    'TN':601, 'OH':301, 'LA':430, 'IN':1211, 'MS':1210, 'IL':1203, 'AL':1214,
    'ME':315, 'MO':810, 'AR':615, 'MI':126, 'FL':303, 'TX':1229, 'IA':1228,
    'WI':529, 'CA':909, 'MN':511, 'OR':214, 'KS':129, 'WV':620, 'NV':1031,
    'NE':301, 'CO':801, 'ND':1102, 'SD':1102, 'MT':1108, 'WA':1111, 'ID':703,
    'WY':710, 'UT':104, 'OK':1116, 'NM':106, 'AZ':214, 'AK':103, 'HI':821,
}

# https://www.bankbazaar.com/indian-holidays/indian-states-formation-days.html
# https://nyks.nic.in/schemes/NIC/letters/letter31ctober%202019.pdf (Delhi, page 6)
FOUNDATION = {'AP':1101,'BR':322,'CG':1101,'DL':1101,'ML':121,'MN':121,'NL':1201,
              'OD':401,'TS':602}

# Exact upstream names. Exclude duplicate national observances, elections, special
# closures and estimated dates. Order favors locally distinctive events.
FEATURES = {
    'US': "Alaska Day|Seward's Day|Kamehameha Day|Prince Jonah Kuhio Kalanianaole Day|"
          "Mardi Gras|Emancipation Day|Diwali|Patriots' Day|Casimir Pulaski Day|"
          "Frances Xavier Cabrini Day|American Indian Heritage Day|Truman Day|Arbor Day|"
          "Nevada Day|Family Day|Victory Day|Texas Independence Day|San Jacinto Day|"
          "Pioneer Day|Bennington Battle Day|Town Meeting Day|Native American Heritage Day|"
          "Susan B. Anthony Day|Lincoln's Birthday|Good Friday|Day After Thanksgiving",
    'CA': "British Columbia Day|Louis Riel Day|New Brunswick Day|Memorial Day|Heritage Day|"
          "Civic Holiday|Nunavut Day|Islander Day|National Patriots' Day|Saint John the Baptist Day|"
          "Saskatchewan Day|Discovery Day|Family Day|National Day for Truth and Reconciliation",
    'AU': "Canberra Day|Reconciliation Day|Picnic Day|Adelaide Cup Day|Proclamation Day|"
          "Eight Hours Day|Melbourne Cup Day|Western Australia Day|King's Birthday|Labor Day|May Day",
    'GB': "Saint Andrew's Day|New Year Holiday|Battle of the Boyne|Summer Bank Holiday|"
          "Late Summer Bank Holiday|Easter Monday",
    'DE': "Women's Day|World Children's Day|Repentance and Prayer Day|Reformation Day|"
          "Epiphany|Corpus Christi|All Saints' Day|Assumption Day|Pentecost",
    'CH': "Genevan Fast|Restoration Day|Battle of Naefels Victory Day|Independence Day|"
          "Republic Day|Saint Nicholas of Flüe|Prayer Monday|Saint Berchtold's Day|"
          "Saint Joseph's Day|Saints Peter and Paul|Epiphany|Immaculate Conception|"
          "All Saints' Day|Assumption Day|Saint Stephen's Day|Corpus Christi|Labor Day|"
          "Good Friday|Easter Monday|Pentecost Monday",
    'ES': "Andalusia Day|Saint George's Day|Asturias Day|Cantabria Institutions Day|"
          "Our Lady of Bien Aparecida|Ceuta Day|Castile and León Day|Castilla-La Mancha Day|"
          "Day of the Canary Islands|National Day of Catalonia|Extremadura Day|Galician Literature Day|"
          "Galician National Day|Day of the Balearic Islands|Murcia Day|Madrid Day|Melilla Day|"
          "Saint Francis Xavier's Day|La Rioja Day|Valencian Community Day|Saint James' Day|"
          "Saint John the Baptist|Saint Joseph's Day|Easter Monday|Maundy Thursday",
    'NZ': '',
    'IN': "Karnataka Rajyotsava|Maharashtra Day|Sikkim State Day|Assam Day|Himachal Day|Haryana Day|"
          "Goa Liberation Day|Puducherry Liberation Day|Statehood Day|Bengali New Year|"
          "Tamil New Year|Gujarati New Year|Gudi Padwa|Ugadi|Bohag Bihu|Vishu|Nowruz|"
          "Pongal|Onam|Onam (Day 2)|Vaisakhi|Baisakhi|Harela|Karma Puja|Magh Bihu|"
          "Raksha Bandhan|Ganesh Chaturthi|Govardhan Puja|Cheti Chand|Chhath Puja|Guru Gobind Singh's Birthday",
}


def artwork(name):
    if name == 'Diwali':
        return 'diwali'
    specific = {'Mardi Gras':'mardigras', 'Arbor Day':'arborday', 'Family Day':'family',
                'Onam':'onam', 'Onam (Day 2)':'onam', "All Saints' Day":'saints'}
    if name in specific:
        return specific[name]
    if any(k in name for k in ('Memorial', 'Repentance', 'Reconciliation', 'Battle', 'Victory')):
        return 'remember'
    if any(k in name for k in ('Easter', 'Arbor', 'Friday', 'May Day', 'Nowruz', 'Family')):
        return 'spring'
    if any(k in name for k in ('Pongal', 'Onam', 'Bihu', 'Thanksgiving')):
        return 'harvest'
    if 'Summer' in name or 'Picnic' in name:
        return 'midsummer'
    if 'New Year' in name or 'Birthday' in name:
        return 'lights'
    return 'heritage'


def compact(dates):
    return dates[0] if len(set(dates)) == 1 else dates


def calendar(cc):
    regions = holidays.country_holidays(cc)
    codes = sorted(STATEHOOD.keys() | {'DC'}) if cc == 'US' else NZ if cc == 'NZ' else [
        code for code in regions.subdivisions if len(code) <= 3]
    areas, events = {}, []
    by_date = {}
    for code in codes:
        subdiv = 'South Canterbury' if code == 'SCN' else code
        # Telangana retains a two-letter legacy alias ahead of its full name.
        area = next((k for k,v in regions.subdivisions_aliases.items()
                     if v == subdiv and len(k) > 2), subdiv)
        areas[code] = area
        # Hindu date tables have a shorter published range. Do not extrapolate.
        args = dict(subdiv=subdiv, language='en_US', expand=False,
                    years=range(2024, 2036 if cc == 'IN' else 2051))
        actual = holidays.country_holidays(cc, observed=False, **args)
        observed = holidays.country_holidays(cc, observed=True, **args)
        dates, moved = defaultdict(dict), defaultdict(list)
        for day in sorted(actual):
            for name in actual.get_list(day):
                dates[name].setdefault(day.year, day)
        for day in sorted(observed):
            for name in observed.get_list(day):
                if name.endswith(' (observed)'):
                    moved[name.removesuffix(' (observed)')].append(day)
        names = [name for name in (dates if cc == 'NZ' else FEATURES[cc].split('|'))
                 if name in dates and (cc != 'NZ' or 'Anniversary Day' in name)]
        if cc == 'US' and code in STATEHOOD and len(names) < 2:
            name = f'{area} statehood anniversary'
            names.append(name)
            dates[name] = {y:date(y,*divmod(STATEHOOD[code],100)) for y in YEARS}
        if cc == 'IN' and code in FOUNDATION:
            name = f'{area} Foundation Day'
            names.append(name)
            dates[name] = {y:date(y,*divmod(FOUNDATION[code],100)) for y in YEARS}
        if not names:
            raise ValueError((cc, code, area))
        for name in names[:6]:
            raw, shifts = [], []
            for year in YEARS:
                day = dates[name].get(year)
                raw.append(day.month*100+day.day if day else 0)
                shift = next((d for d in moved[name] if day and abs((d-day).days) <= 7), None)
                shifts.append(int(shift.strftime('%Y%m%d' if shift.year != year else '%m%d')) if shift else 0)
            key = name, tuple(raw), tuple(shifts)
            if key not in by_date:
                # Include the first matching area for observances such as Labour Day
                # whose dates differ between areas of the same country.
                slug = ''.join(c for c in name.lower() if c.isascii() and c.isalnum())
                event = dict(id='r'+cc.lower()+code.lower()+slug, category='regional',
                             art=artwork(name), name=name, date=compact(raw), areas=[])
                if any(shifts):
                    event['observed'] = shifts
                by_date[key] = event
                events.append(event)
            by_date[key]['areas'].append(code)
    return dict(areas=areas, events=events)


if __name__ == '__main__':
    if holidays.__version__ != '0.111':
        raise SystemExit('Install holidays==0.111 to refresh subdivision sources.')
    OUTPUT.mkdir(exist_ok=True)
    for country in FEATURES:
        rows = calendar(country)
        target = OUTPUT / f'{country.lower()}.json'
        content = (json.dumps(rows, ensure_ascii=False, indent=2)+'\n').encode()
        if '--check' in sys.argv:
            if target.read_bytes() != content:
                raise SystemExit(f'Stale {target}')
        else:
            target.write_bytes(content)
        print(country, len(rows['areas']), 'areas', len(rows['events']), 'events')
