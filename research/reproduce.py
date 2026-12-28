"""Recompute the numerical study and all four offline viewers, without internet access."""
from pathlib import Path
import hashlib
import subprocess
import sys

ROOT=Path(__file__).resolve().parent


def run():
    if not __debug__:
        raise RuntimeError('Validation requires assertions. Run without -O.')
    for file in ('inputs','protocol','restart_inputs','restart_protocol','order_protocol','block_protocol',
                 'evidence_inputs','evidence_protocol','evidence_extension','picture_control','day_control',
                 'day_witnesses','crescent_control','transfer_days','correction_control','dawn_control',
                 'origin_control','origin_followup','issuer_control','month_control','route_inputs',
                 'coba_control','clock_control','date_control','role_inputs','role_protocol',
                 'copan_inputs','copan_protocol','copan_transfer','endpoint_protocol','endpoint_inputs',
                 'copan503_protocol','lunar_transfer_protocol','lunar_transfer_inputs','capacity_protocol',
                 'five_inputs','five_protocol','five_witnesses','five_clocks','five_madrid',
                 'five_family','five_controls','five_fold','five_bbw','five_gaps','five_continuity',
                 'five_catalog','five_catalog_inputs','five_transfer','five_926','five_520',
                 'five_stelae','five_absolute','five_755','five_monuments','five_adjacent','five_periods','five_stress','five_glyphs',
                 'sixty_five_design','station65_inputs'):
        for line in (ROOT/(file+'.sha256')).read_text().splitlines():
            digest,path=line.split()
            if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
                raise ValueError('Input changed: '+path)
    for program in ('pilot','transfer','adjust_budget','adjust_registers','adjust_inscriptions',
                    'adjust_cycles','adjust_transfer','adjust_mechanisms','verify','restarts','orders','diagnostics','block_control',
                    'verify_restarts','build_viewer','independent_sky','calendar_evidence',
                    'phase_evidence','order_evidence','picture_evidence','rotation_bound',
                    'bessel_bounds','sky_checks','evidence_limits','picture_followup','day_evidence',
                    'day_offsets','day_witnesses','crescent_evidence','calendar_transfer',
                    'calendar_corrections','calendar_enumeration','origin_evidence','issuer_evidence',
                    'month_models','coba_control','coba_transfer','route_residues','clock_control',
                    'date_control','verify_controls','verify_evidence','build_evidence',
                    'role_evidence','role_design','role_models','role_joint','role_resolution',
                    'role_crosscheck','role_dates','role_bands','role_pairs','role_index',
                    'role_capacity','verify_capacity',
                    'check_d53','verify_roles','role_copan','copan_transfer','copan_variants',
                    'copan_endpoints','copan_503','lunar_transfer','verify_copan','build_stations',
                    'five_layouts','five_retention','five_schedules','five_calendar','five_pairs',
                    'five_xultun','five_madrid','five_bricker','five_family','five_structure',
                    'five_controls','five_transfer','five_fold','five_bbw','five_gaps','five_continuity',
                    'five_lunar_case','five_catalog','five_returns','five_lunar_dates','five_civil','five_926',
                    'five_520','five_stelae','five_absolute','five_755','five_adjacent','five_periods','five_stress','five_glyphs',
                    'check_monuments','check_periods',
                    'check_five','check_five_extension','verify_five','build_five'):
        print('Running',program+'.py',flush=True)
        subprocess.run([sys.executable,'-B',str(ROOT/(program+'.py'))],cwd=ROOT,check=True)
    print('All checks passed. Open five.html, stations.html, evidence.html or explore.html.')


if __name__=='__main__':
    run()
