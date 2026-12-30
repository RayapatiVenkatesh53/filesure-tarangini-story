"""Normalise amounts to lakh rupees without changing the source."""
from datetime import date, datetime
from decimal import Decimal as D

FACTORS = {'rupees': D('0.00001'), 'lakhs': D(1), 'crores': D(100)}


def analyse(filings):
    unique = {}
    for row in filings:
        raw = row['filed']
        day = datetime.strptime(raw, '%d/%m/%Y').date() if '/' in raw else date.fromisoformat(raw)
        record = dict(row, filed=day.isoformat())
        if unique.setdefault(row['id'], record) != record:
            raise ValueError('Conflicting records for ' + row['id'])

    groups = {}
    for row in sorted(unique.values(), key=lambda r: r['filed']):
        day = date.fromisoformat(row['filed'])
        fy = row['financial_year']
        start = int(fy[:4]) if fy else day.year - (day.month < 4)
        groups.setdefault(start, []).append(row)

    years = []
    for year in range(min(groups), max(groups)+1):
        records = groups.get(year, [])
        accounts = [r for r in records if r['form'] == 'Accounts']
        active = max(accounts, key=lambda r: (r.get('note') == 'Revised', r['filed']), default=None)
        revenue = profit = margin = None
        if active:
            factor = FACTORS[active['unit']]
            revenue = D(str(active['revenue'])) * factor
            profit = D(str(active['profit'])) * factor
            if revenue:
                margin = 100 * profit / revenue
        years.append(dict(fy=f'{year}-{(year+1)%100:02}', records=records,
                          active=active, revenue=revenue, profit=profit, margin=margin))
    return years
