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


def read_xlsx_rows(path: Path, max_rows=30):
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
        for r in root.findall(f'.//{ns}row')[:max_rows]:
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
    print('FILE:', f)
    if not f.exists():
        print('  MISSING')
        continue
    print('  size:', f.stat().st_size)
    if f.suffix.lower() == '.csv':
        try:
            with f.open('r', encoding='utf-8', errors='replace', newline='') as fh:
                reader = csv.reader(fh)
                for i, row in enumerate(reader):
                    print(f'  row {i+1}:', row)
                    if i >= 9:
                        break
        except Exception as e:
            print('  CSV ERROR', type(e).__name__, e)
    elif f.suffix.lower() in {'.xlsx', '.xls'}:
        try:
            rows = read_xlsx_rows(f, max_rows=20)
            for rn, cells in rows:
                print('  row', rn, cells)
        except Exception as e:
            print('  XLSX ERROR', type(e).__name__, e)
    else:
        print('  unsupported extension', f.suffix)
    print()