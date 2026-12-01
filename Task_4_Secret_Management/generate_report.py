#!/usr/bin/env python3
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]; sys.path[:0]=[str(root/'.vendor'),str(root)]
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak,Image,Paragraph,Spacer
from report_utils import *
task=Path(__file__).parent; out=root/'reports'/'Task_4_Secret_Management.pdf'; s=styles()
story=cover(s,"4","Implement Secret Management for the Pipeline")
story += [heading(s,"1. Aim"),body(s,"To use HashiCorp Vault for policy-controlled runtime secret retrieval, pipeline integration, denied-access verification and credential rotation without exposing secret material."),
heading(s,"2. Objectives"),*bullets(s,["Run a lightweight local Vault environment with a KV v2 secret engine.","Generate dummy credentials and tokens only at runtime.","Apply least-privilege allow and explicit-deny policies.","Demonstrate application and pipeline retrieval, unauthorized denial, and rotation.","Keep all values, tokens and hashes out of source, evidence and reports."]),
heading(s,"3. Tools and Technologies Used"),table([["Tool","Purpose"],["HashiCorp Vault 1.21","KV v2 storage, policies, tokens, versioned rotation"],["Docker Desktop","Isolated development-mode Vault process"],["Python urllib","Application and pipeline HTTP API integration"],["POSIX shell","Reproducible orchestration and redacted evidence"],["Git ignore / chmod 600","Runtime-file protection"]],[52*mm,118*mm]),
heading(s,"4. Theory"),body(s,"Secret management separates credentials from application code and deployment configuration. Vault authenticates a client, evaluates path-based policy, and returns a secret only when permitted. KV v2 records versions, enabling observable rotation. Least privilege grants the application read-only access to one path. The pipeline consumes the same runtime interface and never prints values."),PageBreak()]
story += [heading(s,"5. Architecture / Workflow Diagram"),code(s,"""Runtime generator --> random dummy credentials + root token (mode 600, ignored)
                         |
                         v
             Vault dev server on 127.0.0.1:8200
               | KV v2: secret/library (values hidden)
               | app-policy: read
               | denied-policy: deny
               +---- application runtime --> only boolean/field names logged
               +---- pipeline step -------> only success/field names logged

Rotation: KV version 1 -> write new random value -> KV version 2 -> pipeline retest"""),
heading(s,"6. Implementation Procedure"),*bullets(s,["Generated all dummy values and tokens with Python's cryptographic secrets module during execution.","Started the official Vault container in development mode on localhost only.","Enabled KV v2, wrote a read-only policy and an explicit-deny policy.","Stored a two-field demonstration credential without printing either field's value.","Created separate scoped tokens and tested application and pipeline retrieval.","Confirmed the denied token failed with HTTP 403.","Rotated the password to a newly generated value and confirmed the KV version advanced from 1 to 2.","Retested the pipeline after rotation and unset shell variables."]),
heading(s,"7. Important Commands and Code Snippets"),code(s,"""# Policy (value-free)
path \"secret/data/library\" { capabilities = [\"read\"] }

# Runtime access uses environment-provided token
request = urllib.request.Request(
    VAULT_ADDR + \"/v1/secret/data/library\",
    headers={\"X-Vault-Token\": VAULT_TOKEN})

# Evidence deliberately prints metadata only
pipeline_secret_retrieval=success fields=password,username values_redacted=true"""),PageBreak()]
img=task/'evidence'/'vault_execution.png'
story += [heading(s,"8. Screenshots and Execution Evidence"),Image(str(img),width=174*mm,height=85*mm,kind='proportional'),Paragraph("Figure 1. Redacted actual execution evidence. No credential, token, or hash is displayed.",s['Caption']),Spacer(1,3*mm),
heading(s,"9. Testing and Verification"),table([["Test","Actual observation","Status"],["Authorized capability","app-policy: read","PASS"],["Denied capability","denied-policy: deny","PASS"],["Application integration","required fields loaded; values redacted","PASS"],["Pipeline integration","retrieval success; values redacted","PASS"],["Unauthorized retrieval","HTTP 403; no value exposed","PASS"],["Rotation","KV version 1 → 2; changed=true","PASS"],["After rotation","pipeline retrieval success","PASS"],["Runtime file","mode 600; Git-ignored","PASS"]],[48*mm,91*mm,27*mm]),PageBreak()]
story += [heading(s,"10. Access Policy and Security Analysis"),body(s,"The application policy grants only read on secret/data/library. It cannot list unrelated paths, write new values, administer policies or issue tokens. The separate denied policy explicitly denies the same path and produced an actual 403. Root credentials were used only by the orchestration step to configure the lab and were not printed."),
heading(s,"11. Development-Mode Limitations"),*bullets(s,["Development mode uses in-memory storage; all secrets disappear when the container stops.","It is initialized and unsealed automatically and is not suitable for production.","A single process provides no high availability or disaster recovery.","The root token is supplied to the container environment for lab setup; production should use secure initialization, auto-unseal, short-lived workload identity and audit devices.","Local HTTP is acceptable only for this loopback lab; production requires TLS and protected networking."]),
heading(s,"12. Observations"),*bullets(s,["Policy checks were independent of application logic and consistently denied the restricted token.","Rotation did not require a source-code change; the same runtime client read the new version.","Metadata-only evidence supported verification without disclosing credentials."]),
heading(s,"13. Result"),body(s,"Vault-based runtime secret management, least-privilege access, explicit denial, application/pipeline integration and versioned rotation were implemented and verified with all values redacted."),
heading(s,"14. Conclusion"),body(s,"The practical demonstrates why credentials should be issued and retrieved at runtime rather than committed. The development server is intentionally lightweight; a production design must add persistent encrypted storage, TLS, HA, audit logging and workload-native authentication."),
heading(s,"Evidence Files"),code(s,"evidence/vault_execution.txt\nevidence/vault_execution.png\npolicies/app-policy.hcl\npolicies/denied-policy.hcl")]
build(document(out,"Task 4 - Secret Management"),story); print(out)
