# Winnux third-party notices template

> **Template only — not a release notice and not compliance evidence.**

This file defines the fields that a generated release notice must contain. Do
not fill it by copying unverified upstream summaries.

For every shipped component record:

| Field | Required value |
| --- | --- |
| Component | Canonical upstream name |
| Binary identity | Exact package NEVRA, Flatpak commit, firmware identity, or other immutable identifier |
| Version | Exact shipped version |
| Copyright | Notices supplied by the component |
| Declared license | Exact package/component expression |
| License text | Path inside the compliance bundle |
| Source identity | Exact source package, repository revision, and Winnux patch set |
| Source delivery | Winnux-controlled recipient-accessible location and checksum |
| Build/install information | Path inside the compliance bundle when required |
| Modifications | Winnux changes or `none` |
| Review status | `pending`, `approved`, or `blocked` |
| Reviewer evidence | Review record without unnecessary personal data |

An entry remains `blocked` if any required field is unknown, contradictory, or
not verified against the exact release candidate.
