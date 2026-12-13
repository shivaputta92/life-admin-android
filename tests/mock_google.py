"""Fake Google + Android plugins for the headless tests and screenshots. All data here is invented."""
import json, datetime

d = lambda n: (datetime.date.today() + datetime.timedelta(days=n)).isoformat()
HEAD = ['id','kind','title','category','date','amount','recur','gross','net','file','notes','paid','lastPaid']
ROWS = [HEAD,
 ['1','expiry','Passport','Passports',d(20),'','','','','https://drive.google.com/file/d/abcdefghij12345','No. X1234567','',''],
 ['2','expiry','Car insurance','Vehicles',d(400),'','','','','','',  '',''],
 ['3','bill','Electric','Home',d(5),'120.5','monthly','','','','','',''],
 ['4','pay','Paycheck','Paychecks',d(-3),'','','3000','2400','','','',''],
 ['5','doc','Social Security card','Tax','','','','','','','Card no. 000-00-0000','','']]
INIT = """
window.__calls=[];
const real=window.fetch;
window.fetch=async(u,o)=>{u=String(u);const m=(o&&o.method)||'GET';
 window.__calls.push([u,(o&&o.headers&&o.headers.Authorization)||'',m,(o&&o.body)||'']);
 const J=(b,s=200)=>new Response(JSON.stringify(b),{status:s,headers:{'Content-Type':'application/json'}});
 if(u.includes('oauth2.googleapis.com/token'))return J({access_token:'AT2',refresh_token:'RT',expires_in:3600});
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
