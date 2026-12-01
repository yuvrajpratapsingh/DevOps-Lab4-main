#!/usr/bin/env python3
import json
import os
import urllib.request

url = os.environ.get("VAULT_ADDR", "http://127.0.0.1:8200") + "/v1/secret/data/library"
request = urllib.request.Request(url, headers={"X-Vault-Token": os.environ["VAULT_TOKEN"]})
with urllib.request.urlopen(request, timeout=5) as response:
    values = json.loads(response.read())["data"]["data"]
required = {"username", "password"}
print(json.dumps({"application_secret_loaded": required.issubset(values),
                  "fields": sorted(values), "values_redacted": True}))
