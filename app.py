"""Build the static report and optionally serve it locally."""
import json
import re
import shutil
import sys
from functools import partial
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from decimal import Decimal
from model import FACTORS, analyse

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT/'src', ROOT/'dist'
COPY = json.loads((SRC/'content.json').read_text(encoding='utf8'))


def icon(key, size=18):
    path = COPY['paths'][key]
    return f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></svg>'


def money(v, *, compact=True):
    """Format a signed amount in lakh rupees without rounding the filing."""
    if v is None:
        return 'Unavailable'
    value = abs(Decimal(str(v)))
    if value >= 100:
        value /= 100
        unit = 'Cr' if compact else 'crore'
    else:
        unit = 'L' if compact else 'lakh'
    return ('−' if v < 0 else '') + f'₹{value.normalize():f} {unit}'


def filed_amount(record, field):
    factor = FACTORS[record.get('unit', 'rupees')]
    return money(Decimal(str(record[field])) * factor, compact=False)


def chart(years, solo):
    """Use one shared axis per view and break the profit line at gaps."""
    ticks = [120, 90, 60, 30, 0, -30] if solo else [1200, 900, 600, 300, 0]
    def y(v):
        return round(6 + (ticks[0]-float(v))*74/(ticks[0]-ticks[-1]), 3)

    mode = 'profit' if solo else 'both'
    parts = [f'<div class="{mode}">']
    for t in ticks:
        parts.append(f'<span class="axis" style="top:{y(t)}%">{money(t)[1:]}</span>')
    parts.append(f'<svg width="100%" height="100%" aria-hidden="true"><defs><pattern id="gap{mode}" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M0 6L6 0" stroke="#c9cedd"/></pattern><linearGradient id="bar{mode}" x2="0" y2="1"><stop stop-color="#7046df"/><stop offset="1" stop-color="#a38bfa"/></linearGradient></defs>')
    for t in ticks:
        parts.append(f'<line x2="100%" y1="{y(t)}%" y2="{y(t)}%" stroke="#dce0ec" stroke-dasharray="4 4"/>')
    previous = None
    points = []
    for i, row in enumerate(years):
        x = (i+.5)*100/len(years)
        if not row['active']:
            parts.append(f'<rect x="{x-3}%" width="6%" y="6%" height="{y(0)-6}%" fill="url(#gap{mode})"/>')
            previous = None
            continue
        if not solo:
            top = y(row['revenue'])
            parts.append(f'<rect x="{x-3}%" width="6%" y="{top}%" height="{y(0)-top}%" rx="3" fill="url(#bar{mode})"/>')
        p = y(row['profit'])
        if previous:
            a, b = previous
            parts.append(f'<line x1="{a}%" y1="{b}%" x2="{x}%" y2="{p}%" stroke="#008776" stroke-width="3"/>')
        points.append(f'<circle cx="{x}%" cy="{p}%" r="5" fill="#008776" stroke="white" stroke-width="2"/>')
        previous = x, p
    return ''.join(parts + points) + '</svg></div>'


def describe(r, active):
    if r['form'] == 'Accounts':
        state = r.get('note', 'As filed') if r == active else 'Superseded'
        return f"{state} · Revenue {filed_amount(r, 'revenue')}, profit {filed_amount(r, 'profit')}"
    if 'directors' in r:
        return ' and '.join(r['directors']) + f" · {filed_amount(r, 'capital_inr')} capital"
    if 'shares' in r:
        return f"{r['shares']:,} shares · {filed_amount(r, 'raised_inr')} raised"
    if 'lender' in r:
        return f"{r['lender']} · {filed_amount(r, 'amount_inr')}"
    return r.get('name') or f"{r['shareholders']} shareholders"


def cards(items):
    result = ''
    for title, body, key in items:
        label = f'<i>{icon(key,22)}</i>' if key in COPY['paths'] else f'<small>{escape(key)}</small>'
        result += f'<article class="card">{label}<h3>{escape(title)}</h3><p>{escape(body)}</p></article>'
    return result


