import tempfile,json,copy
from pathlib import Path
from campaign_runner import run,digest,order
def main():
    checks=[]
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);root=base/"root";root.mkdir();out=base/"out"
        p=root/"adapter.py"
        p.write_text("""import sys,json
from pathlib import Path
mode,report,work=sys.argv[1:]
if mode=='resume':
 p=Path(work)/'partial'; 
 if not p.exists():p.write_text('1');sys.exit(75)
if mode=='failure':sys.exit(3)
if mode=='missing':sys.exit(0)
if mode=='sleep':
 import time;time.sleep(3)
Path(report).write_text(json.dumps({'status':'OK','complete':mode!='incomplete'}))
""")
        def cmd(k,mode,dep=[],timeout=5):
            return {"id":k,"kind":"command","depends":dep,"reviewed":True,"script":"adapter.py","inputs":{"adapter.py":digest(p)},"timeout":timeout,"args":[mode,"@REPORT@","@WORK@"],"report_status":"OK"}
        reg={"schema":"albumist-campaign-v1","scope":"approved-public-research-only","frozen":True,"stages":[cmd("good","ok"),cmd("resume","resume"),cmd("fail","failure"),cmd("blocked","ok",["fail"]),cmd("missing","missing"),cmd("incomplete","incomplete"),cmd("timeout","sleep",timeout=1),{"id":"human","kind":"manual","reason":"native review needed"},cmd("independent","ok"),cmd("after-resume","ok",["resume"])]}
        def ck(n,x):
            assert x,n;checks.append(n)
        a=run(reg,root,out,30);s=a["stages"]
        ck("complete positive",s["good"]["status"]=="COMPLETE")
        ck("resumable return code",s["resume"]["status"]=="RESUMABLE")
        ck("failed nonzero",s["fail"]["status"]=="FAILED")
        ck("dependency blocked",s["blocked"]["status"]=="BLOCKED_DEPENDENCY")
        ck("missing report rejected",s["missing"]["status"]=="FAILED")
        ck("incomplete report rejected",s["incomplete"]["status"]=="FAILED")
        ck("timeout isolated",s["timeout"]["status"]=="TIMED_OUT")
        ck("human gate not auto-approved",s["human"]["status"]=="BLOCKED_MANUAL")
        ck("independent continues",s["independent"]["status"]=="COMPLETE")
        b=run(reg,root,out,30);s=b["stages"]
        ck("resume complete",s["resume"]["status"]=="COMPLETE" and s["resume"]["attempt"]==2)
        ck("dependent resumes",s["after-resume"]["status"]=="COMPLETE")
        ck("completed not repeated",s["good"]["attempt"]==1)
        ck("failed not retried blindly",s["fail"]["attempt"]==1)
        (out/next(iter(s["good"]["evidence"]))).write_text("tampered")
        c=run(reg,root,out,30);ck("tamper triggers rerun",c["stages"]["good"]["attempt"]==2)
        def rejects(n,fn):
            try:fn()
            except Exception:checks.append(n);return
            raise AssertionError(n)
        rejects("registry drift",lambda:run(dict(reg,extra=True),root,out,30))
        rejects("dependency cycle",lambda:order([{"id":"a","depends":["a"]}]))
        rejects("unknown dependency",lambda:order([{"id":"a","depends":["b"]}]))
        q=copy.deepcopy(reg);q["stages"]=[cmd("pin","ok")];q["stages"][0]["inputs"]["adapter.py"]="0"*64
        ck("bad input pin blocked",run(q,root,base/"badpin",30)["stages"]["pin"]["status"]=="BLOCKED_INPUT")
        ck("no false completion",not c["complete"])
    print(json.dumps({"status":"PASS_SYNTHETIC_ORCHESTRATION_CONTROLS","count":len(checks),"checks":checks,"scope":"No model, product or data test; local synthetic subprocess orchestration only."}))
if __name__=="__main__":main()
