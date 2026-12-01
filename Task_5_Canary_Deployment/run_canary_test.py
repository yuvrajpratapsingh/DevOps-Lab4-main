#!/usr/bin/env python3
import json
import shutil
import statistics
import subprocess
import time
from pathlib import Path
import requests

root = Path(__file__).parent.resolve()
runtime = root / "runtime"; evidence = root / "evidence"
runtime.mkdir(exist_ok=True); evidence.mkdir(exist_ok=True)
proxy = "http://127.0.0.1:8090/"
threshold_error = 5.0
threshold_p95 = 250.0

def command(*args, capture=False):
    return subprocess.run(args, cwd=root, check=True, text=True,
                          capture_output=capture)

def route(config):
    shutil.copyfile(root / "configs" / config, runtime / "nginx.conf")
    command("docker", "exec", "lab4-canary-proxy", "nginx", "-s", "reload", capture=True)
    time.sleep(0.8)

def traffic(stage, requests_count=200):
    times=[]; counts={"v1":0,"v2":0,"unknown":0}; success=0; errors=0
    session=requests.Session()
    for _ in range(requests_count):
        start=time.perf_counter()
        try:
            response=session.get(proxy, timeout=2)
            times.append((time.perf_counter()-start)*1000)
            counts[response.headers.get("X-App-Version","unknown")]+=1
            if 200 <= response.status_code < 400: success+=1
            else: errors+=1
        except requests.RequestException:
            times.append((time.perf_counter()-start)*1000); errors+=1; counts["unknown"]+=1
    ordered=sorted(times)
    p95=ordered[max(0, int(len(ordered)*.95)-1)]
    result={"stage":stage,"requests":requests_count,"v1":counts["v1"],"v2":counts["v2"],
            "success":success,"errors":errors,"success_rate_pct":round(success/requests_count*100,2),
            "error_rate_pct":round(errors/requests_count*100,2),
            "avg_ms":round(statistics.mean(times),2),"p95_ms":round(p95,2)}
    result["health_criteria_met"] = result["error_rate_pct"] <= threshold_error and result["p95_ms"] <= threshold_p95
    return result

results=[]
shutil.copyfile(root/"configs"/"10.conf", runtime/"nginx.conf")
try:
    command("docker","compose","up","-d","--build")
    for _ in range(40):
        try:
            if requests.get(proxy,timeout=1).status_code == 200: break
        except requests.RequestException: time.sleep(.5)
    for label,config in (("canary_10_pct","10.conf"),("canary_25_pct","25.conf"),
                         ("canary_50_pct","50.conf"),("canary_100_pct","100.conf")):
        route(config); measured=traffic(label); results.append(measured)
        if not measured["health_criteria_met"]:
            raise RuntimeError(f"healthy rollout threshold failed at {label}")
    requests.post("http://127.0.0.1:8092/control/failure",timeout=2).raise_for_status()
    route("10.conf")
    failed=traffic("controlled_failure_at_10_pct"); results.append(failed)
    rollback_triggered = not failed["health_criteria_met"]
    if rollback_triggered:
        route("rollback.conf")
    after=traffic("rollback_100_pct_stable"); results.append(after)
    summary={"thresholds_defined_before_rollout":{"max_error_rate_pct":threshold_error,"max_p95_ms":threshold_p95},
             "rollback_triggered":rollback_triggered,"availability_after_rollback_pct":after["success_rate_pct"],
             "results":results}
    (evidence/"canary_metrics.json").write_text(json.dumps(summary,indent=2)+"\n")
    lines=["TASK 5 CANARY DEPLOYMENT - ACTUAL EXECUTION EVIDENCE",
           time.strftime("executed_local=%Y-%m-%dT%H:%M:%S%z"),
           f"thresholds_predeclared max_error_rate_pct={threshold_error} max_p95_ms={threshold_p95}"]
    for r in results:
        lines.append("stage={stage} requests={requests} v1={v1} v2={v2} success={success} errors={errors} success_rate_pct={success_rate_pct} error_rate_pct={error_rate_pct} avg_ms={avg_ms} p95_ms={p95_ms} criteria_met={health_criteria_met}".format(**r))
    lines += [f"rollback_triggered={rollback_triggered}",f"availability_after_rollback_pct={after['success_rate_pct']}"]
    (evidence/"canary_execution.txt").write_text("\n".join(lines)+"\n")
    print("\n".join(lines))
finally:
    command("docker","compose","down")
