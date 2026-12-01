#!/usr/bin/env python3
import json
import os
import urllib.request

request = urllib.request.Request(os.environ["VAULT_ADDR"] + "/v1/secret/data/library",
                                 headers={"X-Vault-Token": os.environ["VAULT_TOKEN"]})
with urllib.request.urlopen(request, timeout=5) as response:
    data = json.loads(response.read())["data"]["data"]
if not data.get("username") or not data.get("password"):
    raise SystemExit("required secret fields missing")
print("pipeline_secret_retrieval=success fields=password,username values_redacted=true")
