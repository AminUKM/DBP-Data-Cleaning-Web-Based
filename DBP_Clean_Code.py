"""
Second-stage normalization:
1. Fix broken lines (words split across lines)
2. Preserve pantun/poem stanzas
3. Remove titles
4. Convert lists to prose
5. Remove metadata blocks
"""

import re


def looks_like_title(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    if re.match(r'^\d+[\.\)]\s', stripped):
        return False
    if re.match(r'^[*\-]\s', stripped):
        return False
    if stripped[-1] in '.,:;?!"\'':
        return False
    if len(stripped) > 80:
        return False
    words = stripped.split()
    return any(w[0].isupper() for w in words if w)


def is_metadata_block_start(line: str) -> bool:
    return bool(re.match(r'^\[a\]', line.strip()))


def is_numbered_item(line: str) -> bool:
    return bool(re.match(r'^\d+[\.\)]\s+\S', line.strip()))


def is_bullet_item(line: str) -> bool:
    return bool(re.match(r'^[*\-]\s+\S', line.strip()))


def strip_list_prefix(line: str) -> str:
    line = re.sub(r'^\d+[\.\)]\s+', '', line.strip())
    line = re.sub(r'^[*\-]\s+', '', line)
    return line.strip()


def detect_pantun_blocks(lines):
    pantun_set = set()
    i = 0
    n = len(lines)

    while i < n:
        if not lines[i].strip():
            i += 1
            continue

        j = i
        while j < n and lines[j].strip():
            j += 1

        block = [l.strip() for l in lines[i:j]]
        block_len = j - i

        if 2 <= block_len <= 8:
            all_short = all(len(l) <= 80 for l in block)
            avg_words = sum(len(l.split()) for l in block) / block_len
            ends_comma = sum(1 for l in block if l.endswith(',') or l.endswith(';'))

            if all_short and avg_words <= 12 and ends_comma >= 1:
                for idx in range(i, j):
                    pantun_set.add(idx)

        i = j

    return pantun_set


def process_text(raw: str) -> str:
    lines_raw = raw.split('\n')

    # Remove trailing metadata block [a]...
    meta_idx = None
    search_start = max(0, len(lines_raw) - 25)

    for idx in range(len(lines_raw) - 1, search_start - 1, -1):
        if is_metadata_block_start(lines_raw[idx]):
            meta_idx = idx
            break

    if meta_idx is not None:
        lines_raw = lines_raw[:meta_idx]

    # trim trailing blank lines
    while lines_raw and not lines_raw[-1].strip():
        lines_raw.pop()

    # fix broken words
    text = '\n'.join(lines_raw)
    text = re.sub(r'([A-Za-z])\n([a-z])', r'\1 \2', text)

    lines = text.split('\n')

    # detect pantun
    pantun_set = detect_pantun_blocks(lines)

    output_paragraphs = []
    i = 0
    n = len(lines)

    while i < n:
        if not lines[i].strip():
            output_paragraphs.append('')
            i += 1
            continue

        j = i
        while j < n and lines[j].strip():
            j += 1

        block_lines = lines[i:j]
        block_indices = list(range(i, j))

        # preserve pantun
        if any(idx in pantun_set for idx in block_indices):
            output_paragraphs.append('\n'.join(l.rstrip() for l in block_lines))
            i = j
            continue

        stripped_block = [l.strip() for l in block_lines]

        # list handling
        has_list = any(is_numbered_item(l) or is_bullet_item(l) for l in stripped_block)

        if has_list:
            header = []
            items = []

            for l in stripped_block:
                if not l:
                    continue
                if is_numbered_item(l) or is_bullet_item(l):
                    items.append(strip_list_prefix(l))
                elif not items:
                    header.append(l)
                else:
                    items[-1] += ' ' + l

            if items:
                if len(items) == 1:
                    prose = items[0]
                    if not prose.endswith('.'):
                        prose += '.'
                elif len(items) == 2:
                    prose = items[0] + ' dan ' + items[1] + '.'
                else:
                    prose = ', '.join(items[:-1]) + ', dan ' + items[-1] + '.'

                if header:
                    h = ' '.join(header)
                    combined = h + ' ' + prose if h.endswith('.') else h + ' ialah ' + prose
                else:
                    combined = prose

                output_paragraphs.append(combined)
            else:
                output_paragraphs.append(' '.join(stripped_block))

            i = j
            continue

        # remove titles
        if len(stripped_block) == 1 and looks_like_title(stripped_block[0]):
            i = j
            continue

        # normal paragraph
        para = ' '.join(l for l in stripped_block if l)
        para = re.sub(r'  +', ' ', para)
        output_paragraphs.append(para)

        i = j

    result = '\n'.join(output_paragraphs)
    result = re.sub(r'\n{3,}', '\n\n', result)
    return result.strip() + '\n'