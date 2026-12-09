import json, time, urllib.request, urllib.error
B="http://127.0.0.1:8000"
def call(method, path, body=None, headers=None, raw=None):
    h={"content-type":"application/json","X-TA-User":"apitest"}; h.update(headers or {})
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    r=urllib.request.Request(B+path, data, h, method=method)
    t=time.time()
    try:
        resp=urllib.request.urlopen(r, timeout=180); return resp.status, resp.read(), time.time()-t
    except urllib.error.HTTPError as e: return e.code, e.read(), time.time()-t
rows=[]
def check(name, ok, note=""):
    rows.append((name, "PASS" if ok else "FAIL", note)); print(("PASS" if ok else "FAIL"), name, note)
U={"X-TA-User":"apitest"}
s,b,_=call("GET","/v1/health"); h=json.loads(b)
check("health: 5 taxonomies reachable, model named, no key", s==200 and sum(x["reachable"] for x in h["suites"])==5 and "key" not in b.decode().lower().replace("llm_error",""), h.get("llm_model"))
s,b,_=call("GET","/v1/chat/commands",headers={"X-TA-User":""}); check("no profile header is refused (profile mode)", s in (400,401,403), str(s))
s,b,_=call("GET","/v1/chat/commands"); cmds=[c["name"] for c in json.loads(b)]
check("commands list", {"map","roadmap","successors","predecessors","discover","tag"}<=set(cmds), ",".join(cmds))
for path,body,key in [("/v1/capabilities/map",{"start":"use object-oriented programming","depth":1,"breadth":4},"nodes"),
                      ("/v1/capabilities/roadmap",{"from":"data analyst","to":"data scientist"},None),
                      ("/v1/capabilities/successors",{"skill":"marketing principles"},None),
                      ("/v1/capabilities/predecessors",{"skill":"use object-oriented programming"},None),
                      ("/v1/capabilities/discover",{"items":[{"item":"SQL"},{"item":"Python"},{"item":"statistics"}]},None)]:
    s,b,t=call("POST",path,body,U)
    check(f"{path} answers", s==200, f"{t:.1f}s status={s} {b[:80] if s!=200 else ''}")
s,b,_=call("POST","/v1/chat",{"text":"hi"},U); d=json.loads(b)
check("chat hi: level 0, model decides, labelled", s==200 and d["level"]==0 and d["source_note"]=="From Talent Angels", d["text"][:50])
s,b,_=call("POST","/v1/chat",{"text":"/map Python"},U); d=json.loads(b)
check("chat /map returns a map output", s==200 and d["capability"]=="map" and d["output"], "")
s,b,_=call("POST","/v1/chat",{"text":"x"*5000},U); check("chat rejects an over-long message", s in (413,422), str(s))
s,b,_=call("POST","/v1/chat",{"text":"/nope"},U); check("unknown slash command is refused politely", s==200 and "isn't a command" in json.loads(b)["text"], "")
# discover parse + security
s,b,_=call("POST","/v1/capabilities/discover/parse?filename=x.csv",raw=b"item\nSQL\nPython\n",headers={"content-type":"application/octet-stream"}) 
check("discover/parse reads a list", s==200 and json.loads(b)["kind"]=="list", f"{s}")
import subprocess
code=subprocess.run("head -c 11000000 /dev/zero | curl -s -o /dev/null -w '%{http_code}' -X POST -H 'X-TA-User: apitest' -H 'content-type: application/octet-stream' --data-binary @- 'http://127.0.0.1:8000/v1/capabilities/discover/parse?filename=big.csv'",shell=True,capture_output=True,text=True).stdout
check("upload over 10 MB refused", code=="413", code)
# profiles
s,b,_=call("GET","/v1/profiles"); check("profiles endpoint", s==200, b[:60].decode())
s,b,_=call("GET","/v1/chat/sessions",headers=U); check("sessions list for profile", s in (200,404), str(s))
# settings: never a key
s,b,_=call("GET","/v1/settings/llm"); txt=b.decode()
check("settings/llm never returns a key value", s in (200,404) and not any(k in txt for k in ("sk-","Bearer ")), f"{s}")
# traversal
s,b,_=call("GET","/v1/jobs/..%2f..%2fetc%2fpasswd/outputs/x"); check("job output path traversal refused", s in (400,404,422), str(s))
s,b,_=call("GET","/v1/tag/projects/does-not-exist"); check("unknown tag project is 404 not 500", s in (404,422,401,403), str(s))
open("/tmp/ta-demo/rg/api.json","w").write(json.dumps(rows))
print(sum(r[1]=="PASS" for r in rows),"pass",sum(r[1]=="FAIL" for r in rows),"fail")
