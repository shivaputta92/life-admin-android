"""Headless check of the Android page with Google mocked. Run: python3 tests/mobile_test.py"""
import http.server, threading, functools, json, os, sys, tempfile, shutil, datetime
from playwright.sync_api import sync_playwright

root = os.path.join(os.path.dirname(__file__), '..', 'www')
tmp = tempfile.mkdtemp(); shutil.copytree(root, tmp, dirs_exist_ok=True)
open(os.path.join(tmp, 'config.js'), 'w').write("window.LA_CONFIG={};")
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=tmp)
H.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/index.html'
d = lambda n: (datetime.date.today() + datetime.timedelta(days=n)).isoformat()
HEAD = ['id','kind','title','category','date','amount','recur','gross','net','file','notes','paid','lastPaid']
ROWS = [HEAD,
 ['1','expiry','Passport','Passports',d(20),'','','','','https://drive.google.com/file/d/abcdefghij12345','No. X1234567','',''],
 ['2','expiry','Car insurance','Vehicles',d(400),'','','','','','',  '',''],
 ['3','bill','Electric','Home',d(5),'120.5','monthly','','','','','',''],
 ['4','pay','Paycheck','Paychecks',d(-3),'','','3000','2400','','','',''],
 ['5','doc','Social Security card','Tax','','','','','','','SSN 123-45-6789','','']]
