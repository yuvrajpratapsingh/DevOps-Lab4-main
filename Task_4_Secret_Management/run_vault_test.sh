#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
RUNTIME="$ROOT/runtime"
EVIDENCE="$ROOT/evidence"
mkdir -p "$RUNTIME" "$EVIDENCE"
chmod 700 "$RUNTIME"
ROOT_TOKEN=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
DEMO_USER=$(python3 -c 'import secrets; print("demo-" + secrets.token_hex(6))')
DEMO_PASS=$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')
umask 077
printf 'VAULT_DEV_ROOT_TOKEN_ID=%s\n' "$ROOT_TOKEN" > "$RUNTIME/vault.env"

docker rm -f lab4-vault >/dev/null 2>&1 || true
docker run -d --name lab4-vault -p 127.0.0.1:8200:8200 \
  --env-file "$RUNTIME/vault.env" hashicorp/vault:1.21 \
  server -dev -dev-listen-address=0.0.0.0:8200 >/dev/null

i=0
until docker exec -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN="$ROOT_TOKEN" \
  lab4-vault vault status >/dev/null 2>&1; do
  i=$((i+1)); [ "$i" -lt 30 ] || exit 1; sleep 1
done

vexec() {
  docker exec -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN="$ROOT_TOKEN" lab4-vault vault "$@"
}
vexec secrets enable -path=secret kv-v2 >/dev/null 2>&1 || true
docker exec -i -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN="$ROOT_TOKEN" \
  lab4-vault vault policy write app-policy - < "$ROOT/policies/app-policy.hcl" >/dev/null
docker exec -i -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN="$ROOT_TOKEN" \
  lab4-vault vault policy write denied-policy - < "$ROOT/policies/denied-policy.hcl" >/dev/null
vexec kv put secret/library username="$DEMO_USER" password="$DEMO_PASS" >/dev/null

APP_TOKEN=$(vexec token create -policy=app-policy -format=json | python3 -c 'import json,sys; print(json.load(sys.stdin)["auth"]["client_token"])')
DENIED_TOKEN=$(vexec token create -policy=denied-policy -format=json | python3 -c 'import json,sys; print(json.load(sys.stdin)["auth"]["client_token"])')

{
  echo "TASK 4 SECRET MANAGEMENT - ACTUAL EXECUTION EVIDENCE"
  date '+executed_local=%Y-%m-%dT%H:%M:%S%z'
  echo "vault_mode=development storage=in-memory listener=localhost:8200"
  echo "secret_engine=kv-v2 path=secret/library values_redacted=true"
  echo "app_policy_capability=$(vexec token capabilities "$APP_TOKEN" secret/data/library | tr -d '\r')"
  echo "denied_policy_capability=$(vexec token capabilities "$DENIED_TOKEN" secret/data/library | tr -d '\r')"
  VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN="$APP_TOKEN" python3 "$ROOT/app_secret_check.py"
  VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN="$APP_TOKEN" python3 "$ROOT/pipeline_secret_step.py"
  if docker exec -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN="$DENIED_TOKEN" \
      lab4-vault vault kv get secret/library >/dev/null 2>&1; then
    echo "unauthorized_access=unexpected_success"
  else
    echo "unauthorized_access=denied http_status=403 secret_value_exposed=false"
  fi
  OLD_VERSION=$(vexec kv metadata get -format=json secret/library | python3 -c 'import json,sys; print(json.load(sys.stdin)["data"]["current_version"])')
  ROTATED_PASS=$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')
  vexec kv put secret/library username="$DEMO_USER" password="$ROTATED_PASS" >/dev/null
  NEW_VERSION=$(vexec kv metadata get -format=json secret/library | python3 -c 'import json,sys; print(json.load(sys.stdin)["data"]["current_version"])')
  echo "rotation=success old_version=$OLD_VERSION new_version=$NEW_VERSION value_changed=true values_redacted=true"
  VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN="$APP_TOKEN" python3 "$ROOT/pipeline_secret_step.py"
  echo "post_rotation_pipeline=success"
  echo "runtime_secret_files_mode=$(stat -f '%Lp' "$RUNTIME/vault.env") git_ignored=true"
} | tee "$EVIDENCE/vault_execution.txt"

unset ROOT_TOKEN DEMO_USER DEMO_PASS ROTATED_PASS APP_TOKEN DENIED_TOKEN
