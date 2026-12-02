# Attribution, licences and publication boundary

This public application snapshot is separate from the original InVAErt4Cardio
checkout. Public access is not a blanket licence grant over all project content.

## CVSim-6 / InVAErt foundation — external, not bundled

The mathematical model, original solver, supplied pretrained networks, training
data, checkpoints, scalers and authors' figures are attributable to Guoxiang
Grayson Tong, Carlos A. Sing Long, Daniele E. Schiavazzi and the antecedent works
identified in their source.

- Repository: https://github.com/desResLab/InVAErt4Cardio
- Reference commit: `92260f8b5037ecdc5818d6c8725e5d01fddfbe05`
- Paper: *InVAErt networks for amortized inference and identifiability analysis
  of lumped parameter hemodynamic models*, https://arxiv.org/abs/2408.08264

We did not independently implement that solver, train the supplied networks or
develop a new InVAErt architecture. Our estimator interface uses the authors'
pretrained forward emulator plus bounded optimisation and original-ODE verification.

Earlier source audits found an MIT badge without resolving the complete
repository-specific licence notice, asset scope or linked derivation terms.
This snapshot does not infer permission from the badge or public accessibility.
No upstream solver/helpers, scientific data/weights/scalers, original plots,
clinical/EHR records or frozen derived scientific helpers are included.
The interface imports such components only from a separately supplied workspace.
Users must establish appropriate permission for their external materials.

## Z-Anatomy / BodyParts3D — included licensed anatomy

**BodyParts3D - The Database Center for Life Science - CC-BY-SA 2.1 Japan**

**Z-Anatomy - The libre 3D atlas of anatomy - CC-BY-SA 4.0**

Selected adapted heart assets under `dashboard/static/anatomy/`, and the derived
heart preview images in `docs/images/anatomical-*.png`, retain the source's
CC BY-SA 4.0 adaptation conditions and BodyParts3D notice. They are not our
independently authored anatomy. Retain source credits, licence links and change
indications and comply with ShareAlike for applicable adaptations.

See [full retained notice](dashboard/static/anatomy/License.txt),
[source and extraction changes](dashboard/static/anatomy/ATTRIBUTION.md),
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and
[CC BY-SA 2.1 Japan](https://creativecommons.org/licenses/by-sa/2.1/jp/).
Only selected heart/vessel material is included; unrelated atlas organs with
separate terms, definitions and add-on code are excluded. No endorsement or
medical/anatomical warranty is implied. These terms do not license the entire
application or resolve the separate upstream scientific reuse questions.

`circulation-schematic.svg` and its matching embedded UI markup are a separate
original drawn schematic, informed by anatomical references, not the verified
source-mesh cutaway. The user's reference bitmap is not bundled.

## Three.js — included MIT renderer

Pinned official r170 files are locally vendored in `dashboard/static/vendor/three/`.
The [MIT licence](dashboard/static/vendor/three/LICENSE), copyright notice and
source/hash manifest are retained. Source: https://github.com/mrdoob/three.js/tree/r170

## Other runtime dependencies and our application

The formatted report reader uses Python-Markdown 3.7 (BSD-3-Clause), Bleach
6.2.0 (Apache-2.0) and webencodings 0.6.1; installed distributions retain their
notices. Local equation display uses KaTeX 0.16.11, copyright Khan Academy and
other contributors, under the MIT licence. Its original notice and official
source/file-hash manifest are retained in `dashboard/static/vendor/katex/`.
These presentation dependencies do not grant rights to excluded study assets.

Python, FastAPI, Uvicorn, HTTPX, Playwright and externally provided scientific
dependencies retain their own terms. Their installed environments are excluded.
No project-wide licence or invented author/affiliation is added for application
code. Choosing software licensing and resolving broader research/material reuse
remain separate decisions. Publishing this snapshot does not claim permission
to redistribute the excluded scientific assets or complete research archive.
