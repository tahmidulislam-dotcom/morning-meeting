#!/usr/bin/env python3
"""Build data.json + data.js for the Morning Meeting SBU dashboard.

Reads Jawad's Google Sheets via hatch_gws_cli (must be run where Sheets
connector is available). Periods (Asia/Dhaka): Yesterday, Month-to-date
(1st of month .. yesterday), Overall (all rows).
"""
import subprocess, json, sys
from datetime import datetime, timedelta, date
from collections import defaultdict
from zoneinfo import ZoneInfo

CLI = '/opt/hatch/bin/hatch_gws_cli'
TODAY = datetime.now(ZoneInfo('Asia/Dhaka')).date()
YEST = TODAY - timedelta(days=1)
PERIODS = {
    'yesterday': (YEST, YEST),
    'mtd': (YEST.replace(day=1), YEST),
    'overall': (date(2000, 1, 1), date(2100, 1, 1)),
}

def fetch(sid, tab, rng):
    p = subprocess.run([CLI, 'sheets', 'spreadsheets', 'values', 'get', '--params',
                        json.dumps({'spreadsheetId': sid, 'range': f'{tab}!{rng}'})],
                       capture_output=True, text=True)
    try:
        return json.loads(p.stdout).get('values', [])
    except Exception:
        print(f'WARN fetch failed {sid} {tab} {rng}: {p.stdout[:200]}', file=sys.stderr)
        return []

def pct(s):
    if s is None or s == '':
        return None
    try:
        return float(str(s).strip().replace('%', '').replace(',', ''))
    except Exception:
        return None

def num(s):
    try:
        return float(str(s).replace(',', ''))
    except Exception:
        return 0.0

def avg(v):
    v = [x for x in v if x is not None]
    return round(sum(v) / len(v), 1) if v else None

def pdate(s):
    s = str(s or '').strip()[:10]
    for f in ('%Y-%m-%d', '%m/%d/%Y', '%d-%b-%Y', '%d/%m/%Y'):
        try:
            return datetime.strptime(s, f).date()
        except Exception:
            pass
    return None

def in_period(dt, period):
    if dt is None:
        return period == 'overall'  # undated rows only count in overall
    lo, hi = PERIODS[period]
    return lo <= dt <= hi

