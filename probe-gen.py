import hashlib,base64,sys
JS=r'''
(function(){
var out=[],viol=[];
if(window.top!==window.self){document.body.textContent="Framed: refusing to run.";return;}
document.addEventListener("securitypolicyviolation",function(e){viol.push(e.violatedDirective+" blocked "+(e.blockedURI||"inline"));});
function add(n,s,d){out.push({check:n,status:s,detail:d===undefined?"":String(d)});}
function sync(n,f){try{var r=f();add(n,r&&r.s?r.s:"ok",r&&r.d!==undefined?r.d:"");}catch(e){add(n,"blocked",e&&e.message||e);}}
async function run(){
 var meta=document.querySelector('meta[http-equiv="Content-Security-Policy"]');
 add("page",PAGE_ID,location.href);
 add("csp-meta",meta?"present":"absent",meta?meta.content:"");
 add("secure-context",window.isSecureContext?"ok":"fail",location.protocol);
 add("framed",window.top!==window.self?"framed":"top-level","");
 sync("eval",function(){var v=(new Function("return 7"))();return{s:v===7?"allowed":"fail"};});
 sync("inline-script-injection",function(){window.__inj=0;var s=document.createElement("script");s.textContent="window.__inj=1";document.head.appendChild(s);return{s:window.__inj===1?"allowed":"blocked-by-csp"};});
 try{var m=new Uint8Array([0,97,115,109,1,0,0,0]);var r=await WebAssembly.instantiate(m);add("wasm-instantiate","allowed",Object.keys(r).join(","));}catch(e){add("wasm-instantiate","blocked",e.message);}
 add("wasm-streaming",typeof WebAssembly!=="undefined"&&WebAssembly.instantiateStreaming?"ok":"missing","");
 try{var ok=await fetch("https://example.com/",{mode:"no-cors"});add("fetch-cross-origin","allowed","type="+ok.type);}catch(e){add("fetch-cross-origin","blocked",e.message);}
 try{var rs=await fetch(location.href,{cache:"no-store"});var h={};rs.headers.forEach(function(v,k){h[k]=v;});add("response-headers","ok",JSON.stringify(h));add("header-csp",h["content-security-policy"]?"present":"absent","");add("header-xfo",h["x-frame-options"]?"present":"absent","");add("header-hsts",h["strict-transport-security"]?"present":"absent",h["strict-transport-security"]||"");}catch(e){add("response-headers","blocked",e.message);}
 sync("crypto.subtle",function(){return{s:window.crypto&&crypto.subtle?"ok":"missing"};});
 sync("getRandomValues",function(){var a=new Uint8Array(8);crypto.getRandomValues(a);return{s:"ok"};});
 try{var t0=performance.now();var k=await crypto.subtle.importKey("raw",new Uint8Array(16),"PBKDF2",false,["deriveBits"]);await crypto.subtle.deriveBits({name:"PBKDF2",hash:"SHA-256",salt:new Uint8Array(16),iterations:300000},k,256);add("pbkdf2-300k","ok",Math.round(performance.now()-t0)+" ms");}catch(e){add("pbkdf2-300k","blocked",e.message);}
 try{var ed=await crypto.subtle.generateKey({name:"Ed25519"},false,["sign"]);add("webcrypto-ed25519","ok","");}catch(e){add("webcrypto-ed25519","missing",e.message);}
 sync("cross-origin-isolated",function(){return{s:window.crossOriginIsolated?"yes":"no"};});
 sync("shared-array-buffer",function(){return{s:typeof SharedArrayBuffer!=="undefined"?"ok":"missing"};});
 sync("localStorage",function(){localStorage.setItem("__t","1");localStorage.removeItem("__t");return{s:"ok"};});
 sync("indexedDB",function(){return{s:window.indexedDB?"ok":"missing"};});
 await new Promise(function(res){var v0=viol.length;try{var u=URL.createObjectURL(new Blob(["postMessage(1)"]));var w=new Worker(u);var done=false;var fin=function(st,d){if(done)return;done=true;try{w.terminate();}catch(e){}URL.revokeObjectURL(u);add("blob-worker",st,d);res();};w.onmessage=function(){fin("allowed","");};w.onerror=function(){fin("blocked","worker error");};setTimeout(function(){var bl=viol.slice(v0).some(function(x){return x.indexOf("worker-src")===0;});fin(bl?"blocked":"unknown",bl?"worker-src violation":"no message in 1s");},1000);}catch(e){add("blob-worker","blocked",e.message);res();}});
 sync("serviceWorker-api",function(){return{s:"serviceWorker" in navigator?"ok":"missing"};});
 sync("trustedTypes-api",function(){return{s:window.trustedTypes?"ok":"missing"};});
 sync("clipboard-api",function(){return{s:navigator.clipboard&&navigator.clipboard.writeText?"ok":"missing"};});
 sync("visibilitychange",function(){return{s:"onvisibilitychange" in document?"ok":"missing"};});
 sync("BigInt",function(){return{s:typeof BigInt==="function"?"ok":"missing"};});
 sync("structuredClone",function(){return{s:typeof structuredClone==="function"?"ok":"missing"};});
 if(PAGE_ID==="index"){await new Promise(function(res){var f=document.createElement("iframe");f.src="csp-strict.html";f.style.cssText="width:1px;height:1px;border:0";f.onload=function(){setTimeout(function(){var t="";try{t=f.contentDocument.body.textContent;}catch(e){}add("frame-busting",t.indexOf("Framed: refusing")===0?"works":"fail",t.slice(0,60));f.remove();res();},300);};f.onerror=function(){add("frame-busting","unknown","iframe error");res();};document.body.appendChild(f);});}
 add("user-agent","info",navigator.userAgent);
 setTimeout(function(){add("csp-violations",viol.length?"seen":"none",viol.join(" | "));show();},300);
}
function show(){
 var body=document.getElementById("r");body.textContent="";
 out.forEach(function(o){var tr=document.createElement("tr");[o.check,o.status,o.detail].forEach(function(x,i){var td=document.createElement("td");td.textContent=x;if(i===1)td.className="s-"+x.replace(/[^a-z]/g,"");tr.appendChild(td);});body.appendChild(tr);});
 var rep=JSON.stringify(out,null,1);var ta=document.getElementById("j");ta.value=rep;
 document.getElementById("st").textContent="done: "+out.length+" checks";
 document.getElementById("cp").onclick=function(){
  var done=function(m){document.getElementById("cs").textContent=m;};
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(rep).then(function(){done("clipboard write: ok");},function(e){done("clipboard write: blocked ("+e.message+"), select the text manually");ta.select();});}
  else{ta.select();done("no clipboard api: text selected, copy manually");}
 };
}
run().catch(function(e){document.getElementById("st").textContent="runner error: "+e.message;});
})();
'''
CSS='body{font:14px sans-serif;margin:16px;max-width:980px}table{border-collapse:collapse;width:100%}td{border:1px solid #ccc;padding:3px 6px;vertical-align:top;word-break:break-all}.s-ok,.s-allowed,.s-yes,.s-present,.s-toplevel{color:#166534}.s-blocked,.s-missing,.s-fail,.s-blockedbycsp{color:#991b1b}textarea{width:100%;height:120px}nav a{margin-right:12px}'
def page(name,csp,note):
    js=JS.replace("PAGE_ID",'"'+name+'"')
    hs=lambda t:"'sha256-"+base64.b64encode(hashlib.sha256(t.encode()).digest()).decode()+"'"
    c=csp.replace("{JS}",hs(js)).replace("{CSS}",hs(CSS))
    meta='<meta http-equiv="Content-Security-Policy" content="%s">'%c if c else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer">
{meta}
<title>schimmer-ui capability probe: {name}</title><style>{CSS}</style></head>
<body><h2>schimmer-ui capability probe: {name}</h2><p>{note}</p>
<nav><a href="./">index (no CSP)</a><a href="csp-strict.html">csp-strict</a><a href="csp-nowasm.html">csp-nowasm</a></nav>
<p id="st">Script has not run. If this text stays, the script was rejected (hash or CSP); use another variant.</p>
<table><thead><tr><td>check</td><td>status</td><td>detail</td></tr></thead><tbody id="r"></tbody></table>
<p><button id="cp" type="button">Copy JSON report</button> <span id="cs"></span></p><textarea id="j" readonly></textarea>
<script>{js}</script></body></html>
'''
STRICT="default-src 'none'; script-src {JS} 'wasm-unsafe-eval'; style-src {CSS}; connect-src 'self'; base-uri 'none'; form-action 'none'"
NOWASM="default-src 'none'; script-src {JS}; style-src {CSS}; connect-src 'self'; base-uri 'none'; form-action 'none'"
open("index.html","w").write(page("index","","Baseline without CSP: shows what the browser and Pages allow. Open the two CSP variants and compare."))
open("csp-strict.html","w").write(page("csp-strict",STRICT,"Target policy: script hash plus wasm-unsafe-eval, no inline injection, no eval, same-origin fetch only."))
open("csp-nowasm.html","w").write(page("csp-nowasm",NOWASM,"Fallback policy: same without wasm-unsafe-eval. WebAssembly is expected to be blocked here."))
