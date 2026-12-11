"""Read-only new compartment capability check. Exit mask: 1 discovery, 2 compute, 4 DS, 8 bucket, 16 network, 32 volume. No resource writes."""
import oci
import sys
try:
    s=oci.auth.signers.InstancePrincipalsSecurityTokenSigner()
    kw=dict(signer=s,timeout=(5,10),retry_strategy=oci.retry.NoneRetryStrategy())
    ident=oci.identity.IdentityClient({},**kw)
    cs=oci.pagination.list_call_get_all_results(ident.list_compartments,s.tenancy_id).data
    matches=[c for c in cs if c.name=="Albumist-Research-Workers" and c.lifecycle_state=="ACTIVE"]
    if len(matches)!=1:
        sys.exit(1)
    cid=matches[0].id
except Exception:
    sys.exit(1)
mask=0
def check(bit,fn):
    global mask
    try: fn()
    except Exception: mask|=bit
check(2,lambda:oci.core.ComputeClient({},**kw).list_instances(cid,limit=1))
check(4,lambda:oci.data_science.DataScienceClient({},**kw).list_projects(compartment_id=cid,limit=1))
def buckets():
    c=oci.object_storage.ObjectStorageClient({},**kw)
    c.list_buckets(c.get_namespace().data,cid,limit=1)
check(8,buckets)
check(16,lambda:oci.core.VirtualNetworkClient({},**kw).list_vcns(cid,limit=1))
check(32,lambda:oci.core.BlockstorageClient({},**kw).list_volumes(compartment_id=cid,limit=1))
print("WORKER_READ_PROBE_MASK",mask)
sys.exit(mask)
