import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')

def fix_literal_newlines(src):
    result = []; i = 0; n = len(src)
    while i < n:
        c = src[i]
        if src[i:i+3] in ('"""', "'''"):
            q3 = src[i:i+3]; end = src.find(q3, i+3)
            if end == -1: result.append(src[i:]); break
            result.append(src[i:end+3]); i = end+3; continue
        if c in ('"', "'"):
            q = c; result.append(q); i += 1
            while i < n:
                ch = src[i]
                if ch == '\\': result.append(src[i:i+2]); i += 2
                elif ch == q: result.append(q); i += 1; break
                elif ch == '\n': result.append('\\n'); i += 1
                else: result.append(ch); i += 1
            continue
        result.append(c); i += 1
    return ''.join(result)

def remove_ax_set_title(src):
    result = []; i = 0; n = len(src)
    while i < n:
        match = re.search(r'ax\.set_title\s*\(', src[i:])
        if not match:
            result.append(src[i:]); break
        abs_start = i + match.start()
        line_start = abs_start
        while line_start > 0 and src[line_start - 1] != '\n':
            line_start -= 1
        result.append(src[i:line_start])
        j = abs_start + len(match.group())
        depth = 1; in_s = False; in_d = False
        while j < n and depth > 0:
            c = src[j]
            if in_s:
                if c == '\\': j += 2; continue
                elif c == "'": in_s = False
            elif in_d:
                if c == '\\': j += 2; continue
                elif c == '"': in_d = False
            else:
                if c == "'": in_s = True
                elif c == '"': in_d = True
                elif c == '(': depth += 1
                elif c == ')':
                    depth -= 1
                    if depth == 0: j += 1; break
            j += 1
        if j < n and src[j] == '\n': j += 1
        i = j
    return ''.join(result)

def transform(src):
    src = fix_literal_newlines(src)
    src = remove_ax_set_title(src)
    src = re.sub(r',\s*fontweight=[\'\"](bold)[\'\"]', '', src)
    src = re.sub(r'ax\.grid\(True[^)]*\)', 'ax.grid(False)', src)
    src = re.sub(
        r'^(\s*)(plt\.savefig\s*\()',
        r'\1_apply_usp_style(fig)\n\1plt.tight_layout()\n\1\2',
        src, flags=re.MULTILINE
    )
    def set_dpi(m):
        call = m.group(0)
        if 'dpi=' in call:
            return re.sub(r'dpi=\d+', 'dpi=200', call)
        return re.sub(r'(bbox_inches=)', r'dpi=200, \1', call)
    src = re.sub(r'plt\.savefig\s*\([^)]+\)', set_dpi, src)
    return src

with open('thesis_analysis_pt_executed.ipynb', 'r', encoding='utf-8') as f:
    orig = json.load(f)
with open('thesis_analysis_pt_formatted.ipynb', 'r', encoding='utf-8') as f:
    fmt = json.load(f)

filtered = [c for c in fmt['cells']
            if 'fig44' not in ''.join(c['source']) and 'fig45' not in ''.join(c['source'])]
fmt['cells'] = filtered

new_cells = []
for ci in [75, 76]:
    cell = dict(orig['cells'][ci])
    src = ''.join(cell['source'])
    new_src = transform(src)
    try:
        compile(new_src, f'cell_{ci}', 'exec')
        print(f'Cell {ci}: compile OK')
    except SyntaxError as e:
        print(f'Cell {ci}: SyntaxError at {e.lineno}: {e.msg}')
    cell['source'] = [new_src]
    cell['outputs'] = []
    cell['execution_count'] = None
    new_cells.append(cell)

insert_pos = next(i for i, c in enumerate(fmt['cells'])
                  if '26.3' in ''.join(c['source']) and 'fig33' in ''.join(c['source'])) + 1
fmt['cells'] = fmt['cells'][:insert_pos] + new_cells + fmt['cells'][insert_pos:]

with open('thesis_analysis_pt_formatted.ipynb', 'w', encoding='utf-8') as f:
    json.dump(fmt, f, ensure_ascii=False, indent=1)

print(f'Done. Formatted notebook: {len(fmt["cells"])} cells')
for ci in [insert_pos-1, insert_pos, insert_pos+1]:
    src = ''.join(fmt['cells'][ci]['source'])
    print(f'  Cell {ci}: set_title={bool(re.search("ax.set_title", src))}, grid={"grid(True" in src}, style={"_apply_usp_style" in src} | {src[:55]}')
