#!/usr/bin/env python3
"""Download the county's current weekly Incident Summary CSV and archive it under weekly/ by the week it covers.

Washington County now publishes a single rolling file (one week of calls, replaced every Wednesday) at
https://web1.washingtoncountymn.gov/ImageShare/Images/reports/incidentsummary/IncidentSummary.csv
The old dated directory (web1.co.washington.mn.us/MediaReports/RMS/) went away in late 2026, so this job must run at
least weekly and keep every week it sees; weekly/*.csv is committed to the repository as the permanent archive.
"""
import csv, io, os, re, sys, time, datetime, urllib.request
URL = 'https://web1.washingtoncountymn.gov/ImageShare/Images/reports/incidentsummary/IncidentSummary.csv'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; washington-county-incident-map; +https://github.com/kn0wnf0rit/washington-county-incident-map)'}
def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:
            last = e; time.sleep(10 * (i + 1))
    raise SystemExit(f'failed to fetch {url}: {last}')
os.makedirs('weekly', exist_ok=True)
raw = get(URL)
text = raw.decode('utf-8-sig', 'replace')
rows = list(csv.reader(io.StringIO(text)))
if not rows or 'CaseNum' not in rows[0] or len(rows) < 2:
    raise SystemExit('IncidentSummary.csv did not look like an incident file — header was: ' + (rows[0] if rows else ['<empty>']).__repr__())
ci = rows[0].index('CreatedOn1')
dates = []
for r in rows[1:]:
    if len(r) > ci:
        m = re.match(r'\s*(\d{1,2})/(\d{1,2})/(\d{4})', r[ci])
        if m: dates.append(datetime.date(int(m.group(3)), int(m.group(1)), int(m.group(2))))
if not dates: raise SystemExit('no parseable dates in IncidentSummary.csv')
lo, hi = min(dates), max(dates)
dest = os.path.join('weekly', f'IncidentSummary_{hi:%Y%m%d}.csv')
if os.path.exists(dest) and open(dest, 'rb').read() == raw:
    print(f'current file ({lo} – {hi}, {len(rows)-1} rows) already archived as {dest}')
else:
    open(dest, 'wb').write(raw)
    print(f'archived {dest}: {lo} – {hi}, {len(rows)-1} rows')
