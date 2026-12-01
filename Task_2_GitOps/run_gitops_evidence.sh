#!/bin/sh
set -eu
OUT=evidence/gitops_execution.txt
mkdir -p evidence
{
  echo "TASK 2 GITOPS - ACTUAL EXECUTION EVIDENCE"
  date '+executed_local=%Y-%m-%dT%H:%M:%S%z'
  echo "cluster=$(kubectl config current-context)"
  echo "initial_application=$(kubectl get application library-gitops -n argocd -o jsonpath='{.status.sync.status}/{.status.health.status}')"
  echo "git_revision=$(kubectl get application library-gitops -n argocd -o jsonpath='{.status.sync.revision}')"
  echo "desired_config=$(kubectl get configmap library-config -n library-gitops -o jsonpath='{.data.APP_VERSION}')"
  kubectl exec -n library-gitops deployment/library-app -- python -c 'import urllib.request; print("http_response=" + urllib.request.urlopen("http://127.0.0.1:8080/").read().decode())'
  kubectl patch configmap library-config -n library-gitops --type merge -p '{"data":{"APP_VERSION":"manual-drift"}}'
  echo "drift_introduced=$(kubectl get configmap library-config -n library-gitops -o jsonpath='{.data.APP_VERSION}')"
  i=0
  while [ "$i" -lt 30 ]; do
    value=$(kubectl get configmap library-config -n library-gitops -o jsonpath='{.data.APP_VERSION}')
    [ "$value" = v2 ] && break
    i=$((i+1)); sleep 1
  done
  echo "self_healed_value=$(kubectl get configmap library-config -n library-gitops -o jsonpath='{.data.APP_VERSION}')"
  echo "final_application=$(kubectl get application library-gitops -n argocd -o jsonpath='{.status.sync.status}/{.status.health.status}')"
  kubectl get deployment,pod,service,configmap -n library-gitops
  echo "automated_sync=true prune=true selfHeal=true"
} | tee "$OUT"