# ---------------- OEE (config mirrors ~/workspace/oee/compute_oee.py) ----------------
STD = {22:'Unavailable Order',23:'In-Process Setup',24:'Utility (Gas)',25:'Utility (Electricity)',26:'Raw Material Shortage',27:'Manpower Shortage',28:'QCO',29:'Warehouse Block',30:'Mechanical Breakdown',31:'Electrical Breakdown',32:'Others'}
AAFL_L = {22:'Unavailable Order',23:'In-Process Setup',24:'REB Shutdown',25:'Utility',26:'Raw Material Shortage',27:'Production Problems',28:'QCO',29:'Warehouse Block',30:'Mechanical Breakdown',31:'Electrical Breakdown',32:'Others'}
ARM_L = {22:'Unavailable Order',23:'In-Process Setup',24:'Utility (Gas)',25:'Utility (Electricity)',26:'Raw Material Shortage',27:'Logistic Capacity Shortage',28:'QCO',29:'Warehouse Block',30:'Mechanical Breakdown',31:'Electrical Breakdown',32:'Others'}
LOOM_L = {23:'Unavailable Order',24:'In-Process Setup',25:'Utility (Gas)',26:'Utility (Electricity)',27:'Raw Material Shortage',28:'Manpower Shortage',29:'QCO',30:'Warehouse Block',31:'Mechanical Breakdown',32:'Electrical Breakdown',33:'Others'}
FULL = ['A1:AS7000']
# (parent SBU, section label, sheet id, tab, ranges, reason labels, output col, NPT-min col, NPT% col, OEE col, unit)
J = [
 ('ACCL','ACCL VRM','1NzcGrUHk7N4FSVGpAp9ZQ_H7TbpmX92YTtaJSnMx8Hg','Production Report',FULL,STD,10,20,33,42,'MT'),
 ('AAFL','AAFL','1WePbvZMRCbLrESU5ED7ENaJF1XtoET-bBL2VCAyE5bo','Production Report',[f'A{s}:AS{s+4999}' for s in range(1,20001,5000)],AAFL_L,10,20,33,42,'MT'),
 ('AEL (Flour)','AEL (Flour)','1EUn0YYjbM5CsJL5-O2tQRF5s2C_VcHvqEoo0B_B6hw0','Production Report',FULL,STD,10,20,33,42,'MT'),
 ('AIL','AIL SMS','186Nt9r1_7-Ij3s5PmFA3rghdy8sxhUBqHn6g5L3tlTA','Production Report',['A1:AS9000'],STD,10,20,33,42,'MT'),
 ('APFIL','APFIL Tape Line','1Noxy7HFM-N98NUTjmWji3s364myGGBfQiOWToAtuRns','Production Report',FULL,STD,10,20,33,42,'KG'),
 ('APFIL','APFIL Loom Unit-1','1Q8gbAgtvxw9BaumOzPCwHpbZuzsW0tdNA_LlCpgP1jM','Production Report',[f'A{s}:AT{min(s+5999,60000)}' for s in range(1,60001,6000)],LOOM_L,11,21,34,43,'MTR'),
 ('APFIL','APFIL Loom Unit-2','1H5YOsacylfSGxHFGA-D9JD7LCnWSUsx4NtU-fjccZ7w','Production Report',[f'A{s}:AT{min(s+5999,30000)}' for s in range(1,30001,6000)],LOOM_L,11,21,34,43,'MTR'),
 ('HRML','HRML Hulling','1ElfWAADdrvszMVLN5A3Cw4IWnvrsheT_tf1kaGfwREU','Hulling Production Report',FULL,STD,10,20,33,42,'MT'),
 ('HRML','HRML Sorting','1ElfWAADdrvszMVLN5A3Cw4IWnvrsheT_tf1kaGfwREU','Sorting Production Report',FULL,STD,10,20,33,42,'MT'),
 ('FAL','FAL Hulling','1KjDYnm1D0B8D91BhhmZ8Sm1XuRU2gT20mpdwbBdkkDs','Hulling Production Report',FULL,STD,10,20,33,42,'MT'),
 ('FAL','FAL Sorting','1KjDYnm1D0B8D91BhhmZ8Sm1XuRU2gT20mpdwbBdkkDs','Sorting Production Report',FULL,STD,10,20,33,42,'MT'),
 ('ARMCL','ARMCL-01','165XfOCycOq_R1AOP2kWHlWvGA-dKmpnQ-g0ZycdAXWg','Production Report',['A1:AZ5400'],ARM_L,10,20,33,47,'CUM'),
 ('ARMCL','ARMCL-02','1MHlUzWMdTy22A8SCdQ949PcsOfNRcwpSwTuIVpZgFj0','Production Report',['A1:AZ5400'],ARM_L,10,20,33,47,'CUM'),
 ('ARMCL','ARMCL-03','114vyammIzySYVdyZVX_8ddCb5xwTinrW-FjBf0c6G7Y','Production Report',['A1:AZ3000'],ARM_L,10,20,33,46,'CUM'),
 ('ARMCL','ARMCL-04','1Rwoqv2-hpTntA8nWug1Zp7M7vNjQjo_F3q-Gw6z1Hi0','Production Report',['A1:AZ2900'],ARM_L,10,20,33,47,'CUM'),
 ('ARMCL','ARMCL-05 (CSI)','1UfPLphFBqvqoBt9wmGbaIislDDLOFsi0GHQQkHypX3A','Production Report',['A1:AZ1200'],ARM_L,10,20,33,47,'CUM'),
]

def header_delta(header, label, ei):
    """Column-shift guard from compute_oee.py (2026-12-15 Loom Unit-1 incident)."""
    if not header:
        return 0
    cells = [str(c).strip().lower() for c in header]
    if label.startswith('ARMCL'):
        hits = [i for i, c in enumerate(cells) if 'transport' in c and 'oee' in c]
    else:
        hits = [i for i, c in enumerate(cells) if c.replace(' ', '') == 'oee%']
    if len(hits) != 1:
        print(f'WARN {label}: OEE header hits={hits}, using fixed columns', file=sys.stderr)
        return 0
    delta = hits[0] - ei
    if delta:
        print(f'WARN {label}: OEE header shifted {delta:+d} columns', file=sys.stderr)
    return delta

