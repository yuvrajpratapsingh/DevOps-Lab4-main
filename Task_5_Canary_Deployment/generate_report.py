#!/usr/bin/env python3
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]; sys.path[:0]=[str(root/'.vendor'),str(root)]
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak,Image,Paragraph,Spacer
from report_utils import *
task=Path(__file__).parent; out=root/'reports'/'Task_5_Canary_Deployment.pdf'; s=styles()
metrics=json.loads((task/'evidence'/'canary_metrics.json').read_text())
story=cover(s,"5","Implement a Canary Deployment Strategy")
story += [heading(s,"1. Aim"),body(s,"To progressively expose a new application version through NGINX weighted routing, evaluate measurable health criteria, inject a controlled canary failure, and verify automatic-decision rollback to the stable version."),
heading(s,"2. Objectives"),*bullets(s,["Run stable v1 and canary v2 simultaneously.","Route 10%, 25%, 50% and 100% of measured traffic to v2.","Measure counts, success/error rates, average latency and p95 response time.","Declare thresholds before rollout and gate every healthy stage.","Inject v2 HTTP 500 responses, trigger rollback, and verify stable availability."]),
heading(s,"3. Tools and Technologies Used"),table([["Tool","Purpose"],["Docker Compose","Isolated v1, v2 and proxy lifecycle"],["NGINX 1.29 Alpine","Weighted round-robin traffic routing and reload"],["Flask 3.1","Versioned application and controlled failure endpoint"],["Python requests","1,200 measured HTTP requests across six stages"],["Python statistics","Average and p95 latency calculations"]],[52*mm,118*mm]),
heading(s,"4. Theory"),body(s,"A canary rollout exposes a new release to a small traffic sample before expanding it. Measurements at each gate limit blast radius. This experiment predeclared an error-rate threshold of 5% and a p95 latency threshold of 250 ms. NGINX weights implemented the requested progression. A failed gate selected the stable-only configuration and reloaded NGINX without stopping v1."),PageBreak()]
story += [heading(s,"5. Architecture / Workflow Diagram"),code(s,"""Traffic generator (200 requests per stage)
                    |
                    v
          NGINX weighted upstream
           /                 \\
 stable Flask v1          canary Flask v2
 healthy throughout       healthy -> controlled HTTP 500

10% -> 25% -> 50% -> 100% (only if error<=5% and p95<=250ms)
failure test at 10% -> error=10% -> threshold breach -> 100% stable rollback"""),
heading(s,"6. Implementation Procedure"),*bullets(s,["Built one immutable application image and ran it with APP_VERSION=v1 and v2.","Mounted a stage-specific NGINX upstream configuration and performed graceful reloads.","Sent 200 sequential requests per stage, reading X-App-Version and status code for attribution.","Calculated success rate, error rate, average latency and the nearest-rank p95.","Advanced only when both predefined criteria passed.","After a successful 100% v2 stage, activated controlled failure in v2 and returned to 10% exposure.","Observed a 10% error rate, selected stable-only routing, then sent 200 verification requests.","Docker Compose removed all three containers and the network in the finally block."]),
heading(s,"7. Important Commands and Code Snippets"),code(s,"""docker compose up -d --build
docker exec lab4-canary-proxy nginx -s reload

upstream app_backend {
  server stable:8080 weight=9;
  server canary:8080 weight=1;
}

criteria = error_rate_pct <= 5.0 and p95_ms <= 250.0
if not criteria: load rollback.conf  # stable only"""),PageBreak()]
img=task/'evidence'/'canary_execution.png'
story += [heading(s,"8. Screenshots and Execution Evidence"),Image(str(img),width=174*mm,height=104*mm,kind='proportional'),Paragraph("Figure 1. Actual stage metrics, controlled failure decision and post-rollback availability.",s['Caption']),Spacer(1,3*mm),
heading(s,"9. Testing and Verification"),table([["Stage","v1/v2","Success","Error","Avg / p95 ms","Gate"],
 ["10%","180 / 20","100%","0%","10.65 / 19.33","PASS"],
 ["25%","150 / 50","100%","0%","7.58 / 11.32","PASS"],
 ["50%","100 / 100","100%","0%","8.09 / 11.25","PASS"],
 ["100%","0 / 200","100%","0%","9.17 / 11.68","PASS"],
 ["Failed v2 at 10%","180 / 20","90%","10%","7.00 / 9.09","FAIL"],
 ["Rollback","200 / 0","100%","0%","6.89 / 10.17","PASS"]],
 [34*mm,25*mm,25*mm,22*mm,38*mm,20*mm],font=7.2),PageBreak()]
story += [heading(s,"10. Rollout and Rollback Analysis"),body(s,"All four healthy gates met both criteria. Distribution matched the configured weights exactly over each 200-request sample. Controlled failure caused every routed v2 request to return HTTP 500: 20 errors and a measured 10% error rate. Since 10% exceeded the predefined 5% maximum, rollback was triggered. Stable-only routing then returned 200 successes, zero errors and 100% availability."),
table([["Decision input","Threshold","Measured","Decision"],["Healthy-stage error","≤ 5%","0% at all gates","Advance"],["Healthy-stage p95","≤ 250 ms","maximum 19.33 ms","Advance"],["Failure-stage error","≤ 5%","10%","Rollback"],["Post-rollback success","100% target","100%","Available"]],[42*mm,38*mm,48*mm,35*mm]),
heading(s,"11. Observations"),*bullets(s,["Weighted round-robin produced exact ratios because the sample size was divisible by each weight total.","p95 stayed well below the limit; the failure decision was driven solely by error rate.","The stable process remained live throughout, enabling a fast configuration-only rollback.","A 200-request local sample demonstrates mechanics, not production statistical confidence."]),
heading(s,"12. Result"),body(s,"The v2 canary progressed through 10%, 25%, 50% and 100% after passing health gates. A controlled v2 failure breached the error threshold and caused a verified rollback to v1 with 100% post-rollback availability."),
heading(s,"13. Conclusion"),body(s,"The experiment shows how progressive exposure and objective gates reduce release risk. Production use should add concurrent load, longer observation windows, centralized metrics, automated controller integration, authentication for control endpoints, and multiple stable replicas."),
heading(s,"Evidence Files"),code(s,"evidence/canary_execution.txt\nevidence/canary_metrics.json\nevidence/canary_execution.png\nconfigs/{10,25,50,100,rollback}.conf")]
build(document(out,"Task 5 - Canary Deployment"),story); print(out)
