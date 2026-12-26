---
schema_version: 2
object_type: release_entry
versioning:
  schema_version: 1
  revision: 2
entry_id: entry-0003
release_version: v0.1.9
kind: changed
summary: Changed final receipt verification to support authorized intermediate pruning
status: accepted
audience: null
scopes: []
source_refs:
  - tl:task-0066
paths:
  - audioexport/bundle_inspection.py
  - audioexport/pipeline.py
issues: []
prs: []
sources: []
contributors: []
breaking: false
internal: false
order: 3
---

Strict composed-input validation remains the default; Readio can opt out only after owner-confirmed pruning while independently verifying the final output and receipt.
