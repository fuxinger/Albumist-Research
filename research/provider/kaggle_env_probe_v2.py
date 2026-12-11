"""Secret-safe diagnostic. Only fixed booleans; never print values, arbitrary names, paths, or raw environment."""
import os, json
from datetime import datetime, timezone

def presence(env):
    names=("KAGGLE_API_TOKEN","KAGGLE_USERNAME","KAGGLE_KEY","KAGGLE_TOKEN","KAGGLE_API_KEY","KAGGLE_API_USERNAME")
    found={k:bool(env.get(k,"").strip()) for k in names}
    return {"schema":"kaggle-env-probe-v2","utc":datetime.now(timezone.utc).isoformat(),
            "present":found,"status":"STANDARD_CREDENTIAL_PRESENT" if found["KAGGLE_API_TOKEN"] or (found["KAGGLE_USERNAME"] and found["KAGGLE_KEY"]) else ("ALTERNATE_NAME_PRESENT" if any(found.values()) else "NO_KNOWN_CREDENTIAL_INJECTED"),
            "auth_verified":False,"quota_verified":False,"gpu_jobs_submitted":0,"research_data_transferred":False}
assert presence({})["status"]=="NO_KNOWN_CREDENTIAL_INJECTED"
assert presence({"KAGGLE_API_TOKEN":"fixture"})["status"]=="STANDARD_CREDENTIAL_PRESENT"
assert presence({"KAGGLE_USERNAME":"fixture","KAGGLE_KEY":"fixture"})["status"]=="STANDARD_CREDENTIAL_PRESENT"
assert presence({"KAGGLE_TOKEN":"fixture"})["status"]=="ALTERNATE_NAME_PRESENT"
print(json.dumps(presence(os.environ),sort_keys=True))
