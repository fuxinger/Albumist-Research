#!/usr/bin/env python3
"""Bounded supervisory entry point. Never approves data, spends money or makes network calls."""
import argparse, fcntl, hashlib, json, os, sys, tempfile
from pathlib import Path
import campaign_runner as engine
import coverage_launch_gate as coverage
from sample_plan import validate_sample_plan

def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

def read(p): return json.loads(p.read_text())

def require(ok, why):
    if not ok: raise ValueError(why)

def inside(root, rel):
    p = (root / rel).resolve()
    require(p.is_relative_to(root), "path escape")
    return p

def atomic(p, value):
    fd, name = tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(value, f, sort_keys=True, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, p)
    finally:
        if os.path.exists(name): os.unlink(name)

GATES = ("rights_review_complete", "privacy_review_complete",
         "source_independent_holdout_complete", "model_tests_authorized")
PHASES = ["P0 admission", "P1 features", "P2 T01-T14", "P3 hybrid",
          "P4 locked holdout / round 1 freeze", "round 2 >=10 distinct",
          "round 3 >=10 further distinct AI", "P5 native / independent / Claude"]

def supervise(project, source, state, launch=None, basic_free=False, budget=600):
    project, source, state = (p.resolve() for p in (project, source, state))
    require(source != project and source.is_relative_to(project), "source isolation")
    require(state.is_relative_to(project) and not state.is_relative_to(source), "state isolation")
    require(1 <= budget <= 600, "invalid supervisor budget")
    state.mkdir(parents=True, exist_ok=True)
    with (state / "supervisor.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = {"scope": "orchestration only; not scientific acceptance", "phases": PHASES,
                  "engine_invoked": False, "status": "BLOCKED"}
        try:
            here = Path(__file__).resolve().parent
            require(here.is_relative_to(source), "runner source isolation")
            summary, obligations = coverage.design(here)
            result["design_coverage"] = summary
            admission = inside(project, "master10k_admission/summary.json")
            if launch is not None:
                spec = read(launch)
                require(spec.get("schema") == "albumist-autonomous-launch-v2", "launch schema: v2 coverage contract required")
                require(spec.get("reviewed") is True, "launch review absent")
                require(spec.get("machine") == "lake" and spec.get("additional_cost_allowed") is False,
                        "launch cost contract")
                admission = inside(project, spec["admission_path"])
                require(sha(admission) == spec["admission_sha256"], "admission receipt digest")
            a = read(admission)
            result["admission_sha256"] = sha(admission)
            result["candidate_natural_rows"] = a.get("candidate_natural_rows")
            result["open_gates"] = [k for k in GATES if a.get(k) is not True]
            require(not result["open_gates"], "actual corpus reviews and model authorization incomplete")
            require(launch is not None, "no reviewed launch contract")
            # Acquisition counts are planning metrics, never substitute for reviewed sufficiency.
            require(basic_free is True, "current no-extra-cost entitlement not confirmed by supervisor")
            registry_path = inside(source, spec["registry_path"])
            require(sha(registry_path) == spec["registry_sha256"], "registry digest")
            require(sha(Path(engine.__file__)) == spec["engine_sha256"], "engine digest")
            manifest = inside(source, spec["manifest_path"])
            require(sha(manifest) == spec["manifest_sha256"] == a["approved_manifest_sha256"],
                    "approved manifest digest")
            plan=validate_sample_plan(read(manifest))
            require(a.get("approved_natural_rows")==plan["natural_rows"] and a.get("sample_plan_sha256")==plan["sample_plan_sha256"],"admission sample plan identity/count mismatch")
            registry = read(registry_path)
            ordered = engine.order(registry["stages"])
            by = {s["id"]: s for s in ordered}
            gate = by.get("corpus-gate", {})
            require(gate.get("kind") == "command" and not gate.get("depends") and
                    gate.get("report_status") == "PASS_INPUT_GATE_ONLY" and
                    gate.get("script", "").endswith("stage_adapter.py") and
                    gate.get("args", [None])[0] == "gate" and
                    gate.get("inputs", {}).get(spec["manifest_path"]) == spec["manifest_sha256"],
                    "missing pinned corpus gate")
            # Dependency-first order is already validated; one linear pass.
            gate_ancestor={}
            for s in ordered:
                k=s["id"];gate_ancestor[k]=k=="corpus-gate" or any(gate_ancestor[d] for d in s.get("depends",[]))
            require(all(gate_ancestor[s["id"]] for s in ordered if s["kind"] == "command"),
                    "command bypasses corpus gate")
            result["coverage_launch"] = coverage.reviewed_launch(source, here, spec, registry, obligations, allowed_tasks=plan["tasks"])
            # Separate state identity whenever the reviewed coverage/round plan changes.
            out = state / ("registry-" + spec["registry_sha256"] + "-coverage-" + spec["coverage_plan_sha256"])
            result["engine_invoked"] = True  # invocation, not proof of model forward
            run = engine.run(registry, source, out, budget)
            result.update(status="COMPLETE_REGISTRY_ONLY" if run["complete"] else "REGISTRY_INCOMPLETE",
                          registry_sha256=spec["registry_sha256"], counts=run["counts"])
        except (OSError, ValueError, KeyError, TypeError) as e:
            result["reason"] = str(e)
        atomic(state / "supervisor-status.json", result)
        return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--state", type=Path, required=True)
    p.add_argument("--launch", type=Path)
    p.add_argument("--basic-free-confirmed", action="store_true")
    p.add_argument("--budget", type=int, default=600)
    a = p.parse_args()
    s = supervise(a.project, a.source, a.state, a.launch, a.basic_free_confirmed, a.budget)
    print(json.dumps(s, sort_keys=True))
    return 0 if s["status"] == "COMPLETE_REGISTRY_ONLY" else 75

if __name__ == "__main__": sys.exit(main())
