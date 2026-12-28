"""Optional extraction of the NASA lunar catalog. Normal reruns use the bundled CSV."""
import csv
import re
from prepare import CACHE, DATA, check, fetch
from prepare_restarts import MONTHS, jdn

FOLDER = DATA / 'roles'


def coordinate(value):
    return int(value[:-1]) * (-1 if value[-1] in 'SW' else 1)


def parse(html):
    for line in html.splitlines():
        if 'target=GLOBE>' not in line:
            continue
        fields = re.sub('<[^>]+>', '', line).split()
        assert len(fields) == 18 and fields[8][0] in 'NPT'
        n, yr, month, day, tt, dt, k, saros, kind = fields[:9]
        date = f'{yr}-{MONTHS.index(month)+1:02d}-{int(day):02d}'
        yield int(k), date, n, tt, dt, kind, fields[12], coordinate(fields[16]), coordinate(fields[17])


def run():
    (CACHE / 'roles').mkdir(parents=True, exist_ok=True)
    records = []
    with (FOLDER / 'lunar_catalogs.csv').open() as f:
        for y, url, expected in list(csv.reader(f))[1:]:
            raw = check(fetch(url, f'roles/LE{int(y):04d}.html'), expected)
            records.extend(parse(raw.decode('latin-1')))
    assert [int(row[2]) for row in records] == list(range(5542, 9422))
    with (DATA / 'restarts/new_moons.csv').open() as f:
        dates = {int(k): jdn(date) for k, date, _ in list(csv.reader(f))[1:]}
    for k, date, *_ in records:
        assert 12 <= jdn(date) - dates[k] <= 17
    with (FOLDER / 'lunar.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow('k date_tt number time_tt delta_t type umbral_magnitude zenith_lat zenith_lon'.split())
        writer.writerows(records)
    print(f'{len(records)} full-moon eclipses follow their indexed new moons by 12–17 civil dates.')


if __name__ == '__main__':
    run()
