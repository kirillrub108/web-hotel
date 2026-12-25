import copy, re, subprocess, sys, zipfile
from pathlib import Path
from lxml import etree

SCRIPTS = Path(r"C:/Users/Kirill/AppData/Roaming/kimi-desktop/daimon-share/daimon/skills/unik-report/scripts")
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W = NS['w']
Q = lambda t: f'{{{W}}}{t}'

def main():
    src = sys.argv[1]
    dst_split = sys.argv[2]
    dst_norm = sys.argv[3]
    specs = sys.argv[4:]  # e.g. 6:45,95 and 7:12,38,...

    # Remember original tables 6 and 7 restart texts per column per data row (XML data row ri -> col -> (runs, pPr) or None if not restart)
    with zipfile.ZipFile(src) as z:
        orig_doc = etree.fromstring(z.read('word/document.xml'))
    orig_tbls = [e for e in orig_doc.find('w:body', NS) if e.tag == Q('tbl')]
    restart_info = {}  # (tno, data_row_1based, ci) -> template tc children info
    for tno in (6, 7):
        rows = orig_tbls[tno - 1].findall('w:tr', NS)
        # for each col find active restart cell element and text
        active_tc = {}
        for ri in range(1, len(rows)):
            tcs = rows[ri].findall('w:tc', NS)
            for ci, tc in enumerate(tcs):
                vm = tc.find('w:tcPr/w:vMerge', NS)
                if vm is not None and vm.get(Q('val')) == 'restart':
                    active_tc[ci] = tc
                    restart_info[(tno, ri, ci)] = tc
                elif vm is not None:
                    # continuation: map to active restart cell
                    restart_info[(tno, ri, ci)] = active_tc.get(ci)
                else:
                    restart_info[(tno, ri, ci)] = None

    subprocess.run([sys.executable, str(SCRIPTS / 'split_tables.py'), src, dst_split] +
                   [a for s in specs for a in ('--split', s)], check=True)

    with zipfile.ZipFile(dst_split) as z:
        names = z.namelist()
        parts = {n: z.read(n) for n in names}
    doc = etree.fromstring(parts['word/document.xml'])
    body = doc.find('w:body', NS)

    # Walk top-level body elements, tracking current table number (3 for T6, 4 for T7) and part index
    # Identify parts by tracking original table captions (style a1) and continuation labels.
    cur_label_num = None
    cur_tno = None
    part_data_row_cursor = {}  # part_index tracking: count data rows consumed in current logical table
    consumed = {}  # cur_label_num -> data rows already placed in previous parts
    fixed_vm = 0
    fixed_lbl = 0
    # Determine tno from label number
    label_to_tno = {'3': 6, '4': 7}
    for el in list(body):
        if el.tag == Q('p'):
            txt = ''.join(t.text or '' for t in el.iter(Q('t')))
            ps = el.find('w:pPr/w:pStyle', NS)
            if ps is not None and ps.get(Q('val')) == 'a1':
                if 'сущностей логической' in txt:
                    cur_label_num, cur_tno = '3', 6
                    consumed[cur_label_num] = 0
                elif 'таблиц и полей физической' in txt:
                    cur_label_num, cur_tno = '4', 7
                    consumed[cur_label_num] = 0
                continue
            m = re.match(r'^(Продолжение|Окончание)\s+таблицы\s*(\d+)$', txt.replace('\xa0', ' ').strip())
            if m:
                # fix label number according to current table
                if cur_label_num and m.group(2) != cur_label_num:
                    clean = f'{m.group(1)} таблицы {cur_label_num}'
                    # set all text into first w:t and clear others
                    ts = list(el.iter(Q('t')))
                    ts[0].text = clean
                    for extra in ts[1:]:
                        extra.text = ''
                    fixed_lbl += 1
                # next tbl is a new part of cur_label_num
                el.set('_part_label', f'{m.group(1)}|{cur_label_num}')
            continue
        if el.tag == Q('tbl') and cur_label_num:
            # Only split parts have adjacent labels; how do we know a tbl is part of split table?
            # A part follows either caption (part 1) or a continuation label. Check previous sibling tag.
            prev = el.getprevious()
            is_part = False
            if prev is not None and prev.tag == Q('p'):
                prev_txt = ''.join(t.text or '' for t in prev.iter(Q('t'))).replace('\xa0', ' ').strip()
                if prev_txt.startswith('Продолжение таблицы') or prev_txt.startswith('Окончание таблицы'):
                    is_part = True
                elif prev.find('w:pPr/w:pStyle', NS) is not None and prev.find('w:pPr/w:pStyle', NS).get(Q('val')) == 'a1':
                    # check it's one of our two captions
                    if 'сущностей логической' in prev_txt or 'таблиц и полей физической' in prev_txt:
                        is_part = True
            if not is_part:
                # If we were in a split table and this tbl is not a part, reset
                continue
            # Repair vMerge in this part's data rows (skip header row 0 and numbers row 1)
            rows = el.findall('w:tr', NS)
            open_merge = set()
            data_offset = consumed[cur_label_num]  # number of data rows in earlier parts
            # verify header+numbers rows: row 1 texts should be 1..ncols
            for dr_idx, tr in enumerate(rows[2:], start=1):
                orig_ri = data_offset + dr_idx  # 1-based data row in original table
                tcs = tr.findall('w:tc', NS)
                for ci, tc in enumerate(tcs):
                    vm = tc.find('w:tcPr/w:vMerge', NS)
                    if vm is not None:
                        if vm.get(Q('val')) == 'restart':
                            open_merge.add(ci)
                        else:
                            if ci not in open_merge:
                                # First appearance of this vertical merge inside THIS part: restart cleanly
                                vm.set(Q('val'), 'restart')
                                open_merge.add(ci)
                                src_tc = restart_info.get((cur_tno, orig_ri, ci))
                                if src_tc is not None:
                                    # replace paragraph contents (keep tcPr and first p's pPr) with deep copies of src_tc's content paragraphs
                                    new_ps = []
                                    for sp in src_tc.findall('w:p', NS):
                                        np_ = copy.deepcopy(sp)
                                        new_ps.append(np_)
                                    old_ps = tc.findall('w:p', NS)
                                    # keep first old p's pPr if src has single p
                                    for op in old_ps:
                                        tc.remove(op)
                                    for np_ in new_ps:
                                        tc.append(np_)
                                fixed_vm += 1
            consumed[cur_label_num] = data_offset + len(rows[2:])

    parts['word/document.xml'] = etree.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True)
    with zipfile.ZipFile(dst_split, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.writestr(n, parts[n])
    print(f'Repaired vMerge cells: {fixed_vm}; fixed label nums: {fixed_lbl}')

    subprocess.run([sys.executable, str(SCRIPTS / 'sto2026_normalize.py'), dst_split, dst_norm], check=True)

if __name__ == '__main__':
    main()
