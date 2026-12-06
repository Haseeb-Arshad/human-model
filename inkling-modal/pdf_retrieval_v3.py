"""Local PDF text extraction and small, page-labelled passage selection."""
from collections import Counter
import math
from pathlib import Path
import re
import sys

try:
    from pypdf import PdfReader
except ImportError:
    sys.path.append(str(Path(sys.base_prefix) / "Lib" / "site-packages"))
    from pypdf import PdfReader

STOP = set("a an and are as at be by can do does explain find for from give how i in is it me my of on or please say tell that the their then this to use was what when where which who why with write you your pdf document page pages summary summarize provide".split())

def terms(text):
    return [w for w in re.findall(r"[^\W_]+", text.lower(), flags=re.UNICODE) if len(w) > 2 and w not in STOP]

def index_pdf(path):
    reader = PdfReader(path)
    chunks, empty = [], []
    for n, page in enumerate(reader.pages, start=1):
        text = re.sub(r"\s+", " ", page.extract_text() or "").strip()
        if not text:
            empty.append(n)
            continue
        # A 900-character passage leaves room for conversation and the answer.
        start = 0
        while start < len(text):
            end = min(start + 900, len(text))
            if end < len(text):
                boundary = text.rfind(" ", start + 500, end)
                if boundary > start:
                    end = boundary
            chunks.append({"page": n, "text": text[start:end]})
            if end == len(text):
                break
            start = max(end - 100, start + 1)
    if not chunks:
        raise ValueError("No extractable text was found; scanned documents need OCR.")
    return {"pages":len(reader.pages), "empty_pages":empty, "chunks":chunks}

def select_passages(index, question, limit=4, current_question=None):
    chunks = index["chunks"]
    current = current_question or question
    wanted = set()
    for match in re.finditer(r"\bpages?\s+(\d+(?:\s*(?:,|and|to|-)\s*\d+)*)", current.lower()):
        specification = match.group(1)
        numbers = [int(n) for n in re.findall(r"\d+", specification)]
        if len(numbers) == 2 and re.search(r"\bto\b|-", specification):
            start, end = numbers
            if end < start or end - start + 1 > limit:
                raise ValueError(f"Choose a page range of at most {limit} pages.")
            wanted.update(range(start, end + 1))
        else:
            wanted.update(numbers)
    if len(wanted) > limit:
        raise ValueError(f"Choose at most {limit} pages per question.")
    if wanted:
        invalid = sorted(n for n in wanted if n < 1 or n > index["pages"])
        if invalid:
            raise ValueError(f"Page {invalid[0]} is outside this {index['pages']}-page PDF.")
        missing = sorted(wanted - {chunk["page"] for chunk in chunks})
        if missing:
            raise ValueError(f"Page {missing[0]} has no readable text; it may need OCR.")
    query = list(dict.fromkeys(terms(current if wanted else question)))
    frequencies = Counter(term for chunk in chunks for term in set(terms(chunk["text"])))
    ranked = []
    for i, chunk in enumerate(chunks):
        if wanted and chunk["page"] not in wanted:
            continue
        counts = Counter(terms(chunk["text"]))
        score = sum((1 + math.log(1 + counts[t])) * math.log(1 + len(chunks)/(1 + frequencies[t]))
                    for t in query if counts[t])
        ranked.append((score, i))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]))
    # Broad document summaries need coverage across the document, not merely
    # the first few matches for common words.
    broad = not wanted and bool(re.search(r"\b(summar(?:y|iz\w*|is\w*)|overview|whole document|entire (?:document|book)|overall themes)\b", current, re.I))
    chosen = []
    if broad:
        pages = sorted({chunk["page"] for chunk in chunks})
        target_pages = [pages[round(i * (len(pages)-1) / max(limit-1, 1))] for i in range(min(limit, len(pages)))]
        chosen = [next(i for i, chunk in enumerate(chunks) if chunk["page"] == page) for page in target_pages]
    elif wanted:
        # Honor every requested page before filling remaining slots.
        for page in sorted(wanted):
            best = next((i for score, i in ranked if chunks[i]["page"] == page), None)
            if best is not None and len(chosen) < limit:
                chosen.append(best)
        chosen += [i for score, i in ranked if i not in chosen and score > 0][:max(0, limit-len(chosen))]
    else:
        chosen = [i for score, i in ranked if score > 0][:limit]
    if not chosen:
        # Broad summaries receive a sample, never a claim of full coverage.
        chosen = sorted({round(i * (len(chunks)-1) / max(limit-1, 1)) for i in range(min(limit,len(chunks)))})
    return [chunks[i] for i in chosen]
