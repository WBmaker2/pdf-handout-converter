import os

import fitz

from converter import A4_H, A4_W, convert, merge_pdfs
from app import run


def _make_pdf(path, sizes, label="P"):
    doc = fitz.open()
    for i, (w, h) in enumerate(sizes):
        page = doc.new_page(width=w, height=h)
        page.insert_text((40, 80), f"{label}{i + 1}", fontsize=24)
    doc.save(str(path), garbage=4, deflate=True)
    doc.close()
    return str(path)


def _sizes(path):
    doc = fitz.open(str(path))
    try:
        return [(round(p.rect.width, 1), round(p.rect.height, 1)) for p in doc]
    finally:
        doc.close()


def test_one_per_page_preserves_original_size(tmp_path):
    src = _make_pdf(tmp_path / "mixed.pdf", [(960, 540), (720, 1280), (1280, 720)])
    out = tmp_path / "out.pdf"
    convert(src, str(out), n_per_page=1, border=True, show_numbers=True)
    assert _sizes(out) == [(960.0, 540.0), (720.0, 1280.0), (1280.0, 720.0)]
    doc = fitz.open(str(out))
    try:
        assert [doc[i].get_text().strip() for i in range(doc.page_count)] == ["P1", "P2", "P3"]
    finally:
        doc.close()


def test_merge_pdfs_in_order(tmp_path):
    a = _make_pdf(tmp_path / "a.pdf", [(960, 540), (960, 540)], label="A")
    b = _make_pdf(tmp_path / "b.pdf", [(400, 300)], label="B")
    out = tmp_path / "merged.pdf"
    merge_pdfs([a, b], str(out))
    assert _sizes(out) == [(960.0, 540.0), (960.0, 540.0), (400.0, 300.0)]
    doc = fitz.open(str(out))
    try:
        assert [doc[i].get_text().strip() for i in range(doc.page_count)] == ["A1", "A2", "B1"]
    finally:
        doc.close()


def test_run_original_mode_merge(tmp_path):
    a = _make_pdf(tmp_path / "a.pdf", [(960, 540), (960, 540)], label="A")
    b = _make_pdf(tmp_path / "b.pdf", [(800, 600)], label="B")
    result = run([a, b], "1장 (원본 그대로)", True, True, "하나로 합치기")
    try:
        assert os.path.exists(result)
        assert _sizes(result) == [(960.0, 540.0), (960.0, 540.0), (800.0, 600.0)]
    finally:
        if os.path.exists(result):
            os.remove(result)


def test_run_merge_handout_mode(tmp_path):
    a = _make_pdf(tmp_path / "a.pdf", [(1280, 720)] * 3, label="A")
    b = _make_pdf(tmp_path / "b.pdf", [(1280, 720)] * 2, label="B")
    result = run([a, b], "2장 (위/아래)", False, False, "하나로 합치기")
    try:
        sizes = _sizes(result)
        assert sizes == [(round(A4_W, 1), round(A4_H, 1))] * 3
    finally:
        if os.path.exists(result):
            os.remove(result)
