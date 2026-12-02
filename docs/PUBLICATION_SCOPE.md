# Public snapshot boundary — 2 December 2026

This repository publishes the separately authored local application and a concise
research overview. It does not publish or rewrite the original upstream checkout
or Git history. That checkout and all scientific evidence remain unchanged locally.

| Included | Treatment |
| --- | --- |
| Dashboard interfaces, external-workspace bridge and application checks | Our application layer; original scientific engine remains external |
| Standalone circulation SVG and matching embedded markup | Original schematic; no reference bitmap bundled |
| Selected Z-Anatomy GLBs/preview images | Explicit CC BY-SA attribution, source/change record and original notices retained |
| Pinned Three.js files | MIT copyright/licence and source/hash manifest retained |
| Pinned KaTeX report renderer | MIT copyright/licence and source/hash manifest retained |
| Supervisor-review layouts, report reader and saved-result reader | Application code only; source reports, scientific engine and saved job records remain external |
| Setup scripts, README and scope summaries | Explicit external requirements, limitations and attribution |

Excluded: upstream `Solver/`, `Tools/`, `Model/`, training/validation scripts,
datasets, pretrained weights, scalers, copied original paper/validation figures,
frozen scientific helpers/study runners, manuscripts, complete evidence archives,
private evaluation truths, runtime records, detailed failed-run logs, credentials,
machine configuration, environments and caches. No research result is silently
deleted from the original workspace by these exclusions.

The public snapshot is intentionally not a runnable standalone scientific engine
or complete reproduction archive. Anatomy preview works independently. Full
dashboard operation requires the prepared external workspace, including our
reviewed adapters; a vanilla upstream checkout is insufficient.

Third-party anatomy and renderer have explicit component terms. Upstream
scientific redistribution/derivation questions remain unresolved, and no blanket
project licence is invented. See [third-party notices](../THIRD_PARTY_NOTICES.md).
No clinical, novelty, pretrained-model authorship or independent-solver claim is
created by publishing this application. The site itself is not deployed.
