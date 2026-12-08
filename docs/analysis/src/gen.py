import sys, os
OUT = sys.argv[1]
PAPER, INK, MUTED, ACC, LINK = '#f5f5f5', '#2d3142', '#4f5d75', '#bf4520', '#2e5aa8'
MONO, SANS = "'Geist Mono', monospace", "'Geist', sans-serif"

STY = {
  'focal': ('rgba(191,69,32,0.08)', ACC, 'rgba(191,69,32,0.50)', ACC),
  'back':  ('#ffffff', INK, 'rgba(45,49,66,0.40)', INK),
  'store': ('rgba(45,49,66,0.05)', MUTED, 'rgba(79,93,117,0.50)', MUTED),
  'cloud': ('rgba(45,49,66,0.03)', 'rgba(45,49,66,0.30)', 'rgba(45,49,66,0.22)', '#5a6580'),
  'ext':   ('rgba(79,93,117,0.10)', '#5a6580', 'rgba(90,101,128,0.40)', '#5a6580'),
}

def node(x, y, w, h, tag, name, sub, kind):
    fill, stroke, tstroke, tcol = STY[kind]
    tw = max(28, round((len(tag) * 7 * 0.62 + 10) / 4) * 4)
    cx = x + w / 2
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"/>
<rect x="{x+8}" y="{y+8}" width="{tw}" height="12" rx="2" fill="transparent" stroke="{tstroke}" stroke-width="0.8"/>
<text x="{x+8+tw/2}" y="{y+17}" fill="{tcol}" font-size="7" font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{tag}</text>
<text x="{cx}" y="{y+h/2+4}" fill="{INK}" font-size="12" font-weight="600" font-family="{SANS}" text-anchor="middle">{name}</text>
<text x="{cx}" y="{y+h/2+20}" fill="{MUTED}" font-size="9" font-family="{MONO}" text-anchor="middle">{sub}</text>
'''

def label(cx, y, text, col=MUTED):
    w = round((len(text) * 8 * 0.62 + 0.08 * 8 * len(text) + 10) / 4) * 4
    return f'''<rect x="{cx-w/2}" y="{y}" width="{w}" height="12" rx="2" fill="{PAPER}"/>
<text x="{cx}" y="{y+9}" fill="{col}" font-size="8" font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{text}</text>
'''

def ln(x1, y1, x2, y2, kind='m', dash=False, marker=None):
    col, mk, sw = {'m': (MUTED, 'arrow', 1.2), 'a': (ACC, 'arrow-accent', 1.4), 'l': (LINK, 'arrow-link', 1.2)}[kind]
    d = ' stroke-dasharray="5,4"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{sw}"{d} marker-end="url(#{marker or mk})"/>\n'

def path(d, kind='m'):
    col, mk, sw = {'m': (MUTED, 'arrow', 1.2), 'a': (ACC, 'arrow-accent', 1.4), 'l': (LINK, 'arrow-link', 1.2)}[kind]
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" marker-end="url(#{mk})"/>\n'

def legend(y, x0, items):
    s = f'<line x1="40" y1="{y}" x2="960" y2="{y}" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>\n'
    s += f'<text x="40" y="{y+16}" fill="{MUTED}" font-size="8" font-family="{MONO}" letter-spacing="0.18em">LEGEND</text>\n'
    x = x0
    for kind, text in items:
        if kind in STY:
            fill, stroke, _, _ = STY[kind]
            s += f'<rect x="{x}" y="{y+32}" width="14" height="10" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1"/>\n'
        else:
            k, dash = kind.split(':') if ':' in kind else (kind, '')
            s += ln(x, y + 38, x + 28, y + 38, k, dash == 'd', 'arrow-open' if dash == 'o' else None)
        tx = x + (20 if kind in STY else 36)
        s += f'<text x="{tx}" y="{y+40}" fill="{MUTED}" font-size="8.5" font-family="{SANS}">{text}</text>\n'
        x = tx + len(text) * 5.4 + 28
    return s

def page(slug, eyebrow, h1, title, desc, w, h, body):
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{h1}</title>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&family=Noto+Serif+KR:wght@400&family=Noto+Sans+KR:wght@400;500;600&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Geist','Noto Sans KR',sans-serif;background:{PAPER};color:{INK};min-height:100vh;display:flex;align-items:center;justify-content:center;padding:3rem 2rem}}
.frame{{max-width:1200px;width:100%}}
.diagram-container{{width:100%;overflow-x:auto}}
.eyebrow{{font-family:'Geist Mono',monospace;font-size:.66rem;font-weight:500;letter-spacing:.18em;text-transform:uppercase;color:{MUTED};margin-bottom:.5rem}}
h1{{font-family:'Instrument Serif','Noto Serif KR',serif;font-size:clamp(1.5rem,2.4vw + .75rem,2rem);font-weight:400;letter-spacing:-.02em;line-height:1.15;margin-bottom:1.5rem}}
svg{{width:100%;min-width:{w}px;display:block}}
@media print{{.diagram-container{{overflow-x:visible}}svg{{min-width:0}}}}
</style>
</head>
<body>
<div class="frame">
<p class="eyebrow">{eyebrow} · Diagram Design</p>
<h1>{h1}</h1>
<div class="diagram-container">
<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">
<title id="{slug}-title">{title}</title>
<desc id="{slug}-desc">{desc}</desc>
<defs>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.9" fill="rgba(45,49,66,0.10)"/></pattern>
<marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>
<marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{ACC}"/></marker>
<marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{LINK}"/></marker>
<marker id="arrow-open" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polyline points="0 0, 8 3, 0 6" fill="none" stroke="{MUTED}" stroke-width="1.2"/></marker>
</defs>
<rect width="100%" height="100%" fill="{PAPER}"/>
<rect width="100%" height="100%" fill="url(#dots)" opacity="0.55"/>
{body}</svg>
</div>
</div>
</body>
</html>
'''

