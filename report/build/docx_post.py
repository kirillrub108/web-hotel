"""Пост-обработка распакованного документа после insert_into_doc: поле оглавления и settings.xml."""
from pathlib import Path

import docx
from lxml import etree

from title import q

# Элементы CT_Settings, перед которыми по схеме должен стоять updateFields.
_AFTER_UPDATE_FIELDS = ["hdrShapeDefaults", "footnotePr", "endnotePr", "compat", "docVars", "rsids", "mathPr",
                        "attachedSchema", "themeFontLang", "clrSchemeMapping", "doNotIncludeSubdocsInStats",
                        "doNotAutoCompressPictures", "forceUpgrade", "captions", "readModeInkLockDown",
                        "smartTagType", "schemaLibrary", "shapeDefaults", "doNotEmbedSmartTags",
                        "decimalSymbol", "listSeparator"]


def _fld_type(run) -> str | None:
    fc = run.find(q("fldChar"))
    return fc.get(q("fldCharType")) if fc is not None else None


def fix_toc(unpacked: Path, toc_style_ids: set[str]) -> None:
    """Оставляет от поля TOC только begin/instr/separate/end (dirty=true): Word пересоберёт его при открытии.

    insert_into_doc срезает тело вместе с абзацем, где у шаблона стоял fldChar end, поэтому end
    добавляется заново, а закешированные пункты старой работы удаляются.
    """
    path = unpacked / "word" / "document.xml"
    tree = etree.parse(str(path))
    toc_p = next(p for p in tree.iter(q("p"))
                 if any("TOC" in (t.text or "") for t in p.iter(q("instrText"))))
    seen_separate = False
    for child in list(toc_p):
        if child.tag == q("pPr"):
            continue
        if seen_separate:
            toc_p.remove(child)
        elif child.tag == q("r") and _fld_type(child) == "separate":
            seen_separate = True
    if not seen_separate:
        raise SystemExit("у поля TOC нет fldChar separate")
    end = etree.SubElement(toc_p, q("r"))
    etree.SubElement(end, q("fldChar")).set(q("fldCharType"), "end")
    begin = next(r for r in toc_p.iter(q("r")) if _fld_type(r) == "begin")
    begin.find(q("fldChar")).set(q("dirty"), "true")

    nxt = toc_p.getnext()
    while nxt is not None and nxt.tag == q("p"):
        style = nxt.find(f"{q('pPr')}/{q('pStyle')}")
        only_end = [_fld_type(r) for r in nxt.iter(q("r")) if _fld_type(r)] == ["end"]
        if (style is not None and style.get(q("val")) in toc_style_ids) or only_end:
            following = nxt.getnext()
            nxt.getparent().remove(nxt)
            nxt = following
        else:
            break
    tree.write(str(path), xml_declaration=True, encoding="UTF-8", standalone=True)


def disable_autonumbering(unpacked: Path, style_ids: set[str]) -> None:
    path = unpacked / "word" / "styles.xml"
    tree = etree.parse(str(path))
    for style_id in style_ids:
        style = next(s for s in tree.iter(q("style")) if s.get(q("styleId")) == style_id)
        ppr = style.find(q("pPr"))
        num = ppr.find(q("numPr")) if ppr is not None else None
        if num is not None:
            ppr.remove(num)
    tree.write(str(path), xml_declaration=True, encoding="UTF-8", standalone=True)


def fix_figure_captions(path: Path, style_id: str, captions: list[tuple[int | str, str]]) -> None:
    """Закрепляет явные номера после нормализатора, который иначе перезапускает автонумерацию."""
    document = docx.Document(str(path))
    paragraphs = [p for p in document.element.body.iter(q("p"))
                  if (p.find(f"{q('pPr')}/{q('pStyle')}") is not None
                      and p.find(f"{q('pPr')}/{q('pStyle')}").get(q("val")) == style_id)]
    assert len(paragraphs) == len(captions), (len(paragraphs), len(captions))
    for paragraph, (number, title) in zip(paragraphs, captions):
        ppr = paragraph.find(q("pPr"))
        old_num = ppr.find(q("numPr"))
        if old_num is not None:
            ppr.remove(old_num)
        num_pr = etree.Element(q("numPr"))
        etree.SubElement(num_pr, q("ilvl")).set(q("val"), "0")
        etree.SubElement(num_pr, q("numId")).set(q("val"), "0")
        before_num = {"pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl"}
        insert_at = 0
        for child in ppr:
            if etree.QName(child).localname not in before_num:
                break
            insert_at += 1
        ppr.insert(insert_at, num_pr)
        for child in list(paragraph):
            if child is not ppr:
                paragraph.remove(child)
        run = etree.SubElement(paragraph, q("r"))
        etree.SubElement(run, q("t")).text = f"Рисунок {number}. {title}"
    document.save(str(path))


def enable_update_fields(unpacked: Path) -> None:
    path = unpacked / "word" / "settings.xml"
    tree = etree.parse(str(path))
    root = tree.getroot()
    if root.find(q("updateFields")) is not None:
        return
    flag = etree.Element(q("updateFields"))
    flag.set(q("val"), "true")
    anchor = next((el for el in root if etree.QName(el).localname in _AFTER_UPDATE_FIELDS), None)
    if anchor is not None:
        anchor.addprevious(flag)
    else:
        root.append(flag)
    tree.write(str(path), xml_declaration=True, encoding="UTF-8", standalone=True)
