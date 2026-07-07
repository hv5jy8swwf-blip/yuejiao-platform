import os
from typing import List, Tuple


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def read_docx(path: str) -> str:
    from docx import Document
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def read_pdf(path: str) -> str:
    from PyPDF2 import PdfReader
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def read_xlsx(path: str) -> str:
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True)
    lines = []
    for sheet in wb.worksheets:
        for row in sheet.iter_rows(values_only=True):
            row_text = " | ".join(str(c) for c in row if c is not None)
            if row_text.strip():
                lines.append(row_text)
    wb.close()
    return "\n".join(lines)


def read_md(path: str) -> str:
    import markdown
    from bs4 import BeautifulSoup
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        html = markdown.markdown(f.read())
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text(separator="\n")


PARSERS = {
    ".txt": read_text,
    ".md": read_md,
    ".docx": read_docx,
    ".pdf": read_pdf,
    ".xlsx": read_xlsx,
}


def parse_file(path: str) -> Tuple[str, str]:
    ext = os.path.splitext(path)[1].lower()
    parser = PARSERS.get(ext)
    if parser is None:
        return "", ""
    content = parser(path)
    name = os.path.splitext(os.path.basename(path))[0]
    return name, content


def split_chunks(text: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    if not text.strip():
        return []
    paragraphs = text.split("\n")
    chunks = []
    current = []
    current_len = 0
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        para_len = len(para)
        if current_len + para_len > chunk_size and current:
            chunks.append("\n".join(current))
            overlap_text = "\n".join(current)
            overlap_len = 0
            overlap_parts = []
            for p in reversed(current):
                if overlap_len + len(p) >= overlap:
                    overlap_parts.insert(0, p)
                    break
                overlap_parts.insert(0, p)
                overlap_len += len(p)
            current = list(overlap_parts)
            current_len = overlap_len
            current.append(para)
            current_len += para_len
        else:
            current.append(para)
            current_len += para_len
    if current:
        chunks.append("\n".join(current))
    return chunks


def load_documents_from_dir(dir_path: str) -> List[Tuple[str, str, str]]:
    results = []
    for root, _, files in os.walk(dir_path):
        for fname in files:
            fpath = os.path.join(root, fname)
            category = os.path.basename(os.path.dirname(fpath))
            name, content = parse_file(fpath)
            if content:
                results.append((name, content, category))
    return results
