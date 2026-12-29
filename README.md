# Morning Meeting Dashboard (SBU view)

Static dashboard for Jawad's morning meeting. Pick an SBU from the dropdown
(e.g. ACCL — its OEE splits into VRM-1 and VRM-2) and a period:
**Yesterday**, **Date to Month** (month-to-date), or **Overall** (full data).
Each view shows OEE (per section, with NPT reason breakdown), 5S audit, QCP,
Kaizen, and Standardization Index for that SBU. Missing modules show "No data".

## Files

- `index.html` — the dashboard (vanilla HTML/CSS/JS, no CDN, works offline)
- `data.js` — data embedded as a JS constant (so `index.html` also works from `file://`)
- `data.json` — same data as JSON
- `build_data.py` — regenerates `data.json` + `data.js` from the source Google Sheets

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

Sources: per-section OEE sheets (same config as `~/workspace/oee/compute_oee.py`,
including the column-shift header guard and ALEL calculated from entry rows),
Kaizen ALL SBU (`Master_Kaizen_Data` + `Dashboard` savings), QCP Audit ALL SBU
(`combined`), 5S Audit ALL SBU (`Combined 5S`), Standardization Index ALL SBU
(per-SBU tabs).

Caveats are listed in the dashboard's Notes section (e.g. most QCP rows are
undated, so Yesterday/Date-to-Month QCP counts dated rows only).

## Publish on GitHub Pages

1. Create a GitHub repository (e.g. `morning-meeting-dashboard`).
2. Push `index.html`, `data.js`, `data.json`, `build_data.py`, `README.md`.
3. In the repo: **Settings → Pages → Source: Deploy from a branch → `main` / (root)**.
4. The site appears at `https://<username>.github.io/morning-meeting-dashboard/`.

To update the published data: rerun `build_data.py`, then commit and push the
changed `data.js` / `data.json`.

Note: GitHub Pages sites are public by default — anyone with the link can see
the SBU data. Use a private repo with GitHub Pages access control (paid plans)
or another host if the data must stay internal.
