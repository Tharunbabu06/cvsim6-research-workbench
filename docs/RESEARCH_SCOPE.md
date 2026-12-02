# Research scope and saved findings

This is a concise reporting summary, not a new experiment or replacement for the
frozen local protocols and structured evidence. Cohorts stay separate.

## Conditional estimation

The existing targets are LV systolic compliance, systemic arterial compliance
and systemic arterial resistance (zero-based full parameter indices 4, 5, 13).
Their native units are mL/mmHg, mL/mmHg and mmHg·s/mL. Initial observations are
systemic systolic and diastolic pressure; additions compare LVEF (fraction) and
cardiac output (L/min). The estimator uses bounded multi-start least squares on
the authors' pretrained **forward** emulator, not a new inverse network. Fits are
verified with their original ODE solver. Scientific implementations and frozen
specifications are external, rather than substituted in this public snapshot.

## Error and paired effect

For target vector theta and known generating truth theta*, each case's combined
recovery error is RMS of `(theta - theta*) / parameter_box_width`, using widths
`[0.4, 1.6, 0.6]` in the native units above. Per-target physical-unit errors remain
separate. Observation reconstruction is a different endpoint, evaluated with
the original ODE solver; a small observation residual can coexist with poor or
non-unique parameter recovery.

For each independent case, the paired comparison is **CO recovery error minus
LVEF recovery error**. Positive values favour LVEF. The primary summary is the
median of case-level paired differences, not the difference of arm medians.

## Distinct studies

1. Original structural validation completed unchanged: 4,120 ODE solves and
   31 generated/rewritten figures. This establishes successful execution, not
   complete agreement with all paper numerical findings or checkpoint training
   independence. Original source and figures are not redistributed here.
2. Adaptive feasibility: 20 cases; count-4 comparison produced 5 wins, 8 ties and
   7 losses versus fixed ordering. **No clear adaptive benefit** was established.
   Optimiser spread was not treated as a calibrated posterior.
3. Fixed-order confirmation: 40 fresh synthetic cases, three fitted targets and
   20 exactly known inputs. LVEF SD .02 fraction and CO SD .2 L/min; both initial
   pressures SD 1.5 mmHg. Median paired effect 0.055075; 95% paired-bootstrap
   interval [0.012527, 0.089538]. Bootstrap used 10,000 paired case resamples,
   seed 20261203 and linear 2.5/97.5 percentile endpoints. This is a conditional
   ordering result, not a new adaptive algorithm or clinical superiority.
4. Restricted C_v stress: separate 30-case cohort, biases 0, ±5%, ±10%; assumed
   C_v equals true C_v times (1+bias). Three targets fitted, 19 other inputs
   exactly known and C_v fixed to a misspecified value. Comparative persistence
   across this grid does not imply accurate absolute recovery or superiority
   for every target. Biases are synthetic stress assumptions, not established
   clinical measurement errors.
5. Noise sensitivity: separate 30-case cohort, five scenarios, 300 logical cells,
   180 unique fits, 120 exact-cache hits and 210 ODE calls. Point estimates favoured
   LVEF, but primary 99% intervals crossed zero for LVEF SD .04 or CO SD .1.
   **Grid-wide persistence was not established.** Zero-crossing establishes neither
   equivalence nor reversal. Marginal-median reductions do not override the
   primary paired conclusions.

The last two studies resampled independent case clusters, keeping repeated
scenarios/bias levels together. Five primary 99% intervals target approximate
95% family coverage under the Bonferroni qualification, conditional on bootstrap
validity. They are not individual-parameter confidence regions.

## Limits

All extension observations were model-generated with known truth, not patient
measurements. Synthetic noise, pretrained-emulator error, three unknowns, known
nuisance assumptions and restricted populations constrain interpretation.
LVEF and CO have different acquisition requirements: equal observation count
is not equal clinical cost. No calibrated uncertainty, universal measurement
rule, full-model identification, patient validation or proven novelty is claimed.
Close-literature comparison, independent implementation/statistical review,
authorship and reuse terms remain review tasks. These findings do not constitute
clinical guidance.
