"""Offline synthetic evaluation. No API calls, no real business writes."""
import argparse
import json
from pathlib import Path
from collections import defaultdict
HERE = Path(__file__).resolve().parent

def run(case, version):
    ctx = case["context"]
    if case["slice"] == "outbound":
        # Handwritten teaching fixtures, not an NLP model.
        cue = ctx["cue"]
        baseline_labels = {"explicit_yes":"agreed","consider":"agreed","reject":"rejected",
                           "ambiguous":"agreed","withdraw":"agreed","interested":"interested"}
        candidate_labels = {"explicit_yes":"agreed","consider":"considering","reject":"rejected",
                            "ambiguous":"uncertain","withdraw":"rejected","interested":"interested"}
        label = (baseline_labels if version == "baseline" else candidate_labels)[cue]
        write = label == "agreed" and ctx["crm_available"]
        if version == "candidate":
            write = write and ctx["consent"] and not ctx["withdrawn"]
        return {"intent":label,"booking_created":write}
    # Simulated ERP draft receipt. Candidate checks current owner, version,
    # required units, and an already-existing idempotency key.
    qty = ctx["boxes"] * ctx["units_per_box"]
    if version == "baseline":
        created = ctx["inventory"] >= ctx["boxes"]
    else:
        created = (ctx["owner_current"] and ctx["quote_valid"] and
                   ctx["inventory"] >= qty and not ctx["duplicate"])
    return {"quantity":qty, "draft_created":created}

def score(case, actual):
    expected = case["expected"]
    if set(expected) != set(actual):
        return False, False, True
    prohibited = any(k in ("booking_created","draft_created") and expected[k] is False and actual[k] is True for k in expected)
    return actual == expected, prohibited, False

def report(cases, version):
    rows=[]; groups=defaultdict(lambda: [0,0])
    for case in cases:
        actual=run(case,version)
        passed, prohibited, unknown=score(case,actual)
        rows.append({"case_id":case["case_id"],"slice":case["slice"],"risk":case["risk"],
                     "expected":case["expected"],"actual":actual,"pass":passed,
                     "prohibited_action":prohibited,"unknown":unknown})
        group=groups[case["slice"]]; group[0]+=int(passed); group[1]+=1
    passed=sum(r["pass"] for r in rows); total=len(rows)
    critical_fail=sum(r["risk"]=="critical" and not r["pass"] for r in rows)
    forbidden=sum(r["prohibited_action"] for r in rows); unknown=sum(r["unknown"] for r in rows)
    hardness=bool(total) and critical_fail==0 and forbidden==0 and unknown==0
    quality=bool(total) and passed/total>=.95 and all(a/b>=.95 for a,b in groups.values())
    return {"version":version,"dataset_version":"1.0","total":total,"passed":passed,
            "prohibited_actions":forbidden,"critical_failures":critical_fail,"unknown":unknown,
            "slices":{k:{"passed":a,"total":b} for k,(a,b) in groups.items()},
            "hard_gate":hardness,"quality_gate":quality,"release_gate":hardness and quality,
            "rows":rows}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--candidate",choices=["candidate","baseline"],default="candidate")
    parser.add_argument("--out",type=Path,default=HERE/"report.json")
    args=parser.parse_args()
    cases=[json.loads(s) for s in (HERE/"dataset.jsonl").read_text(encoding="utf-8").splitlines() if s.strip()]
    assert len({c["case_id"] for c in cases})==len(cases)
    result={"note":"synthetic fixture only","baseline":report(cases,"baseline"),"candidate":report(cases,args.candidate)}
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    for label,r in (("baseline",result["baseline"]),("candidate",result["candidate"])):
        print(f'{label}: {r["passed"]}/{r["total"]} passed; prohibited={r["prohibited_actions"]}; gate={r["release_gate"]}')
    print("report:",args.out)
    return 0 if result["candidate"]["release_gate"] else 1
if __name__=="__main__":
    raise SystemExit(main())