def agg_oee(rows, oi, ui, ni, ei, labels, unit):
    oees, perfs, npts, unp, out, agg = [], [], [], 0.0, 0.0, defaultdict(float)
    for r in rows:
        g = lambda i: r[i] if len(r) > i else ''
        oees.append(pct(g(ei))); perfs.append(pct(g(ei - 2))); npts.append(pct(g(ni)))
        unp += num(g(ui)); out += num(g(oi))
        for idx, name in labels.items():
            v = num(g(idx))
            if v:
                agg[name] += v
    return {'entries': len(rows), 'oee': avg(oees), 'performance': avg(perfs),
            'npt_pct': avg(npts), 'npt_min': round(unp), 'production': round(out, 1),
            'unit': unit,
            'reasons': {k: round(v) for k, v in sorted(agg.items(), key=lambda x: -x[1]) if v >= 1}}

def build_oee():
    out = defaultdict(list)  # parent -> [section dicts]
    for parent, label, sid, tab, ranges, labels, oi, ui, ni, ei, unit in J:
        rows_all = []
        header = []
        for rng in ranges:
            rows = fetch(sid, tab, rng)
            if rng.startswith('A1:') and rows:
                header = rows[0]
            rows_all.extend(rows)
        delta = header_delta(header, label, ei)
        if delta:
            oi += delta; ui += delta; ni += delta; ei += delta
            labels = {k + delta: v for k, v in labels.items()}
        dated = []
        for r in rows_all:
            if len(r) < 2 or not r[1]:
                continue
            dt = pdate(r[1])
            if dt:
                dated.append((dt, r))
        section = {'name': label, 'periods': {}}
        for period in PERIODS:
            sel = [r for dt, r in dated if in_period(dt, period)]
            section['periods'][period] = agg_oee(sel, oi, ui, ni, ei, labels, unit)
        if parent == 'ACCL':
            # Split by Mill Name (col D): VRM-1 / VRM-2
            mills = sorted({str(r[3]).strip() for _, r in dated if len(r) > 3 and str(r[3]).strip()})
            section['subsections'] = []
            for mill in mills:
                sub = {'name': mill, 'periods': {}}
                for period in PERIODS:
                    sel = [r for dt, r in dated if in_period(dt, period) and len(r) > 3 and str(r[3]).strip() == mill]
                    sub['periods'][period] = agg_oee(sel, oi, ui, ni, ei, labels, unit)
                section['subsections'].append(sub)
        out[parent].append(section)
        print('OEE done', label, len(dated), file=sys.stderr)
    # ALEL: calculated from entry rows (sheet summary not used)
    sid = '1WduS-Bgeab_1YTWc3pZ0WAOMEN_oE4DFmRH4OVT8D_I'
    dated = []
    for tab in ['  IMM - OEE (Dec- 2026)', 'OEE']:
        for r in fetch(sid, tab, 'A1:Z6000'):
            if len(r) < 2 or not r[1]:
                continue
            dt = pdate(r[1])
            if dt:
                dated.append((dt, r))
    section = {'name': 'ALEL (Light)', 'periods': {}}
    for period in PERIODS:
        oees, perfs, down, oper, good, agg, n = [], [], 0.0, 0.0, 0.0, defaultdict(float), 0
        for dt, r in dated:
            if not in_period(dt, period):
                continue
            n += 1
            g = lambda i: r[i] if len(r) > i else ''
            o = pct(g(0))
            if o is not None:
                oees.append(o)
            pf = num(g(22))
            if pf:
                perfs.append(pf * 100 if pf <= 1.5 else pf)
            dm = num(g(14)); down += dm; oper += num(g(13)); good += num(g(19))
            if dm:
                agg[(str(g(16)).strip() or str(g(15)).strip() or 'Others').title()] += dm
        section['periods'][period] = {
            'entries': n, 'oee': avg(oees), 'performance': avg(perfs),
            'npt_pct': round(100 * down / (down + oper), 1) if down + oper else None,
            'npt_min': round(down), 'production': round(good, 1), 'unit': 'PCS',
            'reasons': {k: round(v) for k, v in sorted(agg.items(), key=lambda x: -x[1]) if v >= 1}}
    out['ALEL'].append(section)
    print('OEE done ALEL', len(dated), file=sys.stderr)
    return out

