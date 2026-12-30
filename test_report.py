import json
import unittest
from decimal import Decimal
from app import SRC, analyse, render, money


class TestReport(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads((SRC/'filings.json').read_text(encoding='utf8'))['filings']
        self.years = analyse(self.raw)

    def test_unique(self):
        self.assertEqual(len(self.raw), 19)
        self.assertEqual(sum(len(r['records']) for r in self.years), 18)
        self.assertEqual(self.years[2]['active']['filed'], '2019-10-29')

    def test_units(self):
        for key, expected in [('revenue',[18.4,96.4,214.7,198.3,None,412.9,638,8.91,1124.6]),
                              ('profit',[-3.1,4.1,18.2,-22.6,None,29.8,54,.77,102.3])]:
            self.assertEqual([r[key] for r in self.years],
                             [Decimal(str(n)) if n is not None else None for n in expected])

    def test_display_units(self):
        for n, label in [('99.99', '₹99.99 L'), ('100', '₹1 Cr'),
                         ('-100', '−₹1 Cr'), ('198.3', '₹1.983 Cr'),
                         ('-22.6', '−₹22.6 L'), ('0', '₹0 L')]:
            self.assertEqual(money(Decimal(n)), label)
        page = render(self.years)
        for label in ['₹4.029 crore', '₹4.129 crore', '₹54 lakh', '₹1 lakh capital',
                      '₹45 lakh raised', '₹1.2 crore', '₹8.91 L', '₹1.983 Cr']:
            self.assertIn(label, page)

    def test_history(self):
        self.assertEqual([r['id'] for r in self.years[3]['records']], ['S1190','S1102','S1129'])
        self.assertEqual([r['name'] for r in self.years[4]['records']], ['Arvind Rao','Farah Khan'])
        self.assertEqual(self.years[5]['active']['id'], 'S1171')
        self.assertIsNone(self.years[4]['margin'])

    def test_page(self):
        page = render(self.years)
        self.assertEqual(page.count('<details'), 9)
        self.assertEqual(page.count('<circle'), 16)
        for item in ['9.10%', 'S1239', 'S1166', '₹11.246 Cr', '₹1.023 Cr', 'Unit needs verification']:
            self.assertIn(item,page)

if __name__ == '__main__':
    unittest.main()
