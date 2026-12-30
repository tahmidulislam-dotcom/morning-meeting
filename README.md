# Morning Meeting Dashboard (SBU view)

Live: https://tahmidulislam-dotcom.github.io/morning-meeting/

Static dashboard for Jawad's morning meeting. It opens on **All SBU +
Yesterday** (the morning-meeting view): OEE per section with NPT reason
breakdown, and 5S / QCP / Kaizen shown as green **Present** / red **Absent**
pills. Pick a single SBU from the dropdown (e.g. ACCL — its OEE splits into
VRM-1 and VRM-2) for detail: 5S audit places, QCP section/machine and
test-parameter detail. Periods: **Yesterday**, **Date to Month**
(month-to-date), **Overall** (full data; full tables instead of pills).
Missing modules show "No data".

Features:
- Header shows today's meeting topic (Sun Kaizen, Mon 5S, Tue QCP, Wed OEE,
  Thu Project; Fri/Sat = no meeting), data generated time, and Yesterday date.
- **Stale-data warning banner** if the snapshot's Yesterday is not actually
  yesterday (Asia/Dhaka) — refresh before trusting it.
- All-SBU summary strip: OEE sections with entry vs no entry, average OEE of
  entered sections, and 5S/QCP/Kaizen Present counts for the selected period.
- Search box filters table rows by SBU / section / audit place / machine.
- Shareable links: the view is kept in the URL hash, e.g.
  `#sbu=APFIL&period=mtd` or `#sbu=ALL&period=yesterday`.
- Mobile-friendly (tables scroll horizontally), Print button + print layout,
  collapsible Notes. Vanilla HTML/CSS/JS, no CDN, works offline / from
  `file://`.

## Files

- `index.html` — the dashboard
- `data.js` — data embedded as a JS constant (so `index.html` also works from `file://`)
- `data.json` — same data as compact JSON
- `build_data.py` — regenerates `data.json` + `data.js` from the source Google Sheets
- `.nojekyll` — tells GitHub Pages to serve files as-is (faster deploy)

## Refresh the data

`build_data.py` reads the source sheets through the Muse Google Sheets
connector CLI (`/opt/hatch/bin/hatch_gws_cli`), so run it on the Muse VM:

```bash
cd ~/workspace/morning-meeting-dashboard
python3 build_data.py
```

Periods are computed from the run date (Asia/Dhaka): Yesterday = previous day,
Date to Month = 1st of the month to yesterday, Overall = all records.
A full run takes ~2–3 minutes (the APFIL Loom sheets are large).
If it prints a `WARN` about a column shift or implausible values, check the
source sheet before publishing.

Sources: per-section OEE sheets (same config as `~/workspace/oee/compute_oee.py`,
including the column-shift header guard and ALEL calculated from entry rows),
Kaizen ALL SBU (`Master_Kaizen_Data` + `Dashboard` savings), QCP Audit ALL SBU
(`combined`), 5S Audit ALL SBU (`Combined 5S`), Standardization Index ALL SBU
(per-SBU tabs).

Caveats are listed in the dashboard's Notes section (e.g. most QCP rows are
undated, so Yesterday/Date-to-Month QCP counts dated rows only).

## Publish / update on GitHub Pages

Repo: `tahmidulislam-dotcom/morning-meeting`, branch `main`, Pages source
**Deploy from a branch → `main` / (root)**.

To update: rerun `build_data.py`, then push `index.html`, `data.js`,
`data.json`, `build_data.py`, `README.md`, `.nojekyll` (via Muse's GitHub
connector snapshot push). Pages usually redeploys within a minute or two;
if the old data still shows, hard-refresh (Ctrl/Cmd+Shift+R) — browsers may
cache `data.js`.

⚠ This repo and Pages site are **public** — anyone with the link can see the
SBU data. Do not add secrets, credentials, or more sensitive data types.
