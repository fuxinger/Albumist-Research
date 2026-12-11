"""Read-only billed usage through previous UTC day; private report on separate ref."""
import datetime as dt
import json
from pathlib import Path
import tempfile
import sys
sys.path.insert(0,str(Path.home()/".albumist-oci"))
import oci
from dulwich import porcelain
from dulwich.client import get_transport_and_path
import telemetry as t
now=dt.datetime.now(dt.timezone.utc)
end=now.replace(hour=0,minute=0,second=0,microsecond=0)
start=dt.datetime(2026,12,1,tzinfo=dt.timezone.utc)
s={"schema":"albumist-cost-probe-v1","utc":now.isoformat(),"from":start.isoformat(),"through_exclusive":end.isoformat(),"status":"BLOCKED","actual_credit_balance":None,"costs_by_currency":{}}
try:
    signer=oci.auth.signers.InstancePrincipalsSecurityTokenSigner()
    c=oci.usage_api.UsageapiClient({},signer=signer,timeout=(5,20),retry_strategy=oci.retry.NoneRetryStrategy())
    req=oci.usage_api.models.RequestSummarizedUsagesDetails(tenant_id=signer.tenancy_id,time_usage_started=start,time_usage_ended=end,granularity="DAILY",query_type="COST")
    res=c.request_summarized_usages(req)
    if res.headers.get("opc-next-page"):
        raise ValueError("unhandled pagination")
    from decimal import Decimal
    costs={}
    for i in res.data.items:
        if i.computed_amount is None or not i.currency: raise ValueError("incomplete cost item")
        costs[i.currency]=costs.get(i.currency,Decimal(0))+Decimal(str(i.computed_amount))
    s.update(status="OK",costs_by_currency={k:str(v) for k,v in costs.items()},rows=len(res.data.items))
except oci.exceptions.ServiceError as e:
    s["error"]="HTTP_"+str(e.status)
except Exception as e:
    s["error"]=type(e).__name__
# Independent branch avoids conflict with private queue receipt commit on main.
with tempfile.TemporaryDirectory(prefix="cost-report-",dir=str(t.R)) as tmp:
    repo=Path(tmp)/"repo"
    r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
    p=repo/"oracle-cost-probe.json"
    if p.is_symlink(): raise ValueError("unsafe report target")
    p.write_text(json.dumps(s,sort_keys=True,indent=2)+"\n")
    porcelain.add(str(repo),paths=[str(p)])
    ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
    commit=porcelain.commit(str(repo),message=b"Read-only billed usage probe",author=ident,committer=ident)
    ref=b"refs/heads/oracle-cost-probe-v1"
    porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    if client.get_refs(path).get(ref)!=commit: raise RuntimeError("cost receipt mismatch")
print("COST_REPORT_PUSHED",s["status"])
raise SystemExit(0 if s["status"]=="OK" else 75)
