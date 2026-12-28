"""Independent JPL geometry at NASA witnesses and on a sampled geographic grid."""
from math import degrees
from role_evidence import OUT, r, sky, save, targets


def at(track, label, lat, lon, dt):
    sky.SITES[label] = (lat, lon)
    return sky.Observer(track, label, dt)


def run():
    rows, sampled = [], []
    tracks = sky.tracks()
    for i, w in enumerate(sky.rows('sweep_events', OUT)):
        if w['status'] != 'yes':
            continue
        k = int(w['k'])
        t0, hour = sky.ELEMENTS[k][:2]
        base = round(t0+.5-hour/24)-.5+hour/24
        assert abs(base-t0)*24 < .65
        h = (base-tracks[k].t0)*24 + float(w['tt_offset'])
        lat = float(w['latitude'])
        v = float(w['effective_delta'])
        dt = sky.clocks(k)['S5']
        delta = min(dt+300,max(dt-300,v))
        lon = -90-degrees((v-delta)/13713.44)
        assert -94.00001 <= lon <= -85.99999
        disk = at(tracks[k], f'witness_{i}', lat, lon, delta).disk(h)
        passed = disk.area > float(w['threshold']) and disk.altitude >= 0
        rows.append((k, w['eclipse_tt'], w['threshold'], lat, round(lon,6), round(delta,4),
                     w['area'], round(disk.area,8), w['altitude'], round(disk.altitude,6), int(passed)))
    save('check_witnesses', 'k eclipse_tt threshold latitude longitude delta_t '
         'nasa_area jpl_area nasa_altitude jpl_altitude over_threshold', rows)
    points = [(a, b, dt) for a in range(14,22) for b in range(-94,-85,2)
              for dt in ([0,300] if b == -94 else [0,-300] if b == -86 else [0])]
    assert len(points) == 56
    for k in sorted(targets(r.MAIN)['world']):
        tr = tracks[k]
        dt = sky.clocks(k)['S5']
        grid = sky.scan(tr)[2]
        top = (0., '', '', '', '')
        for i, (a, b, shift) in enumerate(points):
            obs = at(tr, f'grid_{i}', a, b, dt+shift)
            contacts = sky.interval(obs, grid)
            if contacts:
                view = sky.limits(obs, contacts, 0)
                if view:
                    peak = obs.disk(view[1])
                    if peak.area > top[0]:
                        top = (peak.area, a, b, shift, round(peak.altitude, 6))
        sampled.append((k, r.ECLIPSES[k], round(top[0], 8), *top[1:]))
    save('check_grid', 'k eclipse_tt largest_area latitude longitude s5_shift sun_altitude', sampled)
    print(len(rows),'NASA witnesses tested independently,',len(sampled),'JPL sweeps on 56 settings.')


if __name__ == '__main__':
    run()
