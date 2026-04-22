import json, re, sys

sys.stdout.reconfigure(encoding='utf-8')

INPUT_NB  = 'thesis_analysis_pt_executed.ipynb'
OUTPUT_NB = 'thesis_analysis_pt_formatted.ipynb'

STYLE_FUNC = '''
import matplotlib
try:
    matplotlib.rcParams['font.family'] = 'Arial'
except Exception:
    pass
matplotlib.rcParams['axes.grid']        = False
matplotlib.rcParams['axes.facecolor']   = 'white'
matplotlib.rcParams['figure.facecolor'] = 'white'
matplotlib.rcParams['axes.edgecolor']   = 'black'
matplotlib.rcParams['axes.linewidth']   = 1.5
matplotlib.rcParams['axes.titlesize']   = 11
matplotlib.rcParams['axes.labelsize']   = 11
matplotlib.rcParams['xtick.labelsize']  = 10
matplotlib.rcParams['ytick.labelsize']  = 10
matplotlib.rcParams['legend.fontsize']  = 10
matplotlib.rcParams['figure.dpi']       = 150

def _apply_usp_style(fig):
    fig.patch.set_facecolor('white')
    for ax in fig.get_axes():
        ax.set_facecolor('white')
        ax.grid(False)
        if hasattr(ax, 'set_theta_direction'):
            continue
        for sp in ['top', 'right']:
            ax.spines[sp].set_visible(False)
        for sp in ['bottom', 'left']:
            ax.spines[sp].set_visible(True)
            ax.spines[sp].set_color('black')
            ax.spines[sp].set_linewidth(1.5)
        for txt in [ax.title, ax.xaxis.label, ax.yaxis.label]:
            if txt.get_text():
                txt.set_fontsize(min(txt.get_fontsize(), 11))
                txt.set_color('black')
        ax.tick_params(colors='black', labelsize=10)
        leg = ax.get_legend()
        if leg:
            for ltext in leg.get_texts():
                ltext.set_fontsize(10)
                ltext.set_color('black')
'''


def remove_suptitle(src: str) -> str:
    result = []
    i = 0
    n = len(src)

    while i < n:
        match = re.search(r'fig\.suptitle\s*\(', src[i:])
        if not match:
            result.append(src[i:])
            break

        call_start_in_rest = match.start()
        abs_call_start = i + call_start_in_rest

        line_start = abs_call_start
        while line_start > 0 and src[line_start - 1] != '\n':
            line_start -= 1

        prefix = src[line_start:abs_call_start]
        if prefix.strip() != '':
            result.append(src[i:abs_call_start])
        else:
            result.append(src[i:line_start])

        j = abs_call_start + len(match.group())
        depth = 1
        in_single = False
        in_double = False
        in_triple_single = False
        in_triple_double = False

        while j < n and depth > 0:
            c = src[j]
            if in_triple_single:
                if src[j:j+3] == "'''":
                    in_triple_single = False
                    j += 3
                    continue
            elif in_triple_double:
                if src[j:j+3] == '"""':
                    in_triple_double = False
                    j += 3
                    continue
            elif in_single:
                if c == '\\':
                    j += 2
                    continue
                elif c == "'":
                    in_single = False
            elif in_double:
                if c == '\\':
                    j += 2
                    continue
                elif c == '"':
                    in_double = False
            else:
                if src[j:j+3] == "'''":
                    in_triple_single = True
                    j += 3
                    continue
                elif src[j:j+3] == '"""':
                    in_triple_double = True
                    j += 3
                    continue
                elif c == "'":
                    in_single = True
                elif c == '"':
                    in_double = True
                elif c == '(':
                    depth += 1
                elif c == ')':
                    depth -= 1
                    if depth == 0:
                        j += 1
                        break
            j += 1

        if j < n and src[j] == '\n':
            j += 1

        i = j

    return ''.join(result)


def patch_set_title(src: str) -> str:
    src = re.sub(r",\s*fontweight=['\"]bold['\"]", '', src)
    src = re.sub(r"fontweight=['\"]bold['\"]\s*,\s*", '', src)
    return src


def insert_style_before_savefig(src: str) -> str:
    src = re.sub(
        r'^(\s*)(plt\.savefig\s*\()',
        r'\1_apply_usp_style(fig)\n\1plt.tight_layout()\n\1\2',
        src,
        flags=re.MULTILINE
    )
    def set_dpi(m):
        call = m.group(0)
        if 'dpi=' in call:
            call = re.sub(r'dpi=\d+', 'dpi=200', call)
        else:
            call = re.sub(r'(bbox_inches=)', r'dpi=200, \1', call)
            if 'dpi=' not in call:
                call = re.sub(r'\)', ', dpi=200)', call, count=1)
        return call
    src = re.sub(r'plt\.savefig\s*\([^)]+\)', set_dpi, src)
    return src


def fix_literal_newlines_in_strings(src: str) -> str:
    result = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if src[i:i+3] in ('"""', "'''"):
            q3 = src[i:i+3]
            end = src.find(q3, i + 3)
            if end == -1:
                result.append(src[i:])
                break
            result.append(src[i:end + 3])
            i = end + 3
            continue
        if c in ('"', "'"):
            q = c
            result.append(q)
            i += 1
            while i < n:
                ch = src[i]
                if ch == '\\':
                    result.append(src[i:i+2])
                    i += 2
                elif ch == q:
                    result.append(q)
                    i += 1
                    break
                elif ch == '\n':
                    result.append('\\n')
                    i += 1
                elif ch == '\r':
                    result.append('\\r')
                    i += 1
                else:
                    result.append(ch)
                    i += 1
            continue
        result.append(c)
        i += 1
    return ''.join(result)


def transform_cell(src: str) -> str:
    src = fix_literal_newlines_in_strings(src)
    src = remove_suptitle(src)
    src = patch_set_title(src)
    src = insert_style_before_savefig(src)
    return src


with open(INPUT_NB, 'r', encoding='utf-8') as f:
    nb = json.load(f)

injected = False
for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        src = ''.join(cell['source'])
        if 'import' in src and not injected:
            new_src = src + '\n\n' + STYLE_FUNC
            cell['source'] = [new_src]
            injected = True
            break

for cell in nb['cells']:
    if cell['cell_type'] != 'code':
        continue
    src = ''.join(cell['source'])
    fixed = fix_literal_newlines_in_strings(src)
    if fixed != src:
        cell['source'] = [fixed]

transformed = 0
for cell in nb['cells']:
    if cell['cell_type'] != 'code':
        continue
    src = ''.join(cell['source'])
    if 'savefig' not in src:
        continue
    new_src = transform_cell(src)
    cell['source'] = [new_src]
    cell['outputs'] = []
    cell['execution_count'] = None
    transformed += 1

print(f"Transformed {transformed} figure cells")

errors = 0
for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] != 'code':
        continue
    src = ''.join(cell['source'])
    try:
        compile(src, f'cell_{i}', 'exec')
    except SyntaxError as e:
        print(f'  SyntaxError in cell {i} at line {e.lineno}: {e.msg}')
        lines = src.split('\n')
        if e.lineno:
            start = max(0, e.lineno - 3)
            end = min(len(lines), e.lineno + 2)
            for j, ln in enumerate(lines[start:end], start + 1):
                print(f'    {j}: {repr(ln)}')
        errors += 1

if errors == 0:
    print("All cells compile OK")
else:
    print(f"{errors} syntax error(s) found")

with open(OUTPUT_NB, 'w', encoding='utf-8') as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

print(f"Saved: {OUTPUT_NB}")
