"""
Cleans Dewan Bahasa corpus TXT files by:
  1. Removing the <META> ... <DATA> header block
  2. Removing all <P> paragraph markers
  3. Removing $$$N / $$N page/section markers
  4. Preserving all paragraph text exactly as-is
  5. Separating paragraphs with a single blank line
"""

import re


def clean_corpus_text(text: str) -> str:
    # Strip BOM
    text = text.lstrip('\ufeff')

    # Remove <META> ... <DATA> header
    text = re.sub(r'<META>.*?<DATA>', '', text, flags=re.IGNORECASE | re.DOTALL)

    # Remove $$N / $$$N page markers (whole line)
    text = re.sub(r'^\s*\${2,}\d+\s*$', '', text, flags=re.MULTILINE)

    # Line-by-line cleanup
    lines = text.splitlines()
    result = []

    for line in lines:
        stripped = line.strip()

        # If line is exactly <P>, turn into blank line
        if re.fullmatch(r'<P>', stripped, re.IGNORECASE):
            result.append('')
        else:
            # remove inline <P>
            clean_line = re.sub(r'<P>', '', stripped, flags=re.IGNORECASE).strip()
            result.append(clean_line)

    text = '\n'.join(result)

    # Collapse 3+ blank lines to 1 blank line
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()