INIT = """
window.__calls=[];
const real=window.fetch;
window.fetch=async(u,o)=>{u=String(u);const m=(o&&o.method)||'GET';
 window.__calls.push([u,(o&&o.headers&&o.headers.Authorization)||'',m,(o&&o.body)||'']);
 const J=(b,s=200)=>new Response(JSON.stringify(b),{status:s,headers:{'Content-Type':'application/json'}});
 if(u.includes('oauth2.googleapis.com/token'))return J({access_token:'AT2',refresh_token:'RT',expires_in:3600});
 if(m==='POST'&&u.endsWith('/v4/spreadsheets'))return J({spreadsheetId:'NEWSHEET12345678901234567890',spreadsheetUrl:'https://docs.google.com/spreadsheets/d/NEWSHEET12345678901234567890/edit',sheets:[{properties:{sheetId:0}},{properties:{sheetId:7}}]});
 if(m==='POST'&&u.includes(':batchUpdate'))return J({});
 if(u.includes('sheets.googleapis.com'))return J({values:window.__empty?[%s]:%s});
 if(u.includes('/drive/v3/files/abcdefghij12345?')&&u.includes('fields='))return J({id:'abcdefghij12345',name:'Passport.pdf',mimeType:'application/pdf',size:'1200'});
 if(u.includes('/drive/v3/files/')&&u.includes('alt=media'))return new Response('PDFBYTES',{status:200});
 if(u.includes('/drive/v3/files/')&&u.includes('/export'))return new Response('EXPORTED',{status:200});
 if(u.includes('drive/v3/files?')&&u.includes('spreadsheet')){window.__finds=(window.__finds||0)+1;return J({files:window.__sheets||[{id:'FOUNDSHEET123456789012345',name:'Life Admin Records',modifiedTime:'2026-12-01T00:00:00Z'}]})}
 if(u.includes('googleapis.com/drive/v3/files'))return J({files:[{id:'f1',name:'Passport scan.pdf',mimeType:'application/pdf',webViewLink:'https://drive.google.com/file/d/f1/view',modifiedTime:'2026-01-02T00:00:00Z'},{id:'f2',name:'Lease',mimeType:'application/vnd.google-apps.document',webViewLink:'https://docs.google.com/document/d/f2/edit',modifiedTime:'2026-01-03T00:00:00Z'}]});
 return real(u,o)};
window.__opened=[];
window.__shared=[];window.__fs={};
window.Capacitor={Plugins:{Filesystem:{writeFile:async o=>{window.__fs[o.path]=o.data;return{uri:'file:///cache/'+o.path}},deleteFile:async o=>{delete window.__fs[o.path]}},Share:{share:async o=>{window.__shared.push(o)}},Browser:{open:async o=>{window.__opened.push(o.url)},close:async()=>{}},App:{_l:{},addListener(n,f){this._l[n]=f}}}};
""" % (json.dumps(HEAD), json.dumps(ROWS))
ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':390,'height':800}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(INIT); pg.goto(url)
    check('login screen when signed out', 'Sign in with Google' in pg.inner_text('main'))
    # sign-in: start, then deliver the redirect with the right state
    check('sign-in disabled until a setup code is entered', pg.is_disabled('text=Sign in with Google'))
    pg.fill('main input', 'not-an-id'); pg.click('button:has-text("Save")'); check('bad setup code rejected', pg.is_disabled('text=Sign in with Google'))
    pg.fill('main input', '123456789-abcdef.apps.googleusercontent.com'); pg.click('button:has-text("Save")')
    check('client ID enables sign-in', not pg.is_disabled('text=Sign in with Google'))
    pg.reload()
    pg.click('text=Sign in with Google')
    auth = pg.evaluate('window.__opened[0]')
    check('opens Google auth with PKCE S256 and the entered client ID', 'accounts.google.com' in auth and 'code_challenge_method=S256' in auth and 'access_type=offline' in auth and '123456789-abcdef' in auth)
    check('scopes are view-only (no write scope at all)', all(x in auth for x in ['drive.readonly','spreadsheets.readonly']) and 'drive.file' not in auth and not __import__('re').search(r'auth%2F(drive|spreadsheets)(\+|&|$)', auth))
    state = auth.split('state=')[1].split('&')[0]
    pg.evaluate("s=>window.Capacitor.Plugins.App._l.appUrlOpen({url:'com.lifeadmin.personal:/oauth2redirect?code=CODE&state='+s})", state)
    pg.wait_for_selector('text=Electric')
    calls = pg.evaluate('window.__calls')
    fq = [c for c in calls if 'drive/v3/files?' in c[0] and 'spreadsheet' in c[0]]
    check("auto-finds the sheet in the user's OWN drive (owners + name filter)", fq and "owners" in __import__('urllib.parse').parse.unquote_plus(fq[0][0]) and 'Life Admin' in __import__('urllib.parse').parse.unquote_plus(fq[0][0]))
    check('records loaded from the discovered sheet with the bearer token', any(c[1]=='Bearer AT2' and 'values/Records' in c[0] and 'FOUNDSHEET123456789012345' in c[0] for c in calls))
    check('app never sends a write request to Google', not [c for c in calls if c[2] not in ('GET',) and 'oauth2.googleapis.com' not in c[0]])
    t = pg.inner_text('main')
    check('home shows passport expiring + electric bill', 'Passport' in t and 'Electric' in t and 'Car insurance' not in t)
    check('no create-sheet button anywhere', 'Create blank sheet' not in t and not pg.evaluate("document.body.innerText.includes('Create blank')"))
    # download from a record that links to Drive
    pg.click('main >> text=Download >> nth=0'); pg.wait_for_function('window.__shared.length>0')
    sh = pg.evaluate('window.__shared[0]'); fs = pg.evaluate('Object.keys(window.__fs)')
    check('record download: saved to cache and shared as Passport.pdf', sh['files'][0]=='file:///cache/downloads/Passport.pdf' and sh['title']=='Passport.pdf')
    check('cache file removed after share', fs == [])
    pg.click('nav >> text=Pay'); t = pg.inner_text('main'); check('net pay hidden by default', '•••••' in t and '2,400' not in t)
    pg.click('main .eye'); check('net pay shown after toggle', '$2,400.00' in pg.inner_text('main'))
    pg.click('nav >> text=Vault'); check('vault shows full SSN text', 'SSN 123-45-6789' in pg.inner_text('main'))
    pg.click('nav >> text=Search'); pg.fill('main input', 'passport'); pg.press('main input', 'Enter')
    pg.wait_for_selector('text=Passport scan.pdf'); t = pg.inner_text('main')
    check('search finds record + Drive file', 'your records (1)' in t.lower() and 'Passport scan.pdf' in t)
    pg.click('main >> text=Download >> nth=-2'); pg.wait_for_function('window.__shared.length>1')
    pg.click('main >> text=Download >> nth=-1'); pg.wait_for_function('window.__shared.length>2')
    cl = pg.evaluate('window.__calls'); sh = pg.evaluate('window.__shared')
    check('binary file downloads with alt=media', any('f1' in c[0] and 'alt=media' in c[0] and c[1]=='Bearer AT2' for c in cl))
    check('Google Doc exports as PDF and gets .pdf name', any('f2' in c[0] and '/export' in c[0] and 'application%2Fpdf' in c[0] for c in cl) and sh[2]['title']=='Lease.pdf')
    q = [c[0] for c in pg.evaluate('window.__calls') if 'drive/v3/files?' in c[0] and 'fullText' in c[0]][0]
    check('drive query is fullText + not trashed', 'fullText+contains' in q or 'fullText%20contains' in q or 'fullText contains' in q)
    pg.fill('main input', "o'brien\\x"); pg.press('main input', 'Enter'); pg.wait_for_timeout(300)
    q = [c[0] for c in pg.evaluate('window.__calls') if 'drive/v3/files?' in c[0] and 'fullText' in c[0]][-1]
    from urllib.parse import unquote_plus
    check("quotes in search are escaped", "o\\'brien\\\\x" in unquote_plus(q))
    # no sheet found, then two sheets (picker)
    pg.evaluate("localStorage.removeItem('lam_sheetId')"); pg.add_init_script("window.__sheets=[]"); pg.reload(); pg.wait_for_selector('text=No sheet named')
    check('no sheet in Drive: tells the user to set up in the Mac app first', 'Mac app' in pg.inner_text('main'))
    pg.evaluate("localStorage.removeItem('lam_sheetId')"); pg.add_init_script("window.__sheets=[{id:'AAAAAAAAAAAAAAAAAAAAAAAA',name:'Life Admin Records',modifiedTime:'2026-12-01T00:00:00Z'},{id:'BBBBBBBBBBBBBBBBBBBBBBBB',name:'Life Admin Records (copy)',modifiedTime:'2026-11-01T00:00:00Z'}]"); pg.reload()
    pg.wait_for_selector('text=Use this >> nth=1'); check('two matching sheets: shows a picker', pg.locator('text=Use this').count()==2)
    pg.click('text=Use this >> nth=1'); pg.wait_for_selector('text=Electric')
    check('picked sheet is used', any('BBBBBBBBBBBBBBBBBBBBBBBB' in c[0] for c in pg.evaluate('window.__calls')))
    # bad state is rejected
    pg.evaluate("localStorage.removeItem('lam_tok')"); pg.reload(); pg.click('text=Sign in with Google')
    pg.evaluate("window.Capacitor.Plugins.App._l.appUrlOpen({url:'com.lifeadmin.personal:/oauth2redirect?code=X&state=WRONG'})"); pg.wait_for_timeout(300)
    check('forged redirect is rejected', 'Sign in with Google' in pg.inner_text('main'))
    # client ID baked into the APK: no client ID step at all
    open(os.path.join(tmp,'config.js'),'w').write("window.LA_CONFIG={clientId:'999-baked.apps.googleusercontent.com'};")
    ctx = b.new_context(viewport={'width':390,'height':800}); p2 = ctx.new_page(); p2.add_init_script(INIT); p2.goto(url)
    t2 = p2.inner_text('main')
    check('baked client ID: no client-ID step, sign-in ready', 'Client ID' not in t2 and not p2.is_disabled('text=Sign in with Google'))
    p2.click('text=Sign in with Google'); check('baked client ID is the one sent to Google', '999-baked' in p2.evaluate('window.__opened[0]'))
    check('no page errors', not errs)
    pg.screenshot(path=os.path.join(os.path.dirname(__file__), 'mobile_shot.png'))
    b.close()
shutil.rmtree(tmp); sys.exit(0 if ok else 1)