# ---------------- SBU name normalization ----------------
def norm_sbu(s):
    s = str(s or '').strip()
    m = {'AEL': 'AEL (Flour)', 'AEL(Flour)': 'AEL (Flour)', 'AEL (FLOUR)': 'AEL (Flour)',
         'M.Oil': 'AEL (Mustard Oil)', 'M.OIL': 'AEL (Mustard Oil)',
         'AEL(Mustard Oil)': 'AEL (Mustard Oil)', 'AEFML': 'AEL (Flour)'}
    if s in m:
        return m[s]
    if s.startswith('ARMCL'):
        return 'ARMCL'
    return s

def build_kaizen():
    sid = '11gMKDs-qZQ00pfBakLwE-bqUThD1SvXYflQZBI03M68'
    rows = fetch(sid, 'Master_Kaizen_Data', 'A1:Z3000')[1:]
    savings = {}
    for r in fetch(sid, 'Dashboard', 'A1:J15'):
        if len(r) > 6 and r[0] and r[0] not in ('Business Unit', 'All units'):
            savings[norm_sbu(r[0])] = num(r[6])
    out = {}
    bus = sorted({norm_sbu(r[0]) for r in rows if r and r[0]})
    for bu in bus:
        out[bu] = {'cost_savings_bdt': round(savings.get(bu, 0)), 'periods': {}}
        for period in PERIODS:
            sel = [r for r in rows if r and norm_sbu(r[0]) == bu
                   and in_period(pdate(r[11]) if len(r) > 11 else None, period)]
            st = [str(r[18]).strip().lower() if len(r) > 18 else '' for r in sel]
            out[bu]['periods'][period] = {
                'cards': len(sel),
                'completed': sum(1 for x in st if x == 'completed'),
                'rejected': sum(1 for x in st if x == 'rejected'),
                'ongoing': sum(1 for x in st if x not in ('completed', 'rejected', '')),
            }
    return out

def build_qcp():
    sid = '1JxS3kzh2kB9vprQWjOTs3LXIhqi3OHsyZMTVEeO5J8Q'
    rows = []
    for s in range(1, 15001, 5000):
        rows.extend(fetch(sid, 'combined', f'A{s}:O{s+4999}'))
    rows = [r for r in rows if len(r) > 11 and r[2] and r[2] != 'sbu']
    out = {}
    for bu in sorted({norm_sbu(r[2]) for r in rows}):
        out[bu] = {'periods': {}}
        for period in PERIODS:
            sel = [r for r in rows if norm_sbu(r[2]) == bu and in_period(pdate(r[1]), period)]
            pas = sum(1 for r in sel if str(r[11]).strip().lower() == 'pass')
            fail = sum(1 for r in sel if str(r[11]).strip().lower() == 'fail')
            out[bu]['periods'][period] = {
                'tests': len(sel), 'pass': pas, 'fail': fail,
                'pass_pct': round(100 * pas / (pas + fail), 1) if pas + fail else None,
                'dated': sum(1 for r in sel if pdate(r[1]))}
            # Section / machine breakdown (audit place for QCP)
            groups = {}
            for r in sel:
                sec = str(r[3]).strip() if len(r) > 3 else ''
                mac = str(r[4]).strip() if len(r) > 4 else ''
                key = (sec or '(no section)', mac or '(no machine)')
                g = groups.setdefault(key, {'section': key[0], 'machine': key[1],
                                            'tests': 0, 'pass': 0, 'fail': 0})
                g['tests'] += 1
                st = str(r[11]).strip().lower()
                if st == 'pass':
                    g['pass'] += 1
                elif st == 'fail':
                    g['fail'] += 1
            machines = sorted(groups.values(), key=lambda g: (-g['tests'], -g['fail']))
            for g in machines:
                g['pass_pct'] = (round(100 * g['pass'] / (g['pass'] + g['fail']), 1)
                                 if g['pass'] + g['fail'] else None)
            out[bu]['periods'][period]['machines'] = machines[:30]
            out[bu]['periods'][period]['machines_total'] = len(machines)
            # Top test parameters by fail count
            tgroups = {}
            for r in sel:
                name = str(r[7]).strip() if len(r) > 7 else ''
                g = tgroups.setdefault(name or '(no test name)',
                                       {'test': name or '(no test name)',
                                        'tests': 0, 'pass': 0, 'fail': 0})
                g['tests'] += 1
                st = str(r[11]).strip().lower()
                if st == 'pass':
                    g['pass'] += 1
                elif st == 'fail':
                    g['fail'] += 1
            tests = sorted(tgroups.values(), key=lambda g: (-g['fail'], -g['tests']))
            for g in tests:
                g['pass_pct'] = (round(100 * g['pass'] / (g['pass'] + g['fail']), 1)
                                 if g['pass'] + g['fail'] else None)
            out[bu]['periods'][period]['test_params'] = tests[:30]
            out[bu]['periods'][period]['test_params_total'] = len(tests)
    return out

