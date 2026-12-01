#!/usr/bin/env python3
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / ".vendor")); sys.path.insert(0, str(root))
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Image, Paragraph, Spacer
from report_utils import *

task = Path(__file__).parent
out = root / "reports" / "Task_1_Disaster_Recovery.pdf"
s = styles(); story = cover(s, "1", "Design and Demonstrate a Disaster Recovery Mechanism")
story += [heading(s,"1. Aim"), body(s,"To implement and verify automated backup, restoration, data-integrity checking and application failover for a lightweight Library Management System."),
 heading(s,"2. Objectives"), *bullets(s,["Keep timestamped database backups separate from the active database.","Simulate primary application and database failures in an isolated local test.","Measure failover and restore time, verify exact data recovery, and compare results with RTO/RPO."]),
 heading(s,"3. Tools and Technologies Used"), table([["Tool","Purpose"],["Python 3.13 / Flask 3.1","Two HTTP application instances"],["SQLite 3","Transactional application database and online backup API"],["urllib / subprocess","Automated health checks and isolated failure orchestration"],["SHA-256 / PRAGMA integrity_check","Backup and database verification"]],[55*mm,115*mm]),
 heading(s,"4. Theory"), body(s,"Disaster recovery restores service and data after disruption. RTO is the maximum acceptable time to restore service; RPO is the maximum acceptable age of recoverable data. This experiment defines an RTO of 30 seconds and an RPO of 15 minutes. The SQLite online backup API creates a consistent copy in a separate directory. A standby Flask process provides application-tier failover."), PageBreak()]
story += [heading(s,"5. Architecture / Workflow Diagram"), code(s,"""Clients
   |-- primary :5001 ----\\
   |-- standby :5002 -----+--> active data/library.db
                                  |
                                  | SQLite online backup
                                  v
                          backups/library-<UTC>.db

Failure test: stop primary -> query standby -> delete rows -> atomic restore -> verify"""),
 heading(s,"6. Implementation Procedure"), *bullets(s,["Initialize three deterministic book records.","Create a timestamped backup using SQLite's backup API and record its SHA-256 digest.","Start primary and standby Flask processes against the active database.","Terminate only the primary process and immediately query the standby.","Stop the standby, delete all active records to simulate database failure, then atomically replace the database from the newest validated backup.","Compare every restored tuple with the expected dataset and run SQLite integrity_check."]),
 heading(s,"7. Important Commands and Code Snippets"), code(s,"""python3 init_db.py
python3 backup.py
python3 run_dr_test.py

# backup.py (essential operation)
with sqlite3.connect(source) as src, sqlite3.connect(target) as dst:
    src.backup(dst)

# restore.py validates before atomic replacement
tmp.replace(target)"""), PageBreak()]
img = task / "evidence" / "dr_execution.png"
story += [heading(s,"8. Screenshots and Execution Evidence"), Image(str(img), width=174*mm, height=90*mm, kind="proportional"), Paragraph("Figure 1. Actual output captured from the automated disaster-recovery test (secret-free).", s["Caption"]), Spacer(1,4*mm),
 heading(s,"9. Testing and Verification"), table([["Check","Actual result","Status"],["Backup separated","backups/ vs data/","PASS"],["Primary failure","Connection unavailable after SIGTERM","PASS"],["Standby failover","HTTP 200; 3 records; 3.39 ms","PASS"],["Restore integrity","3 records; exact_match=True; integrity=ok","PASS"],["Restore time","45.62 ms < 30 s RTO","PASS"],["Demonstration data loss","0 records; backup followed last commit","PASS"]],[54*mm,88*mm,25*mm]), PageBreak()]
story += [heading(s,"10. RTO and RPO Analysis"), table([["Objective","Defined","Measured","Assessment"],["RTO","30 seconds","0.046 s database restore; 0.003 s app failover","Met"],["RPO","15 minutes","0 records in controlled run","Met"]],[38*mm,37*mm,65*mm,27*mm]),
 body(s,"The zero-record data loss is specific to this controlled run: the backup was made after the final committed change. In continuous use, records committed after the newest backup could be lost; therefore a 15-minute backup schedule is required to uphold the declared RPO."),
 heading(s,"11. Observations"), *bullets(s,["Application-process failover was faster than database restoration.","The standby shared the same database, so it protects against an application process failure but not host or storage failure.","Timestamped backup names and a SHA-256 digest make evidence identifiable and allow corruption checks."]),
 heading(s,"12. Result"), body(s,"The mechanism successfully created a separate consistent backup, demonstrated application failover, restored intentionally deleted data, and verified an exact dataset match. Both objectives were met in the measured local experiment."),
 heading(s,"13. Conclusion"), body(s,"A lightweight, reproducible DR workflow was implemented without paid infrastructure. Production improvement would require remote encrypted backup storage, a different failure domain, scheduled retention, monitoring, and regular restore drills."),
 heading(s,"Evidence Files"), code(s,"evidence/dr_execution.txt\nevidence/dr_execution.png\nbackups/library-<timestamp>.db")]
build(document(out,"Task 1 - Disaster Recovery"), story)
print(out)
