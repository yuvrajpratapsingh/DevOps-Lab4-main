# Lab 4 – Advanced Deployment Strategies & Enterprise DevOps

Practical implementation of disaster recovery, GitOps delivery, secure secret management, canary deployment, and a comparative study of advanced deployment strategies.

## Student Details

| Field | Details |
|---|---|
| Name | Yuvraj Pratap Singh |
| Roll Number | 2301010194 |
| Course | DevOps and Automation LAB |
| Course Code | ENSP461 |
| Programme | B.Tech Computer Science and Engineering |
| University | K.R. Mangalam University |

## Implementation Status

| Task | Practical | Status | Verified result |
|---|---|---|---|
| 1 | Disaster Recovery | Completed | Standby failover, exact database restoration, RTO/RPO met |
| 2 | GitOps Delivery | Completed | Argo CD `Synced/Healthy`, v2 reconciliation, drift self-healed |
| 4 | Secret Management | Completed | Vault policy enforcement, HTTP 403 denial, KV rotation 1→2 |
| 5 | Canary Deployment | Completed | 10/25/50/100% rollout, controlled failure, successful rollback |
| 3 | Comparative Report | Completed | Five-strategy analysis; Blue-Green clearly marked theoretical |

Blue-Green deployment was studied theoretically and is not claimed as a practical implementation.

## Measured Results

- Disaster recovery: application failover in **3.39 ms** and database restoration in **45.62 ms**. All three records were recovered with an exact match and SQLite integrity `ok`.
- GitOps: the application reached runtime **v2**, remained `Synced/Healthy`, and Argo CD restored a deliberately drifted ConfigMap from `manual-drift` to `v2`.
- Secret management: an authorized Vault token received `read`, a restricted token received HTTP **403**, and credential rotation advanced KV version **1 → 2** without exposing values.
- Canary deployment: healthy stages processed 200 requests each with **100% success**. The injected v2 failure produced a **10% error rate**, exceeded the predefined 5% threshold, and rollback restored **100% availability**.

## Repository Structure

```text
.
├── Task_1_Disaster_Recovery/
├── Task_2_GitOps/
├── Task_3_Advanced_Report/
├── Task_4_Secret_Management/
├── Task_5_Canary_Deployment/
├── evidence/
├── reports/
├── make_evidence_image.py
├── report_utils.py
└── README.md
```

Each task directory contains its source code, configuration, test automation, report generator, and task-specific evidence.

## Final Reports

- [Task 1 – Disaster Recovery](reports/Task_1_Disaster_Recovery.pdf)
- [Task 2 – GitOps Delivery](reports/Task_2_GitOps_Delivery.pdf)
- [Task 3 – Advanced Deployment Strategies](reports/Task_3_Advanced_Deployment_Strategies_Report.pdf)
- [Task 4 – Secret Management](reports/Task_4_Secret_Management.pdf)
- [Task 5 – Canary Deployment](reports/Task_5_Canary_Deployment.pdf)

The four practical reports contain five A4 pages each. The comparative report contains nine A4 pages. All PDFs were checked for a valid PDF header, EOF marker, and expected page count.

## Prerequisites

- macOS on Apple Silicon
- Python 3.13
- Docker Desktop
- `kubectl` and [Kind](https://kind.sigs.k8s.io/) for Task 2
- Internet access for initial container and Argo CD downloads

Install the PDF dependency locally without changing the system Python environment:

```sh
python3 -m pip install --target .vendor reportlab==4.4.4
```

Flask and Requests are required for the local tests:

```sh
python3 -m pip install Flask==3.1.3 requests
```

## Reproduce the Practical Tasks

Execute the tasks in the required order from the repository root.

### Task 1 – Disaster Recovery

```sh
cd Task_1_Disaster_Recovery
python3 run_dr_test.py
PYTHONPATH='../.vendor' python3 ../make_evidence_image.py \
  evidence/dr_execution.txt evidence/dr_execution.png
PYTHONPATH='../.vendor' python3 generate_report.py
cd ..
```

The test creates a separate SQLite backup, runs primary and standby Flask instances, terminates the primary, verifies standby service, deletes the active rows, restores the backup, and performs exact-content and integrity checks.

### Task 2 – GitOps Delivery

Start Docker Desktop, then run:

```sh
cd Task_2_GitOps
docker build -t lab4-library:v1 app
kind create cluster --config kind-config.yaml
kind load docker-image lab4-library:v1 --name lab4

kubectl create namespace argocd
kubectl apply -n argocd \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl wait --for=condition=Available deployment/argocd-repo-server \
  deployment/argocd-server deployment/argocd-redis \
  -n argocd --timeout=240s
```

The task uses a cluster-internal Git server and an Argo CD `Application` with automated synchronization, pruning, and self-healing. See [the Argo CD application](Task_2_GitOps/argocd/application.yaml), [the Git server manifest](Task_2_GitOps/git-server.yaml), and the saved evidence for the executed reconciliation workflow.

Final drift verification:

```sh
sh run_gitops_evidence.sh
PYTHONPATH='../.vendor' python3 generate_report.py
cd ..
```

### Task 4 – Secret Management

```sh
cd Task_4_Secret_Management
docker pull hashicorp/vault:1.21
sh run_vault_test.sh
PYTHONPATH='../.vendor' python3 generate_report.py
docker rm -f lab4-vault 2>/dev/null || true
cd ..
```

Dummy credentials and tokens are generated only at runtime. The `runtime/` directory is ignored and permission-restricted. Logs, screenshots, source files, and reports contain metadata only—not secret values.

### Task 5 – Canary Deployment

```sh
cd Task_5_Canary_Deployment
python3 run_canary_test.py
PYTHONPATH='../.vendor' python3 generate_report.py
cd ..
```

The script starts stable v1, canary v2, and NGINX; executes every traffic stage; evaluates error-rate and p95 thresholds; injects a controlled v2 failure; verifies rollback; and removes the Compose stack in a `finally` block.

### Task 3 – Comparative Report

Generate this report only after Tasks 1, 2, 4, and 5:

```sh
cd Task_3_Advanced_Report
PYTHONPATH='../.vendor' python3 generate_report.py
cd ..
```

## Evidence

Actual evidence is stored under each task’s `evidence/` directory. It includes:

- terminal-output captures rendered as readable images;
- DR timing and data-integrity results;
- Argo CD and Kubernetes resource status;
- redacted Vault authorization and rotation results; and
- JSON and text canary traffic metrics.

## Cleanup

```sh
docker compose -f Task_5_Canary_Deployment/docker-compose.yaml down
docker rm -f lab4-vault 2>/dev/null || true
kind delete cluster --name lab4
```

Docker Desktop can be stopped manually afterward. Task 1 backups may be retained as practical evidence or removed manually after grading.

## Security Notes

- Only randomly generated dummy credentials are used.
- Runtime Vault material is excluded from Git.
- Evidence records field names and status values, never secret contents.
- The local Vault server uses development mode and must not be treated as production-ready.
- No paid cloud resources or real credentials are required.

## Limitations

- The infrastructure runs on one laptop and therefore does not provide a real separate failure domain.
- Vault development mode uses ephemeral in-memory storage.
- Canary measurements use short local samples rather than production-scale traffic.
- Disaster recovery uses SQLite rather than a replicated production database.
- Blue-Green deployment is theoretical only in this submission.
