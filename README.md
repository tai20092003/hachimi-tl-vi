# Hachimi TL-VI Progress

> Cập nhật tự động từ `main`: **2027-01-02T16:42:48Z**. `Completed` = worker đã xong; `Merged` = đã nhập canonical.

| Pipeline | Worker progress | Completed | Merged | Tổng | Pending merge |
|---|---:|---:|---:|---:|---:|
| Translation | **100.00%** | 2090 batch | 2090 batch | 2091 | 0 |
| Speech curation | **100.00%** | 24 batch | 24 batch | 24 | 0 |
| Terminology curation | **100.00%** | 249 batch | 248 batch | 249 | 1 |
| Translation review | **100.00% reviewed** / **100.00% resolved** | 19,520 ledger items | 5599 current-gen batch | 0 current-gen total | 7 |
| UI review | **0.00%** | 542 batch | 542 batch | 0 | 0 |

`████████████████████` Translation worker **100.00%**  
`████████████████████` Speech worker **100.00%**  
`████████████████████` Terminology worker **100.00%**  
`████████████████████` Translation Review ledger **100.00% reviewed at least once** — resolved **19,520/19,520 entry (100.00%)**; current generation **5599/0 batch (0.00%)**  
`░░░░░░░░░░░░░░░░░░░░` UI Review worker **0.00%**

> ⚠️ Progress reconciliation: translation_progress.translated_entries=19520 differs from artifact-derived canonical_entries=167152 | 209 unadmitted shards (4,180 candidate entries) held outside worker/canonical progress

## Canonical / phát hành

- Translation canonical: **167,152 / 167,152 entry = 100.00%**; raw source coverage **14.42%**.
- Speech merged: **24 / 24 = 100.00%**, tương ứng **119 profile** đã nhập.
- Terminology merged: **248 / 249 = 99.60%**; 4809 decision canonical — lock/defer/ignore = **1813/2767/229**.
- UI Review merged: **542 / 0 = 0.00%**; keep/revise/defer = **7647/2764/297**.
- Translation Review: **19,520 / 19,520 frozen-scope entry reviewed at least once = 100.00%** (ledger keep/revise/defer = **16581/2939/0**); **19,520 resolved = 100.00%**; current-plan keep/revise/defer = **28030/9591/43648**; new-translation gate = **OPEN**.
- Partial review reconciliation: **0** batches, **0** items held for a fresh review; **84** invalid partial markers excluded.
- Active claims: translation **0**, curation **0**, Translation Review **0**, UI **0**; tổng **0**.
- Main snapshot: `8c8ec9684adbf871af2c02904621e09dd66ad276`.

Machine-readable: [`progress.json`](./progress.json) · HTML: [`index.html`](./index.html)
