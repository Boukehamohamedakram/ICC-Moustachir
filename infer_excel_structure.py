import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict

files = [
    Path(r'c:\Users\amine\Downloads\Prospection_Evenementielle.xlsx'),
    Path(r'c:\Users\amine\Downloads\Prospection_Classique.xlsx'),
]


def read_xlsx_all(path: Path):
    with zipfile.ZipFile(path, 'r') as z:
        names = z.namelist()
        shared = []
        if 'xl/sharedStrings.xml' in names:
            ssroot = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in ssroot.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
                text_parts = [t.text or '' for t in si.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')]
                shared.append(''.join(text_parts))

        sheet = 'xl/worksheets/sheet1.xml'
        root = ET.fromstring(z.read(sheet))
        ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
        rows = []
        for r in root.findall(f'.//{ns}row'):
            rn = r.get('r')
            cells = []
            for c in r.findall(f'{ns}c'):
                ref = c.get('r')
                t = c.get('t')
                v = c.find(f'{ns}v')
                if v is None:
                    val = ''
                elif t == 's':
                    idx = int(v.text)
                    val = shared[idx] if idx < len(shared) else ''
                else:
                    val = v.text or ''
                cells.append((ref, val))
            rows.append((rn, cells))
    return rows


for f in files:
    print('=' * 80)
    print('FILE:', f.name)
    print('=' * 80)
    rows = read_xlsx_all(f)
    print(f'Total rows: {len(rows)}')
    print()

    # Get column distribution
    col_data = defaultdict(lambda: {'values': [], 'filled': 0})
    for rn, cells in rows:
        for ref, val in cells:
            col = ref.rstrip('0123456789')
            col_data[col]['values'].append(val)
            if val:
                col_data[col]['filled'] += 1

    print('Column summary (Col, Total rows, Filled rows, Sample values):')
    for col in sorted(col_data.keys()):
        data = col_data[col]
        total = len(data['values'])
        filled = data['filled']
        samples = [v for v in data['values'] if v][:5]
        print(f'  {col:4} {total:5} {filled:5} | {samples}')
    print()

    # Show first 30 rows in detail
    print('First 30 rows (detailed):')
    for rn, cells in rows[:30]:
        filled_cells = [(ref, val) for ref, val in cells if val]
        print(f'  {rn:4} {filled_cells}')
    print()
