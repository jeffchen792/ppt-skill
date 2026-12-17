"""Build the offline visual picker or apply an explicit vocabulary selection."""
import argparse
import base64
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'references'
PROFILE = REF / 'design-preferences.md'
START, END = '<!-- choices -->', '<!-- /choices -->'
LABELS = {'prefer': '偏好', 'avoid': '避開'}


def catalog():
    cases = {}
    known = set()
    for line in (REF / 'visual-vocabulary.md').read_text(encoding='utf8').splitlines():
        if not re.match(r'^\| [A-I] \|', line):
            continue
        key, name, desc, *link = (x.strip() for x in line.strip('|').split('|'))
        if link:
            title, url = re.fullmatch(r'\[(.+)\]\((https://.+)\)', link[0]).groups()
            cases[key] = dict(kind=name, title=desc, source=title, url=url, options={})
        else:
            if name in known:
                raise ValueError('重複的語彙 ' + name)
            known.add(name)
            cases[key]['options'][name] = desc
    if len(cases) != 9 or any(len(case['options']) != 3 for case in cases.values()):
        raise ValueError('請核對詞典、案例和選項的對應')
    return cases


def read_profile(text, options):
    before, body = text.split(START)
    body, after = body.split(END)
    selected = {}
    for line in body.strip().splitlines():
        if line == '尚未選樣。未標記代表沒有表態。':
            continue
        label, name, _ = line.removeprefix('- ').split('｜', 2)
        if name not in options:
            raise ValueError('請先核對原有偏好 ' + name)
        selected[name] = {v: k for k, v in LABELS.items()}[label]
    return before, selected, after


def apply_changes(data, options, selected):
    if not isinstance(data, dict) or set(data) != {'version','prefer','avoid','clear'} or data['version'] != 1:
        raise ValueError('選樣格式或版本不相符')
    result = selected.copy()
    seen = set()
    for tag in ('prefer', 'avoid', 'clear'):
        if not isinstance(data[tag], list):
            raise ValueError('選項必須是清單')
        for name in data[tag]:
            if not isinstance(name, str) or name not in options or name in seen:
                raise ValueError('無法辨識或重複的語彙 ' + str(name))
            seen.add(name)
            if tag == 'clear':
                result.pop(name, None)
            else:
                result[name] = tag
    if not seen:
        raise ValueError('沒有選擇要更新的項目')
    return result


def build(path, cases, selected):
    source = (ROOT / 'assets/vocabulary.html').read_text(encoding='utf8')
    for name in ('glass-room', 'rugby'):
        data = (ROOT / 'assets' / (name + '.jpg')).read_bytes()
        source = source.replace('@'+name+'@', 'data:image/jpeg;base64,' + base64.b64encode(data).decode())
    payload = json.dumps(dict(cases=cases, initial=selected), ensure_ascii=False).replace('<',r'\u003c')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.replace('@catalog@', payload), encoding='utf8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--build', type=Path)
    group.add_argument('--apply', type=Path)
    args = parser.parse_args()
    cases = catalog()
    options = {key: text for item in cases.values() for key,text in item['options'].items()}
    before, selected, after = read_profile(PROFILE.read_text(encoding='utf8'), options)
    if args.apply:
        data = json.loads(args.apply.read_text(encoding='utf8'))
        updated = apply_changes(data, options, selected)
        rows = []
        for key in options:
            if key in updated:
                action = options[key] if updated[key] == 'prefer' else '除非本次明確指定，否則避開。'
                rows.append(f'- {LABELS[updated[key]]}｜{key}｜{action}')
        content = '\n'.join(rows) or '尚未選樣。未標記代表沒有表態。'
        output = before + START + '\n' + content + '\n' + END + after
        tmp = PROFILE.with_suffix('.md.tmp')
        tmp.write_text(output, encoding='utf8')
        tmp.replace(PROFILE)
        print(content)
    else:
        build(args.build, cases, selected)
        print(args.build)


if __name__ == '__main__':
    main()
