"""Check anonymized wiki notes for case identifiers.

Usage: python3 scripts/check_wiki_leaks.py [IDENTIFIERS_FILE] [NOTES_DIR]

Exit codes: 0 = no match, 1 = match found, 2 = the check could not run.
Text is compared after NFKC normalization and case folding, ignoring
whitespace, so full-width/half-width variants and line breaks do not hide a match.
"""

import sys
import unicodedata
from pathlib import Path


def normalize(text):
    folded = unicodedata.normalize("NFKC", text).casefold()
    folded = unicodedata.normalize("NFKC", folded)
    return "".join(ch for ch in folded if not ch.isspace())


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    return 2


def main(argv):
    ids_path = Path(argv[1] if len(argv) > 1 else "output/.identifiers.txt")
    notes_dir = Path(argv[2] if len(argv) > 2 else "output/05_wiki_notes")

    if not notes_dir.is_dir():
        return fail(f"notes directory not found: {notes_dir}")
    try:
        lines = ids_path.read_text(encoding="utf-8-sig").splitlines()
        notes = sorted(p for p in notes_dir.rglob("*") if p.is_file() and p.name != ".DS_Store")
        texts = {p: p.read_text(encoding="utf-8") for p in notes}
    except (OSError, UnicodeDecodeError) as error:
        return fail(f"cannot read input: {error}")

    terms = {normalize(line): line.strip() for line in lines if normalize(line)}
    if not terms:
        return fail(f"no identifiers listed in {ids_path}")
    if not notes:
        return fail(f"no notes found in {notes_dir}")

    found = False
    for path in notes:
        name = normalize(str(path.relative_to(notes_dir)))
        body = ""
        line_of = []
        for number, line in enumerate(texts[path].splitlines(), 1):
            part = normalize(line)
            body += part
            line_of += [number] * len(part)
        for key, term in terms.items():
            if key in name:
                found = True
                print(f"{path}: file name contains: {term}")
            start = body.find(key)
            while start != -1:
                found = True
                print(f"{path}:{line_of[start]}: {term}")
                start = body.find(key, start + 1)

    print(f"checked {len(notes)} notes against {len(terms)} identifiers: {'MATCH FOUND' if found else 'no match'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
