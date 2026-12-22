import re, docx
from docx.shared import Pt

src = r"D:\Desktop\WSC2019_备赛全能指南.md"
doc = docx.Document()
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(10.5)

with open(src, encoding='utf-8') as f:
    lines = f.readlines()

in_code = False
table_rows = []

def flush_table():
    global table_rows
    if not table_rows:
        return
    rows = table_rows
    ncols = max(len(r.split('|')) for r in rows)
    # remove header separator
    data = []
    for r in rows:
        cells = [c.strip() for c in r.strip().strip('|').split('|')]
        if all(re.fullmatch(r'-+', c) for c in cells):
            continue
        data.append(cells)
    if not data:
        table_rows = []
        return
    t = doc.add_table(rows=len(data), cols=ncols)
    t.style = 'Table Grid'
    for i, row in enumerate(data):
        for j in range(ncols):
            val = row[j] if j < len(row) else ''
            t.rows[i].cells[j].text = val
    table_rows = []

for line in lines:
    s = line.rstrip('\n')
    if s.strip().startswith('```'):
        in_code = not in_code
        flush_table()
        continue
    if in_code:
        p = doc.add_paragraph(s)
        p.style = doc.styles['Intense Quote'] if 'Intense Quote' in [x.name for x in doc.styles] else doc.styles['Normal']
        for run in p.runs:
            run.font.name = 'Consolas'
            run.font.size = Pt(9)
        continue
    if s.strip().startswith('|'):
        table_rows.append(s)
        continue
    else:
        flush_table()
    m = re.match(r'^(#{1,6})\s+(.*)', s)
    if m:
        level = len(m.group(1))
        doc.add_heading(m.group(2), level=min(level, 9) if level<=9 else 9)
        # python-docx heading levels 0..9; cap
        continue
    if s.strip() == '':
        doc.add_paragraph('')
        continue
    if s.strip().startswith('- [ ]') or s.strip().startswith('- [x]'):
        doc.add_paragraph(s.strip()[6:], style='List Bullet')
        continue
    if s.strip().startswith('- ') or s.strip().startswith('* '):
        doc.add_paragraph(s.strip()[2:], style='List Bullet')
        continue
    if re.match(r'^\d+\.\s', s.strip()):
        doc.add_paragraph(s.strip(), style='List Number')
        continue
    doc.add_paragraph(s)

flush_table()
out = r"D:\Desktop\WSC2019_备赛全能指南.docx"
doc.save(out)
print("saved", out)