def build_5s():
    sid = '1iANG3Q3bIavRfL6_Z6a43Ge72y1Ue1GP18PxZlHTr2o'
    rows = []
    for s in range(1, 9001, 3000):
        rows.extend(fetch(sid, 'Combined 5S', f'A{s}:E{s+2999}'))
    rows = [r for r in rows if len(r) > 2 and r[0] and r[0] != 'SBU' and pct(r[1]) is not None]
    out = {}
    for bu in sorted({norm_sbu(r[0]) for r in rows}):
        out[bu] = {'periods': {}}
        for period in PERIODS:
            sel = [r for r in rows if norm_sbu(r[0]) == bu and in_period(pdate(r[2]), period)]
            dates = [pdate(r[2]) for r in sel if pdate(r[2])]
            out[bu]['periods'][period] = {
                'audits': len(sel), 'avg_score': avg([pct(r[1]) for r in sel]),
                'last_audit': max(dates).isoformat() if dates else None}
            # Audit places: which places were audited
            groups = {}
            for r in sel:
                place = str(r[4]).strip() if len(r) > 4 else ''
                g = groups.setdefault(place or '(no audit place)',
                                      {'place': place or '(no audit place)',
                                       'audits': 0, 'scores': [], 'dates': []})
                g['audits'] += 1
                sc = pct(r[1])
                if sc is not None:
                    g['scores'].append(sc)
                dt = pdate(r[2])
                if dt:
                    g['dates'].append(dt)
            places = [{'place': g['place'], 'audits': g['audits'],
                       'avg_score': avg(g['scores']),
                       'last_audit': max(g['dates']).isoformat() if g['dates'] else None}
                      for g in groups.values()]
            places.sort(key=lambda g: (-g['audits'],
                                       -(g['avg_score'] if g['avg_score'] is not None else -1)))
            out[bu]['periods'][period]['places'] = places[:30]
            out[bu]['periods'][period]['places_total'] = len(places)
    return out

def build_std():
    sid = '1TvsGv1_54UGHxFU_0j9R9jP7_nm-45O5G6oY2An-TgY'
    tabs = ['ACCL','AIL','APFIL','MRML','FAL','AEFML','ALEL','M.Oil','AAFL',
            'ARMCL-01','ARMCL-02','ARMCL-03','ARMCL-04','ARMCL-05']
    grouped = defaultdict(list)
    for tab in tabs:
        for r in fetch(sid, tab, 'A1:L200')[1:]:
            if len(r) > 3 and str(r[3]).strip():
                grouped[norm_sbu(tab)].append(r)
    out = {}
    for bu, rows in grouped.items():
        out[bu] = {'periods': {}}
        for period in PERIODS:
            sel = [r for r in rows if in_period(pdate(r[2]) if len(r) > 2 else None, period)]
            dates = [pdate(r[2]) for r in sel if len(r) > 2 and pdate(r[2])]
            out[bu]['periods'][period] = {
                'topics': len(sel),
                'avg_score': avg([pct(r[9]) for r in sel if len(r) > 9]),
                'last_training': max(dates).isoformat() if dates else None}
    return out

AGENDA_SHEET_ID = '1k_-gWo_C8xjT1YYPPxrqnTalRUde9zlpVPzxnFnigAI'