# ---------- 1. architecture
b = ''
b += ln(168, 240, 220, 240)
b += ln(380, 240, 464, 240, 'a')
b += path('M 640,224 H 692 Q 700,224 700,216 V 136 Q 700,128 708,128 H 760', 'l')
b += ln(640, 240, 760, 240)
b += path('M 640,256 H 692 Q 700,256 700,264 V 344 Q 700,352 708,352 H 760', 'l')
b += ln(300, 272, 300, 352)
b += ln(552, 272, 552, 352)
b += label(422, 222, 'IPC', ACC)
b += label(664, 164, 'SPAWN', LINK)
b += label(732, 222, 'CLONE')
b += label(664, 304, 'FETCH', LINK)
b += label(340, 306, 'WORKER')
b += label(592, 306, 'MIRROR')
b += node(40, 208, 128, 64, 'EXT', 'Learner', 'Bento window', 'ext')
b += node(220, 208, 160, 64, 'UI', 'React renderer', 'src/ · sandboxed', 'back')
b += node(220, 352, 160, 64, 'RUN', 'Web Workers', 'Pyodide · JS · TS', 'back')
b += node(464, 208, 176, 64, 'MAIN', 'Main process', 'electron/main.cjs', 'focal')
b += node(464, 352, 176, 64, 'DB', 'Local storage', 'bento-store.json', 'store')
b += node(760, 96, 176, 64, 'AI', 'AI CLIs', 'claude · codex · gemini', 'ext')
b += node(760, 208, 176, 64, 'SA', 'Repo analysis', 'atlas.cjs · worker', 'back')
b += node(760, 320, 176, 64, 'NET', 'GitHub · web', 'gh · net.fetch', 'cloud')
b += legend(448, 40, [('focal', 'Focal'), ('back', 'Bento code'), ('store', 'Store'), ('cloud', 'Network'), ('ext', 'External'), ('l', 'Spawn / call out'), ('a', 'Primary path')])
open(os.path.join(OUT, 'architecture.html'), 'w').write(page('architecture', 'Architecture', 'Bento 전체 구조', 'Bento overall architecture',
  'The React renderer talks to the Electron main process over IPC; the main process spawns AI CLIs, analyses repos, reaches GitHub and the web, and stores data locally.', 1000, 520, b))

# ---------- 2. sequence
xs = [128, 352, 584, 816]
s = ''
s += '<rect x="64" y="280" width="832" height="152" rx="4" fill="rgba(45,49,66,0.02)" stroke="rgba(45,49,66,0.22)" stroke-width="1"/>\n'
s += f'<rect x="64" y="280" width="40" height="16" rx="2" fill="{PAPER}" stroke="rgba(45,49,66,0.22)" stroke-width="1"/>\n'
s += f'<text x="84" y="292" fill="{MUTED}" font-size="8" font-family="{MONO}" text-anchor="middle" letter-spacing="0.12em">LOOP</text>\n'
s += f'<text x="112" y="292" fill="{MUTED}" font-size="8" font-family="{MONO}" letter-spacing="0.08em">[EACH NDJSON LINE]</text>\n'
for x in xs:
    s += f'<line x1="{x}" y1="128" x2="{x}" y2="504" stroke="rgba(45,49,66,0.22)" stroke-width="1" stroke-dasharray="3,3"/>\n'
