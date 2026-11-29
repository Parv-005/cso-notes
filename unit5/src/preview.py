"""python3 preview.py parts/04_booth.html [...]  -> .preview/prev.png   (THEME=dark, H=height)"""
import sys, os, subprocess
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
args = sys.argv[1:]
sys.argv = sys.argv[:1]
import build  # noqa: E402
S = os.path.join(BASE, '.preview')
os.makedirs(S, exist_ok=True)
css = open(os.path.join(BASE, 'style.css'), encoding='utf-8').read()
theme = os.environ.get('THEME', 'light')
body = ''.join(open(os.path.join(BASE, a), encoding='utf-8').read() for a in args)
body = build.expand(body)
html = (f'<html data-theme="{theme}"><head><meta charset=utf-8><style>{css} body{{padding:20px;max-width:1000px}}'
        f' .pyq details{{}} </style></head><body><main class="content" style="margin-left:0">{body}</main>'
        f'<script>document.querySelectorAll("details").forEach(d=>d.open=true)</script></body></html>')
open(f'{S}/prev.html', 'w', encoding='utf-8').write(html)
h = int(os.environ.get('H', 1400))
out = os.environ.get('OUT', 'prev')
subprocess.run(['chromium', '--headless', '--disable-gpu', '--hide-scrollbars', f'--window-size=1040,{h}',
                f'--screenshot={S}/{out}.png', f'file://{S}/prev.html'], capture_output=True)
print('ok', f'{S}/{out}.png')