def build_agenda():
    """Agenda entries from the Morning Meeting Dashboard sheet Agenda tab.
    Members get the agenda link by daily mail (except Friday) and write
    rows there; a Google Form can also feed the same tab, or its responses
    sheet can be linked in Config (row whose source mentions form/agenda).
    Chat submissions are entered into the Agenda tab by Jawad/kitkat."""
    rows = fetch(AGENDA_SHEET_ID, 'Agenda', 'A1:G2000')
    entries = []
    for r in rows[1:]:
        r = list(r) + [''] * (7 - len(r))
        if not any(str(c).strip() for c in r):
            continue
        entries.append({
            'meeting_date': str(r[0]).strip(), 'meeting_topic': str(r[1]).strip(),
            'member': str(r[2]).strip(), 'sbu': str(r[3]).strip(),
            'agenda_topic': str(r[4]).strip(), 'details': str(r[5]).strip(),
            'submitted_at': str(r[6]).strip(), 'source': 'Agenda tab'})
    # Optional Google Form responses sheet linked from Config tab
    for r in fetch(AGENDA_SHEET_ID, 'Config', 'A1:B50')[1:]:
        if len(r) < 2:
            continue
        name, link = str(r[0]).lower(), str(r[1]).strip()
        if ('form' in name or 'agenda' in name) and 'spreadsheets/d/' in link:
            fid = link.split('spreadsheets/d/')[1].split('/')[0]
            meta_rows = fetch(fid, 'Form Responses 1', 'A1:Z2000') or fetch(fid, 'Sheet1', 'A1:Z2000')
            for r in meta_rows[1:]:
                r = list(r) + [''] * (7 - len(r))
                if not any(str(c).strip() for c in r):
                    continue
                # Expected form order: Timestamp, Meeting date, Meeting topic,
                # Member name, SBU, Agenda topic, Details
                entries.append({
                    'meeting_date': str(r[1]).strip(), 'meeting_topic': str(r[2]).strip(),
                    'member': str(r[3]).strip(), 'sbu': str(r[4]).strip(),
                    'agenda_topic': str(r[5]).strip(), 'details': str(r[6]).strip(),
                    'submitted_at': str(r[0]).strip(), 'source': 'Google Form'})
    print(f'Agenda entries: {len(entries)}')
    return entries


def main():
    oee, kaizen, qcp, five_s, std = build_oee(), build_kaizen(), build_qcp(), build_5s(), build_std()
    agenda = build_agenda()
    sbus = sorted(set(oee) | set(kaizen) | set(qcp) | set(five_s) | set(std))
    data = {
        'generated_at': datetime.now(ZoneInfo('Asia/Dhaka')).isoformat(timespec='seconds'),
        'yesterday': YEST.isoformat(),
        'mtd_range': [PERIODS['mtd'][0].isoformat(), PERIODS['mtd'][1].isoformat()],
        'sbus': sbus,
        'modules': {bu: {'oee': oee.get(bu), 'kaizen': kaizen.get(bu), 'qcp': qcp.get(bu),
                         'five_s': five_s.get(bu), 'standardization': std.get(bu)} for bu in sbus},
        'agenda': agenda,
        'notes': [
            'QCP: most rows have no audit_date; Yesterday/MTD count dated rows only, Overall counts all rows.',
            'Kaizen period is by card Created Date; cost savings is the source Dashboard total (all time, unfiltered).',
            'Kaizen Business Unit "AEL" is shown under AEL (Flour).',
            'ARMCL OEE is Transport Based OEE as recorded in the sheets.',
            'ALEL OEE is calculated from entry rows (sheet summary not used).',
            'Standardization topics without a training date count in Overall only.',
            'Agenda: members submit via the daily mail link (Agenda tab) or Google Form; entries appear here after data refresh.',
        ],
    }
    # Compact output: smaller download / faster Pages deploy. data.js stays
    # a plain script so index.html also works from file:// (no fetch/CORS).
    payload = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
    with open('data.json', 'w', encoding='utf-8') as f:
        f.write(payload + '\n')
    with open('data.js', 'w', encoding='utf-8') as f:
        f.write('const DASHBOARD_DATA = ' + payload + ';\n')
    print('SBUs:', sbus)
    print('Wrote data.json and data.js')

if __name__ == '__main__':
    main()
