#!/usr/bin/env python3
"""Compute applicability, evidence sufficiency, and candidate conclusions."""

from __future__ import annotations
import argparse, json, sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Install with: python -m pip install pyyaml", file=sys.stderr)
    sys.exit(2)

SECTIONS = ("classes","predicates","sources","instances","assertions","rules","competency_questions")

def yload(path):
    with Path(path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def merge(a,b):
    out=dict(a)
    for s in SECTIONS: out[s]=list(a.get(s,[]) or [])+list(b.get(s,[]) or [])
    out["_reqs"]=list(a.get("_reqs",[]) or [])+list(b.get("_reqs",[]) or [])
    meta=dict(a.get("ontology",{}) or {}); meta.update(b.get("ontology",{}) or {}); out["ontology"]=meta
    return out

def load_model(path, seen=None):
    path=Path(path).resolve(); seen=set() if seen is None else set(seen)
    if path in seen: raise ValueError(f"Circular ontology import detected at {path}")
    seen.add(path); raw=yload(path)
    model={s:[] for s in SECTIONS}; model["ontology"]={}; model["_reqs"]=[]
    for rel in raw.get("imports",[]) or []:
        p=(path.parent/rel).resolve()
        if not p.exists(): raise FileNotFoundError(f"Ontology import not found: {rel} (from {path})")
        model=merge(model,load_model(p,seen))
    local={s:list(raw.get(s,[]) or []) for s in SECTIONS}
    local["ontology"]=dict(raw.get("ontology",{}) or {})
    local["_reqs"]=[(path.parent/r).resolve() for r in raw.get("requirement_catalogs",[]) or []]
    return merge(model,local)

def prop(obj,key,default=None): return (obj.get("properties") or {}).get(key,default)

def pdate(v):
    if isinstance(v,datetime): return v.date()
    if isinstance(v,date): return v
    if isinstance(v,str):
        try: return date.fromisoformat(v[:10])
        except ValueError: return None
    return None

class Graph:
    def __init__(self,model):
        items=list(model.get("instances",[]) or [])
        for path in model.get("_reqs",[]) or []:
            cat=yload(path)
            for r in cat.get("requirements",[]) or []:
                x=dict(r); x.setdefault("type","Requirement"); items.append(x)
        self.inst={x.get("id"):x for x in items if x.get("id")}
        self.out=defaultdict(list); self.inc=defaultdict(list)
        for a in model.get("assertions",[]) or []:
            s,p,o=a.get("subject"),a.get("predicate"),a.get("object")
            if s and p and o: self.out[s].append((p,o)); self.inc[o].append((p,s))
    def outgoing(self,s,p): return [o for pred,o in self.out.get(s,[]) if pred==p]
    def incoming(self,o,p): return [s for pred,s in self.inc.get(o,[]) if pred==p]

def res(status,detail,**kw): return {"status":status,"detail":detail,**kw}
def targets(g,subjects,pred): return [t for s in subjects for t in g.outgoing(s,pred)]

def eval_graph(g,subjects,c,asof):
    kind=c.get("kind")
    if not subjects: return res("unknown","assessment has no subject")
    if kind=="property_equals":
        k,e=c.get("property"),c.get("equals"); vals=[prop(g.inst.get(s,{}),k) for s in subjects]
        if any(v==e for v in vals): return res("pass",f"subject property {k}={e!r}")
        if all(v is None for v in vals): return res("unknown",f"subject property {k} is unavailable")
        return res("fail",f"no subject has {k}={e!r}; observed {vals!r}")
    if kind=="relation_exists":
        p=c.get("predicate"); n=sum(len(g.outgoing(s,p)) for s in subjects); minimum=int(c.get("min_count",1))
        if n>=minimum: return res("pass",f"{p} count {n} meets minimum {minimum}",count=n)
        return res(c.get("missing_result","unknown") if n==0 else "fail",f"{p} count {n} is below minimum {minimum}",count=n)
    if kind=="related_target_property":
        p,k,e=c.get("predicate"),c.get("target_property"),c.get("equals"); ts=targets(g,subjects,p); vals=[prop(g.inst.get(t,{}),k) for t in ts]
        if any(v==e for v in vals): return res("pass",f"{p} target has {k}={e!r}",targets=ts)
        if not ts: return res(c.get("missing_result","unknown"),f"no {p} target exists")
        if all(v is None for v in vals): return res("unknown",f"{p} targets do not expose {k}",targets=ts)
        return res("fail",f"no {p} target has {k}={e!r}; observed {vals!r}",targets=ts)
    if kind=="related_target_required_properties":
        p=c.get("predicate"); req=list(c.get("required_properties") or []); ts=targets(g,subjects,p)
        if not ts: return res(c.get("missing_result","unknown"),f"no {p} target exists")
        good=[]; missing={}
        for t in ts:
            absent=[k for k in req if prop(g.inst.get(t,{}),k) in (None,"",[])]
            if absent: missing[t]=absent
            else: good.append(t)
        ok=(len(good)==len(ts)) if c.get("target_mode","any")=="all" else bool(good)
        return res("pass",f"{p} target required properties are present",targets=good) if ok else res("fail",f"{p} targets missing required properties {missing!r}",targets=ts)
    if kind=="two_hop_target_property":
        a,b,k,e=c.get("first_predicate"),c.get("second_predicate"),c.get("target_property"),c.get("equals")
        mids=targets(g,subjects,a); ts=[t for m in mids for t in g.outgoing(m,b)]; vals=[prop(g.inst.get(t,{}),k) for t in ts]
        if any(v==e for v in vals): return res("pass",f"path {a}/{b} reaches {k}={e!r}",targets=ts)
        if not mids: return res(c.get("missing_result","unknown"),f"no {a} relationship exists")
        if not ts: return res(c.get("missing_result","unknown"),f"{a} targets have no {b} relationship")
        return res("fail",f"path {a}/{b} has no target with {k}={e!r}; observed {vals!r}",targets=ts)
    if kind=="inverse_relation_exists":
        p,typ=c.get("predicate"),c.get("source_type"); found=[x for s in subjects for x in g.incoming(s,p) if not typ or g.inst.get(x,{}).get("type")==typ]
        return res("pass",f"incoming {p} exists",sources=found) if found else res(c.get("missing_result","unknown"),f"no incoming {p} exists")
    if kind=="related_date_max_age":
        if not asof: return res("unknown","assessment date unavailable")
        p,k,limit=c.get("predicate"),c.get("date_property"),int(c.get("max_age_days",0)); ds=[]
        for t in targets(g,subjects,p):
            d=pdate(prop(g.inst.get(t,{}),k))
            if d: ds.append((d,t))
        if not ds: return res(c.get("missing_result","unknown"),f"no dated {p} record with {k}")
        newest,t=max(ds); age=(asof-newest).days
        return res("pass",f"newest {p} {t} is {age} days old",age_days=age,target=t) if age<=limit else res("fail",f"newest {p} {t} is {age} days old; limit {limit}",age_days=age,target=t)
    return res("unknown",f"unsupported graph criterion {kind!r}")

def collection_evidence(g,collections,pred="contains_evidence"): return [e for c in collections for e in g.outgoing(c,pred)]

def eval_collection(g,collections,c):
    kind=c.get("kind"); ev=collection_evidence(g,collections,c.get("contains_predicate","contains_evidence")); typ=c.get("evidence_type")
    candidates=[e for e in ev if not typ or prop(g.inst.get(e,{}),"evidence_type")==typ]
    if kind=="collection_min_count":
        m=int(c.get("min_count",1)); n=len(candidates)
        return res("pass",f"collection evidence count {n} meets minimum {m}",evidence=candidates) if n>=m else res("fail",f"collection evidence count {n} below minimum {m}",evidence=candidates)
    if kind=="collection_required_properties":
        req=list(c.get("required_properties") or [])
        if not candidates: return res("fail","collection has no candidate evidence for required-property check")
        good=[]; missing={}
        for e in candidates:
            absent=[k for k in req if prop(g.inst.get(e,{}),k) in (None,"",[])]
            if absent: missing[e]=absent
            else: good.append(e)
        ok=(len(good)==len(candidates)) if c.get("evidence_mode","any")=="all" else bool(good)
        return res("pass","required evidence properties are present",evidence=good) if ok else res("fail",f"candidate evidence missing required properties {missing!r}",evidence=candidates)
    if kind=="collection_contains_value":
        k,want=c.get("property"),c.get("value"); observed={}
        for e in candidates:
            v=prop(g.inst.get(e,{}),k); observed[e]=v
            if (isinstance(v,(list,tuple,set)) and want in v) or (isinstance(v,str) and isinstance(want,str) and want in v) or v==want:
                return res("pass",f"collection evidence contains {want!r} in {k}",evidence=[e])
        return res("fail","collection has no candidate evidence for value check") if not candidates else res("fail",f"collection does not contain {want!r} in {k}; observed {observed!r}",evidence=candidates)
    if kind=="collection_property_consensus":
        k=c.get("property"); vals=[prop(g.inst.get(e,{}),k) for e in candidates]; vals=[v for v in vals if v is not None]; distinct=sorted({str(v) for v in vals})
        if not vals: return res("unknown",f"collection evidence has no values for {k}",evidence=candidates)
        return res("pass",f"collection agrees on {k}={distinct[0]!r}",evidence=candidates,values=distinct) if len(distinct)==1 else res("conflict",f"collection has conflicting {k} values {distinct!r}",evidence=candidates,values=distinct)
    return res("unknown",f"unsupported collection criterion {kind!r}")

def coverage(g,collections):
    if not collections: return "unknown"
    states=[prop(g.inst.get(c,{}),"coverage","unknown") for c in collections]
    if "conflicting" in states: return "conflicting"
    if all(x=="complete" for x in states): return "complete"
    if any(x=="partial" for x in states): return "partial"
    return "unknown"

def app_state(checks,mode="all"):
    states=[x["status"] for x in checks]
    if not states: return "unknown"
    if mode=="any":
        if "pass" in states: return "applicable"
        return "not_applicable" if all(x=="fail" for x in states) else "unknown"
    if "fail" in states: return "not_applicable"
    return "applicable" if all(x=="pass" for x in states) else "unknown"

def evidence_state(checks,cov,app):
    if app=="not_applicable": return "not_required","not_applicable"
    if app!="applicable": return "unknown","undetermined"
    states=[x["status"] for x in checks]
    if not states: return "insufficient","undetermined"
    if "conflict" in states: return "conflicting","undetermined"
    if all(x=="pass" for x in states): return "sufficient","appears_satisfied"
    if "unknown" in states: return ("partial" if cov in {"complete","partial"} else "insufficient"),"undetermined"
    if cov=="complete": return "sufficient","appears_not_satisfied"
    if cov=="partial": return "partial","undetermined"
    return "insufficient","undetermined"

def evaluate(model,policy):
    g=Graph(model); pm=policy.get("policy",{}) or {}; sel=pm.get("assessment_selector",{"property":"evaluation_mode","equals":"computed"})
    apps={x["id"]:x for x in policy.get("applicability_rules",[]) or [] if x.get("id")}; profiles={x["id"]:x for x in policy.get("evidence_profiles",[]) or [] if x.get("id")}
    asof=pdate((model.get("ontology") or {}).get("assessment_date")); rows=[]; errors=[]
    for aid,a in g.inst.items():
        if a.get("type")!="ObligationAssessment" or prop(a,sel.get("property","evaluation_mode"))!=sel.get("equals","computed"): continue
        subjects=g.outgoing(aid,"assesses_subject"); arid=prop(a,"applicability_rule"); epid=prop(a,"evidence_profile"); ar,ep=apps.get(arid),profiles.get(epid)
        if not ar: errors.append(f"{aid}: applicability rule {arid!r} not found"); continue
        if not ep: errors.append(f"{aid}: evidence profile {epid!r} not found"); continue
        ac=[{"id":c.get("id"),**eval_graph(g,subjects,c,asof)} for c in ar.get("conditions",[]) or []]; app=app_state(ac,ar.get("mode","all"))
        cols=g.outgoing(aid,pm.get("collection_predicate","uses_evidence_collection")); cov=coverage(g,cols); ec=[]
        for c in ep.get("criteria",[]) or []:
            r=eval_collection(g,cols,c) if str(c.get("kind","")).startswith("collection_") else eval_graph(g,subjects,c,asof)
            ec.append({"id":c.get("id"),**r})
        ev,candidate=evidence_state(ec,cov,app)
        declared={"applicability_state":prop(a,"applicability_state"),"evidence_state":prop(a,"evidence_state"),"candidate_conclusion":prop(a,"candidate_conclusion")}; computed={"applicability_state":app,"evidence_state":ev,"candidate_conclusion":candidate}
        drift={k:{"declared":declared[k],"computed":computed[k]} for k in computed if declared[k] is not None and declared[k]!=computed[k]}
        rows.append({"assessment_id":aid,"requirement_ids":g.outgoing(aid,"assesses_requirement"),"subject_ids":subjects,"applicability_rule":arid,"evidence_profile":epid,"evidence_collection_ids":cols,"evidence_collection_coverage":cov,**computed,"applicability_checks":ac,"evidence_checks":ec,"declared_state_drift":drift})
    counts=defaultdict(int)
    for r in rows:
        for prefix,key in (("applicability","applicability_state"),("evidence","evidence_state"),("candidate","candidate_conclusion")): counts[f"{prefix}:{r[key]}"]+=1
    return {"policy_id":pm.get("id"),"ontology":(model.get("ontology") or {}).get("name"),"assessment_date":asof.isoformat() if asof else None,"evaluated_assessments":len(rows),"errors":errors,"summary":dict(sorted(counts.items())),"assessments":rows}

def print_report(r):
    print(f"Ontology: {r.get('ontology')}\nEvaluation policy: {r.get('policy_id')}\nAssessment date: {r.get('assessment_date')}\nEvaluated assessments: {r.get('evaluated_assessments')} | Errors: {len(r.get('errors') or [])}")
    if r.get("errors"):
        print("\nERRORS"); [print(f"- {x}") for x in r["errors"]]
    print("\nASSESSMENTS")
    for x in r.get("assessments",[]):
        print(f"- {x['assessment_id']}: applicability={x['applicability_state']} | evidence={x['evidence_state']} | candidate={x['candidate_conclusion']} | collection={x['evidence_collection_coverage']}")
        for c in x["applicability_checks"]: print(f"  applicability/{c.get('id')}: {c['status']} — {c['detail']}")
        for c in x["evidence_checks"]: print(f"  evidence/{c.get('id')}: {c['status']} — {c['detail']}")
        if x["declared_state_drift"]: print(f"  declared-state-drift: {x['declared_state_drift']}")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("ontology",type=Path); ap.add_argument("policy",type=Path); ap.add_argument("--json-out",type=Path); ap.add_argument("--fail-on-drift",action="store_true"); args=ap.parse_args()
    try: report=evaluate(load_model(args.ontology),yload(args.policy))
    except (FileNotFoundError,ValueError) as e: print(f"ERROR: {e}",file=sys.stderr); return 1
    print_report(report)
    if args.json_out: args.json_out.parent.mkdir(parents=True,exist_ok=True); args.json_out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    if report["errors"]: return 1
    if args.fail_on_drift and any(x["declared_state_drift"] for x in report["assessments"]): return 1
    return 0

if __name__=="__main__": raise SystemExit(main())
