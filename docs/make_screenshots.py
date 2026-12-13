"""Regenerates the pictures in docs/ from invented sample data (no real information).
Run: python3 docs/make_screenshots.py   (needs: pip install playwright pillow && playwright install chromium)"""
import http.server, threading, functools, json, os, sys, tempfile, shutil
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
sys.path.insert(0, os.path.join(root, 'tests'))
import mock_google as m

d = m.d
ROWS = [m.HEAD,
 ['1','expiry','Passport','Passports',d(20),'','','','','https://drive.google.com/file/d/abcdefghij12345','Passport no. P00000001','',''],
 ['2','expiry','Driver license','Licenses',d(75),'','','','','','License no. D0000001','',''],
 ['3','expiry','Car insurance','Vehicles',d(210),'','','','','','Policy no. CI-0001','',''],
 ['4','expiry','Health insurance','Insurance',d(-4),'','','','','','Member ID H-0001','',''],
 ['5','bill','Electric','Home',d(5),'84.20','monthly','','','','','',''],
 ['6','bill','Internet','Home',d(12),'60','monthly','','','','','',''],
 ['7','bill','Rent','Home',d(18),'1450','monthly','','','','','',''],
 ['8','pay','Paycheck','Paychecks',d(-3),'','','3200','2465.10','','','',''],
 ['9','pay','Paycheck','Paychecks',d(-17),'','','3200','2465.10','','','',''],
 ['10','doc','Birth certificate','Certificates','','','','','','https://drive.google.com/file/d/abcdefghij12345','Certificate no. 000-0000','',''],
 ['11','doc','Social Security card','Tax','','','','','','','Card no. 000-00-0000','',''],
 ['12','doc','Vehicle title','Vehicles','','','','','','','Title no. VT-0001','','']]
INIT = m.INIT.replace(json.dumps(m.ROWS), json.dumps(ROWS))
assert json.dumps(ROWS) in INIT
INIT += "localStorage.setItem('lam_tok',JSON.stringify({v:3,access:'A',refresh:'R',exp:Date.now()+3e6}));localStorage.setItem('lam_sheetId',JSON.stringify('SHEET1234567890123456789'));"

tmp = tempfile.mkdtemp(); shutil.copytree(os.path.join(root, 'www'), tmp, dirs_exist_ok=True)
open(os.path.join(tmp, 'config.js'), 'w').write("window.LA_CONFIG={clientId:'123456789-sample.apps.googleusercontent.com'};")
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=tmp); H.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/index.html'
out = []
def shot(pg, name, title):
    pg.wait_for_timeout(200); f = os.path.join(here, f'{name}.png'); pg.screenshot(path=f); out.append((title, f))
with sync_playwright() as p:
    b = p.chromium.launch(); V = {'width': 390, 'height': 780}
    pg = b.new_page(viewport=V, device_scale_factor=2); pg.goto(url); shot(pg, 'signin', 'Sign in'); pg.close()
    pg = b.new_page(viewport=V, device_scale_factor=2); pg.add_init_script(INIT); pg.goto(url); pg.wait_for_selector('text=Electric')
    shot(pg, 'home', 'Home')
    for tab, name, title in [('IDs','ids','IDs & policies'),('Bills','bills','Bills'),('Pay','pay','Pay'),('Vault','vault','Vault')]:
        pg.click(f'nav >> text={tab}'); shot(pg, name, title)
    pg.click('nav >> text=Search'); pg.fill('main input', 'passport'); pg.press('main input', 'Enter'); pg.wait_for_selector('text=Passport scan.pdf'); shot(pg, 'search', 'Search + download')
    b.close()
shutil.rmtree(tmp)
# overview strip
ims = [Image.open(f) for _, f in out]; w, h = ims[0].size; sc = 0.42; tw, th = int(w*sc), int(h*sc); pad = 28; lab = 36
W = pad + (tw + pad) * len(ims); img = Image.new('RGB', (W, th + lab + pad*2), (32, 28, 43)); dr = ImageDraw.Draw(img)
for i, ((t, _), im) in enumerate(zip(out, ims)):
    x = pad + i*(tw + pad); img.paste(im.resize((tw, th), Image.LANCZOS), (x, pad + lab)); dr.text((x, pad + 10), t, fill=(236, 232, 245))
img.save(os.path.join(here, 'overview.png')); print('wrote', [os.path.basename(f) for _, f in out] + ['overview.png'])
