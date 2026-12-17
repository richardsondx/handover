"""Render the README illustrations from the site's local artwork and type."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ASSETS = (ROOT / 'website/public/assets').as_uri()
OUT = ROOT / 'docs/images'
STYLE = """
@font-face{font-family:Manrope;src:url(fonts/sans.woff2)}
@font-face{font-family:Plex;src:url(fonts/mono.woff2)}
*{box-sizing:border-box}body{margin:0;color:#102837;font:700 20px Manrope}
section{position:relative;width:960px;overflow:hidden}
header{display:flex;align-items:center;gap:15px;font:16px Plex;letter-spacing:1.6px;
text-transform:uppercase;color:#af3419}
header img{width:45px}
.hero{height:328px;padding:62px 44px;background:linear-gradient(98deg,#ffefd4 1%,#ffefd4ed 39%,transparent 68%),url(alpine.webp) center bottom/cover}
h1{font:800 101px/1 Manrope;letter-spacing:-.082em;margin:16px 0 0 -5px}
.hero .craft{width:415px;position:absolute;top:42px;right:32px;transform:rotate(-4deg)}
.fleet{height:608px;color:#fff7e6;background:linear-gradient(90deg,#031c3c99,#031c3c22),url(night.webp) center bottom/cover}
.fleet header{color:#ffd492;position:absolute;left:38px;top:30px}
h2{position:absolute;left:36px;top:58px;font:800 44px/1.1 Manrope;letter-spacing:-.055em;margin:0}
svg{position:absolute;inset:0}
.node{position:absolute;left:34px;top:283px;text-align:center;background:#fff2da;color:#102837;border-radius:12px;padding:18px}
small{font:16px Plex;display:block;letter-spacing:1px;color:#a03417;margin-bottom:4px}
.row{position:absolute;left:289px;display:flex;gap:16px;align-items:center;height:78px}
.row img{width:130px}
.pr{width:438px;height:72px;background:#07233ef5;display:flex;align-items:center;justify-content:space-between;
border:1px solid #93c2da88;border-radius:9px;padding:0 16px;font-size:20px}
.pr small{color:#b9d6e7;font-size:15px;margin:0}
b{font:17px Plex;color:#a4f1dc}
.held{border-color:#ffaf86;background:#59251ff5}.held b,.held small{color:#ffcfaa}
footer{position:absolute;bottom:0;width:100%;font-size:19px;text-align:center;background:#061e36eb;padding:15px}
.logo,.icon{display:flex;align-items:center;justify-content:center;background:#fff7e6;gap:28px;height:256px;width:820px}
.logo img{width:120px}.logo h1{margin:0}.icon{width:256px}.icon img{width:170px}
"""


def fleet():
    paths, rows = [], []
    for i, task in enumerate(['Update setup docs', 'Fix lint warning', 'Remove old helper',
                              'Fix import order', 'Update API example']):
        y = 171 + i * 80
        paths.append(f'<path d="M190 331 C247 331 218 {y} 290 {y}"/>')
        status = 'Fail → Hold' if i == 2 else 'Pass → Review'
        rows.append(f'<div class="row" style="top:{y-39}px"><img src="ship.webp">'
                    f'<div class="pr {"held" if i == 2 else ""}"><div><small>PR 0{i+1}</small>'
                    f'{task}</div><b>{status}</b></div></div>')
    return f"""
    <section class="fleet">
    <header>Fleet &nbsp; / &nbsp; Five-PR pilot</header>
    <h2>One backlog. Five agents in parallel.</h2>
    <svg width="960" height="608" fill="none" stroke="#ffd492" stroke-width="2.5">
    {''.join(paths)}</svg>
    <div class="node"><small>COORDINATOR</small>Assign 5 fixes</div>
    {''.join(rows)}
    <footer>Each agent works in its own Git worktree. PR 03 waits for verification while the others move on.</footer>
    </section>"""


def render():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        page = browser.new_page(device_scale_factor=2)
        page.goto((ROOT / 'website/public/index.html').as_uri())
        scenes = {
            'hero': '''<section class="hero">
            <header><img src="wing.svg">Supervised agent orchestration</header>
            <h1>Handover</h1><img class="craft" src="ship.webp"></section>''',
            'logo': '<section class="logo"><img src="wing.svg"><h1>Handover</h1></section>',
            'icon': '<section class="icon"><img src="wing.svg"></section>',
            'fleet': fleet(),
        }
        for name, markup in scenes.items():
            page.set_content(f'<base href="{ASSETS}/"><style>{STYLE}</style>{markup}')
            page.evaluate('document.fonts.ready')
            assert page.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)')
            filename = 'fleet-route' if name == 'fleet' else 'handover-' + name
            page.locator('section').screenshot(path=OUT / (filename + '.png'))
        browser.close()


if __name__ == '__main__':
    render()