s += f'<rect x="580" y="220" width="8" height="256" fill="rgba(45,49,66,0.06)" stroke="{MUTED}" stroke-width="0.8"/>\n'
s += f'<rect x="812" y="260" width="8" height="64" fill="rgba(45,49,66,0.06)" stroke="{MUTED}" stroke-width="0.8"/>\n'
s += ln(128, 176, 352, 176)
s += ln(352, 216, 580, 216)
s += ln(588, 256, 812, 256, 'l')
s += ln(812, 320, 588, 320, 'm', True)
s += ln(580, 360, 128, 360, 'm', True, 'arrow-open')
s += path('M 128 392 L 164 392 L 164 416 L 132 416')
s += ln(580, 472, 128, 472, 'a')
s += label(240, 160, 'BENTO.ASK()')
s += label(468, 200, 'ASK:START')
s += label(700, 240, 'SPAWN · STDIN', LINK)
s += label(700, 304, 'STREAM-JSON')
s += label(468, 344, 'ASK:CHUNK')
s += label(206, 398, 'APPLYBLOCK')
s += label(468, 456, 'ASK:DONE', ACC)
s += node(56, 72, 144, 56, 'UI', 'useLessons', 'React hook', 'back')
s += node(280, 72, 144, 56, 'IPC', 'preload.cjs', 'window.bento', 'cloud')
s += node(504, 72, 160, 56, 'ASK', 'runModel()', 'ipc/ask.cjs', 'focal')
s += node(744, 72, 144, 56, 'EXT', 'AI CLI', 'tools off', 'ext')
s += legend(520, 40, [('l', 'Spawn'), ('m', 'Call'), ('m:d', 'Return'), ('m:o', 'Async event'), ('a', 'Lesson complete')])
open(os.path.join(OUT, 'lesson-sequence.html'), 'w').write(page('lesson-sequence', 'Sequence', '레슨이 스트리밍되는 순서', 'Lesson streaming sequence',
  'A lesson request goes from the React hook through the preload bridge to runModel, which spawns the AI CLI and streams NDJSON lines back as ask:chunk events until ask:done.', 960, 600, s))

# ---------- 3. MCP bridge
m = ''
m += '<rect x="256" y="80" width="728" height="128" rx="8" fill="rgba(45,49,66,0.02)" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>\n'
m += f'<rect x="592" y="84" width="56" height="12" rx="2" fill="{PAPER}"/>\n'
m += f'<text x="620" y="93" fill="#5a6580" font-size="7" font-family="{MONO}" text-anchor="middle" letter-spacing="0.14em">BENTO</text>\n'
m += ln(200, 144, 280, 144, 'l')
m += ln(456, 144, 536, 144)
m += ln(712, 144, 792, 144, 'a')
m += label(240, 124, 'STDIO MCP', LINK)
m += label(496, 124, 'SOCKET')
m += label(752, 124, 'AGENT:CALL', ACC)
m += node(40, 112, 160, 64, 'EXT', 'Your agent', 'Claude Code · Codex', 'ext')
m += node(280, 112, 176, 64, 'CLI', 'Bento --mcp', 'agent.cjs bridge()', 'back')
m += node(536, 112, 176, 64, 'SRV', 'Running Bento', 'agent.sock · 0600', 'focal')
m += node(792, 112, 168, 64, 'UI', 'useAgentBridge', 'show_lesson · run_code', 'back')
m += legend(232, 40, [('focal', 'Focal'), ('back', 'Bento code'), ('ext', 'External'), ('l', 'MCP over stdio'), ('a', 'Tool call to window')])
open(os.path.join(OUT, 'mcp-bridge.html'), 'w').write(page('mcp-bridge', 'Architecture', '외부 에이전트가 Bento를 쓰는 길 (MCP)', 'Agent to Bento over MCP',
  'An outside agent starts Bento --mcp over stdio; the bridge forwards each tool call through a user-only local socket to the running Bento, whose window runs it.', 1000, 300, m))
