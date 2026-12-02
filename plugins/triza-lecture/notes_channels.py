"""Split student narration from production cues. Unknown markup needs a human edit."""
import re

ROLE = re.compile(r'(讲者|导演|Agent)[：:｜|]\s*(.+)', re.I)
PAUSE = re.compile(r'停\s*(\d+(?:\.\d+)?)\s*(?:s|秒)', re.I)
PROSODY = re.compile(r'【(重|升|降|平|快|慢|连|断)[｜|]([^【】]*)】')

def split_notes(text, page):
    speech, cues = [], []
    for line_no, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        where = f'P{page:02} line {line_no}'
        # Delivery marks wrap spoken words. Keep anchors in the original spoken paragraph.
        if PROSODY.search(line) and not re.match(r'^【(?:讲者|导演|Agent)[：:｜|]', line, re.I):
            pieces = []
            last = offset = 0
            for mark in PROSODY.finditer(line):
                prefix = line[last:mark.start()]
                term = mark[2]
                pieces.extend((prefix, term))
                offset += len(prefix)
                cues.append(dict(role="讲者", instruction=mark[1], term=term,
                                 before_paragraph=len(speech), char_offset=offset))
                offset += len(term)
                last = mark.end()
            line = ''.join(pieces) + line[last:]
            if not line:
                continue
        if '【' not in line and '】' not in line:
            if re.match(r'^(讲者|导演|Agent)\s*[:：｜|]', line, re.I):
                raise ValueError(f'{where}: enclose the complete direction in brackets')
            speech.append(line)
            continue
        block = re.fullmatch(r'【([^【】]+)】', line)
        match = ROLE.fullmatch(block[1]) if block else None
        if not match:
            raise ValueError(f'{where}: split narration and role-labelled cues onto separate lines')
        role, instruction = match.groups()
        if re.search(r'(一定要念|补一句|只说一句|问一句|要问|请说|台词)[：:｜|]', instruction):
            raise ValueError(f'{where}: move spoken words outside the cue')
        cue = dict(role=role, instruction=instruction, before_paragraph=len(speech))
        pause = PAUSE.fullmatch(instruction.strip())
        if role.lower() == 'agent' and instruction.startswith('停'):
            if not pause:
                raise ValueError(f'{where}: specify a timed pause in seconds')
            cue['silence_seconds'] = float(pause[1])
        cues.append(cue)
    return '\n'.join(speech), cues

