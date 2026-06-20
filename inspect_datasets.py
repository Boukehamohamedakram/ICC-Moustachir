import csv
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

files = [
    Path(r'c:\Users\amine\Downloads\website (1).xlsx'),
    Path(r'c:\Users\amine\Downloads\Prospection_Evenementielle.xlsx'),
    Path(r'c:\Users\amine\Downloads\Campagnes_Marketing.csv'),
    Path(r'c:\Users\amine\Downloads\Prospection_Classique.xlsx'),
]


def read_xlsx_preview(path: Path):
    with zipfile.ZipFile(path, 'r') as z:
        names = z.namelist()
        shared = []
        if 'xl/sharedStrings.xml' in names:
            ss = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in ss.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
                text = ''.join([t.text or '' for t in si.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')])
                shared.append(text)

        sheets = [n for n in names if n.startswith('xl/worksheets/sheet')]
        if not sheets:
            return None, []
        sheet = sheets[0]
        root = ET.fromstring(z.read(sheet))
        ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
        rows = []
        for r in root.findall(f'.//{ns}row')[:5]:
            vals = []
            for c in r.findall(f'{ns}c'):
                t = c.get('t')
                v = c.find(f'{ns}v')
                if v is None:
                    vals.append('')
                elif t == 's':
                    idx = int(v.text)
                    vals.append(shared[idx] if idx < len(shared) else '')
                else:
                    vals.append(v.text or '')
            rows.append(vals)
    return sheet, rows


for f in files:
    print('FILE:', f)
    if not f.exists():
        print('  MISSING')
        continue
    print('  size', f.stat().st_size)
    if f.suffix.lower() == '.csv':
        try:
            with f.open('r', encoding='utf-8', errors='replace', newline='') as fh:
                reader = csv.reader(fh)
                rows = [next(reader) for _ in range(5)]
            print('  columns:', rows[0])
            for row in rows[1:]:
                print('   ', row)
        except Exception as e:
            print('  CSV ERROR', type(e).__name__, e)
    elif f.suffix.lower() in {'.xlsx', '.xls'}:
        try:
            sheet, rows = read_xlsx_preview(f)
            print('  sheet:', sheet)
            for row in rows:
                print('   ', row)
        except Exception as e:
            print('  XLSX ERROR', type(e).__name__, e)
    else:
        print('  unsupported extension', f.suffix)
    print()