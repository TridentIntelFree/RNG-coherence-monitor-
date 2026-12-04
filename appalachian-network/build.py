"""Builds appalachian-network/index.html and sw.js from src/.
The page's Content-Security-Policy allows only these two inline scripts, by hash,
and forbids every network connection. Run: python3 build.py"""
import base64, hashlib, os
H=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(H,'src')
r=lambda f: open(os.path.join(S,f),encoding='utf-8').read()
lib_block='\n/* X-Wing (ML-KEM-768 + X25519). Bundled unmodified from @noble/post-quantum 0.7.1,\n   @noble/curves and @noble/hashes — (c) Paul Miller, MIT License. */\n'+r('pqxw.min.js').strip()+'\n'
app_block='\n'+r('words.js').strip()+'\n'+r('app.js').strip()+'\n'
t=r('template.html')
t=t.replace("<script>\n/* X-Wing (ML-KEM-768 + X25519). Bundled unmodified from @noble/post-quantum 0.7.1,\n   @noble/curves and @noble/hashes — (c) Paul Miller, MIT License. */\n{{LIB}}\n</script>","<script>"+lib_block+"</script>")
t=t.replace("<script>\n{{WORDS}}\n{{APP}}\n</script>","<script>"+app_block+"</script>")
assert '{{LIB}}' not in t and '{{APP}}' not in t
h=lambda s:"'sha256-"+base64.b64encode(hashlib.sha256(s.encode('utf-8')).digest()).decode()+"'"
t=t.replace('{{SCRIPT_HASHES}}',h(lib_block)+' '+h(app_block)).replace('{{ABOUT}}',r('about.html').strip())
open(os.path.join(H,'index.html'),'w',encoding='utf-8').write(t)
v=hashlib.sha256(t.encode()).hexdigest()[:12]
open(os.path.join(H,'sw.js'),'w').write(r('sw.template.js').replace('{{VERSION}}',v))
print('built',len(t),'bytes, version',v)
