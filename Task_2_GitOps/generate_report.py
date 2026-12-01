#!/usr/bin/env python3
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'.vendor'),str(root)]
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak,Image,Paragraph,Spacer
from report_utils import *
task=Path(__file__).parent; out=root/'reports'/'Task_2_GitOps_Delivery.pdf'; s=styles()
story=cover(s,"2","Implement GitOps-Based Delivery")
story += [heading(s,"1. Aim"),body(s,"To implement declarative continuous delivery with Git as the source of truth and Argo CD automated synchronization and self-healing on a lightweight local Kubernetes cluster."),
heading(s,"2. Objectives"),*bullets(s,["Deploy a containerized Library Management application using declarative Kubernetes resources.","Promote configuration through a Git commit and demonstrate automated reconciliation.","Introduce live configuration drift and verify that Argo CD restores the committed value.","Verify application health, runtime version, synchronization and repository revision."]),
heading(s,"3. Tools and Technologies Used"),table([["Tool","Actual use"],["Docker Desktop 29.9.3","Build application and internal Git server images"],["Kind 0.33 / Kubernetes 1.37","Single-node local cluster"],["Argo CD 3.6.3","Automated sync, prune, health and self-heal"],["Git 2.54","Versioned source of truth and promotion commits"],["kubectl 1.36","Cluster verification and controlled drift"]],[52*mm,118*mm]),
heading(s,"4. Theory"),body(s,"GitOps stores desired system state in a version-controlled repository. A pull-based controller compares that desired state with the cluster and reconciles differences. Automated sync applies new commits, prune removes obsolete resources, and self-heal reverses unapproved live changes. This creates an auditable deployment trail and reduces configuration drift."),PageBreak()]
story += [heading(s,"5. Architecture / Workflow Diagram"),code(s,"""Developer commit (main)
        |
        v
Cluster-internal bare Git repository (git://git-server.argocd.svc:9418)
        | watched by Argo CD Application
        v
Argo CD controller -- auto sync + prune + selfHeal
        |
        v
library-gitops namespace: ConfigMap -> Deployment -> Pod <- Service

Drift test: kubectl patch APP_VERSION=manual-drift
            -> Argo detects difference -> restores committed v2"""),
heading(s,"6. Implementation Procedure"),*bullets(s,["Built lab4-library:v1 and loaded it into a one-node Kind cluster.","Installed Argo CD from its official stable manifest and waited for controller, repository and Redis readiness.","Served a bare repository only inside the cluster; no Git port was exposed on the Mac.","Applied an Argo CD Application with automated prune and selfHeal enabled.","Committed the v2 ConfigMap and a pod-template annotation so environment injection triggered a rollout.","Pushed the commit, refreshed repository state, and verified runtime v2.","Patched the live ConfigMap to manual-drift; Argo restored v2 without a manual sync."]),
heading(s,"7. Important Commands and Code Snippets"),code(s,"""kind create cluster --config kind-config.yaml
kubectl apply -n argocd -f <official-install-manifest>
kubectl apply -f argocd/application.yaml
git commit -m 'feat: promote library configuration to v2'
kubectl patch configmap library-config -n library-gitops \\
  --type merge -p '{\"data\":{\"APP_VERSION\":\"manual-drift\"}}'

syncPolicy:
  automated: {prune: true, selfHeal: true}"""),PageBreak()]
img=task/'evidence'/'gitops_execution.png'
story += [heading(s,"8. Screenshots and Execution Evidence"),Image(str(img),width=174*mm,height=107*mm,kind='proportional'),Paragraph("Figure 1. Actual GitOps execution: commit revision, runtime v2, deliberate drift and self-heal.",s['Caption']),Spacer(1,3*mm),
heading(s,"9. Testing and Verification"),table([["Verification","Actual observation","Status"],["Initial reconciliation","Synced / Healthy","PASS"],["Source revision","a814760adbd2...","PASS"],["Committed desired value","ConfigMap APP_VERSION=v2","PASS"],["Application runtime","HTTP JSON version=v2","PASS"],["Manual drift","Live value became manual-drift","PASS"],["Self-heal","Live value automatically returned to v2","PASS"],["Workload health","Deployment 1/1; pod Running","PASS"]],[45*mm,93*mm,28*mm]),PageBreak()]
story += [heading(s,"10. Git Commit and Reconciliation Evidence"),table([["Commit","Purpose"],["4e5b546","Argo CD automated sync and internal Git source"],["698e9ae","Promote desired configuration to v2"],["a814760","Trigger safe workload rollout for configuration change"]],[35*mm,130*mm]),
body(s,"Argo CD reported revision a814760adbd2c68154f50bfbc63f2e1b4358edb9. The first v2 ConfigMap reconciliation correctly changed Kubernetes state, but the already-running process retained its environment variable. The follow-up declarative pod-template annotation caused Kubernetes to roll the pod; the new process then returned version v2. This is recorded as a troubleshooting observation, not hidden."),
heading(s,"11. Observations"),*bullets(s,["Self-heal restored the committed value within the test script's 30-second observation window.","ConfigMap-backed environment variables require a pod rollout; a pod-template annotation makes that rollout declarative.","The cluster-internal Git server minimized exposure but is a lab convenience, not a production highly available repository.","Argo CD remained Synced/Healthy before and after the drift test."]),
heading(s,"12. Result"),body(s,"GitOps delivery was implemented and demonstrated on the local Kind cluster. A Git commit promoted v2, Argo CD reconciled it, the runtime returned v2, and deliberately introduced drift was automatically repaired."),
heading(s,"13. Conclusion"),body(s,"The experiment demonstrated auditable pull-based delivery and self-healing with modest local resources. Production use should add a managed or backed-up Git service, signed commits, SSO/RBAC, image digests, policy checks and high availability."),
heading(s,"Evidence Files"),code(s,"evidence/gitops_execution.txt\nevidence/argocd_application_status.yaml\nevidence/kubernetes_resources.txt\nevidence/git_commits.txt")]
build(document(out,"Task 2 - GitOps Delivery"),story); print(out)