def render(years):
    html = (SRC/'index.html').read_text(encoding='utf8')
    html = re.sub(r'<i data-icon="(\w+)"></i>', lambda m: '<i>'+icon(m[1])+'</i>', html)
    stats = timeline = options = ''
    plot = chart(years, False) + chart(years, True)
    table = '<table><thead><tr><th>FY</th><th>Revenue</th><th>Profit</th></tr></thead><tbody>'
    for i, row in enumerate(years):
        fy, active = row['fy'], row['active']
        last = i == len(years)-1
        warning = 'Accounts missing' if not active else 'Unit needs verification' if active['id']=='S1239' else ''
        options = f'<option value="{i}">FY {fy}</option>' + options
        revenue, profit = money(row['revenue']), money(row['profit'])
        margin = 'Unavailable' if row['margin'] is None else f"{row['margin']:.2f}%"
        stats += '<section>' if last else '<section hidden>'
        for name, value, key in [('Revenue',revenue,'chart'),('Profit',profit,'trend'),('Profit margin',margin,'percent')]:
            stats += f'<div class="stat"><i>{icon(key,23)}</i><div><small>{name}</small><strong>{value}</strong></div></div>'
        stats += (f'<small class="warn">{warning}</small>' if warning else '') + '</section>'
        title = f'FY {fy} · Revenue {revenue} · Profit {profit} {warning}'
        alert = '<span class="alert">!</span>' if active and warning else ''
        plot += f'<button style="left:{100*i/len(years)}%;width:{100/len(years)}%" aria-label="{title}" title="{title}" aria-pressed="{str(last).lower()}">{alert}’{fy[-2:]}</button>'
        table += ('<tr class="warn">' if warning else '<tr>') + f'<td>{fy}</td>'
        table += ''.join(f'<td>{money(row[k])}</td>' for k in ('revenue','profit')) if active else '<td colspan="2">Missing accounts</td>'
        table += '</tr>'
        timeline += f'<details id="fy{i}"><summary><span>FY {fy}</span>{COPY["headlines"][i]}</summary><p>{COPY["stories"][i]}</p>'
        if active:
            timeline += f'<h3>Revenue {revenue} · Profit {profit}</h3>'
        for r in row['records']:
            timeline += f'<div><small>{r["filed"]} · {escape(r["id"])}</small>{escape(r["form"])} · {escape(describe(r,active))}</div>'
        timeline += '</details>'
    table += '</tbody></table><small>L = lakh · Cr = crore<br>FY 2021–22 revised · FY 2023–24 unit to verify</small>'
    for key, fragment in dict(plot=plot, year=options, stats=stats, table=table, years=timeline,
                              summary=cards(COPY['summary']), issues=cards(COPY['notes'])).items():
        html = re.sub(f'(id="{key}"[^>]*>)', lambda m:m[1]+fragment, html, count=1)
    return html


def build():
    OUT.mkdir(exist_ok=True)
    source = json.loads((SRC/'filings.json').read_text(encoding='utf8'))
    (OUT/'index.html').write_text(render(analyse(source['filings'])), encoding='utf8')
    for name in ('style.css','ui.js','filings.json','parcels.svg'):
        shutil.copyfile(SRC/name, OUT/name)
    with ZipFile(OUT/'Tarangini-Python.zip','w',ZIP_DEFLATED) as z:
        for path in [ROOT/name for name in ('app.py','model.py','test_report.py','README.md')] + list(SRC.glob('*')):
            z.write(path, path.relative_to(ROOT))


if __name__ == '__main__':
    build()
    if '--build' not in sys.argv:
        with ThreadingHTTPServer(('127.0.0.1',8000), partial(SimpleHTTPRequestHandler,directory=str(OUT))) as server:
            print('Open http://127.0.0.1:8000 in your browser')
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
