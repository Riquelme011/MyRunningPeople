from playwright.sync_api import sync_playwright as P
import glob,base64,sys,http.server,threading,functools,json
D='/home/claude/myrunningpeople/dist'
css=''
for f,n,ws in (('Barlow','barlow',(400,500,600)),('Barlow Condensed','barlow-condensed',(600,700))):
    for w in ws:
        for s,r in(('latin','U+0000-00FF'),('latin-ext','U+0100-02AF')):
            css+="@font-face{font-family:'%s';font-weight:%d;src:url(data:font/woff2;base64,%s);unicode-range:%s}"%(f,w,base64.b64encode(open(f'/tmp/f/node_modules/@fontsource/{n}/files/{n}-{s}-{w}-normal.woff2','rb').read()).decode(),r)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8099),functools.partial(H,directory=D));threading.Thread(target=srv.serve_forever,daemon=True).start()
def otvori(w,h,strane,ime,ceo=False):
    with P() as p:
        b=p.chromium.launch(); g=b.new_page(viewport=dict(width=w,height=h))
        g.route('**/*',lambda r: r.fulfill(content_type='text/css',body=css) if 'fonts.googleapis' in r.request.url else (r.continue_() if '127.0.0.1' in r.request.url else r.abort()))
        for i,s in enumerate(strane):
            g.goto('http://127.0.0.1:8099'+s); g.wait_for_timeout(400); g.screenshot(path=f'/tmp/{ime}{i}.png',full_page=ceo)
            print(s,g.evaluate("[document.documentElement.scrollWidth,document.documentElement.scrollHeight,document.querySelector('.kal,.lista')?.getBoundingClientRect().top]"))
if __name__=='__main__':
    S=['/','/ideje/','/ekipe/','/blog/','/oprema/','/putovanja/','/gde-trcati/','/shop/']
    otvori(1280,620,S,'a'); otvori(390,844,S[:4],'m')
