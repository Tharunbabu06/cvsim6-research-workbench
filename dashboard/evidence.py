import json,hashlib
from .domain import ROOT
BASE='baseline_outputs/structural_original_20261128T124233_897889Z'
AD='baseline_outputs/selection_v2_repeat_20261128T142929Z'
CONF='baseline_outputs/ordering_confirmation_20261128T145444Z'
ROB='baseline_outputs/nuisance_robustness_20261129T130904Z'
NOISE='baseline_outputs/noise_sensitivity_20261129T134552Z'
FILES={}
for name in ['RESEARCH_FINDINGS_SUMMARY','STRUCTURAL_RESULTS_EXPLAINED','MEASUREMENT_SELECTION_DIAGNOSIS_AND_NEXT_PLAN','MEASUREMENT_SELECTION_REPEAT_REPORT','MEASUREMENT_ORDERING_CONFIRMATION_REPORT','LICENSE_REUSE_RECHECK']:
    FILES[name]='docs/'+name+'.md'
for key,path in [('baseline',BASE+'/summary.json'),('adaptive',AD+'/results_summary.json'),('ordering',CONF+'/confirmation_summary.json'),('ordering_cases',CONF+'/confirmation_case_results.csv')]:FILES[key]=path
FIGURES=[
 ('forward',BASE+'/worktree/Model/CVSIM6/Structural_id_study/fig/emulator/Emulator-Global_rel_L2-hist.png','Original structural validation','Relative output error (%) / density','4,000 emulator/reference comparisons; maximum 0.129803%. Mixed physical units; source-designated split, training membership unverified.','Authors: Tong, Sing Long and Schiavazzi; original unchanged plotting code'),
 ('ambiguity',BASE+'/worktree/Model/CVSIM6/Structural_id_study/fig/inverse/identifiability/parallel-chart-second_half.jpg','Original structural validation','Parameter categories / parameter-specific scales','100 candidates for one observation; broad parameter variation despite low observation error. Not calibrated uncertainty.','Authors: Tong, Sing Long and Schiavazzi; original unchanged plotting code'),
 ('adaptive_plot','baseline_outputs/selection_diagnosis/paired_errors.png','20-case extension','Fixed / adaptive box-normalized parameter RMSE','Each point is a case. Count 4: five wins, eight exact ties, seven losses. No clear adaptive benefit.','Local extension diagnostic using authors’ model and assets'),
 ('ordering_plot',CONF+'/paired_recovery.png','40-case ordering confirmation','CO / LVEF normalized error; case ID / paired difference','31/40 favor LVEF; paired median advantage .0551, 95% interval [.0125,.0895]. Interval describes cohort median, not individual parameters.','Local extension diagnostic using authors’ model and assets'),
 ('parameters_plot',CONF+'/parameter_MAE.png','40-case ordering confirmation','Arm / native-unit MAE','Three target parameters, each with its own units. Larger average changes in LV systolic compliance and systemic resistance. Not full-model identification.','Local extension diagnostic'),
 ('fit_plot',CONF+'/observation_fit.png','40-case ordering confirmation','Arm / median ODE RMSE in noise SDs','Revealed noisy objectives differ; common-eight clean outputs are evaluator-only. Observation fit is separate from parameter recovery.','Local extension diagnostic')]
FILES.update({'robustness':ROB+'/robustness_summary.json','robustness_spec':ROB+'/spec.json','robustness_cases':ROB+'/case_level_results.csv','robustness_examples':ROB+'/representative_case_details.json','robustness_report':'docs/NUISANCE_ROBUSTNESS_REPORT.md','robustness_protocol':'docs/NUISANCE_ROBUSTNESS_FROZEN.md'})
for key,name,axes,explanation in [
 ('robust_recovery','recovery_versus_bias','C_v signed bias (%) / box-normalized target RMSE','Arm medians and repeated-case traces. Absolute recovery worsens at larger bias; comparative advantage does not imply accuracy.'),
 ('robust_effect','paired_effect_versus_bias','C_v bias (%) / median paired CO-minus-LVEF recovery error','All five primary 99% intervals exceed zero. Five Bonferroni intervals target approximate 95% family coverage; 95% intervals are descriptive.'),
 ('robust_targets','per_target_versus_bias','C_v bias (%) / median absolute target error, native units per panel','Three targets separately. These plotted medians differ from MAEs in the table. LVEF is not better for every parameter.'),
 ('robust_fit','fit_versus_recovery','ODE revealed-noisy RMSE/noise SD / normalized parameter error','Thirty case clusters, not 150 independent people per panel. Color is bias, connectors link nonzero levels to zero. Good fit can conceal worse recovery.'),
 ('robust_examples','representative_cases','Bias / recovery; observation fit / recovery','Declared selections: robust-comparison case 8; misleading-fit case 2, CO +10%. Selected examples are not prevalence estimates.')]:
 FIGURES.append((key,ROB+'/'+name+'.png','Saved 30-case C_v robustness study',axes,explanation,'Local extension diagnostic using authors? unchanged model and pretrained assets'))
FILES.update({'noise':NOISE+'/noise_summary.json','noise_spec':NOISE+'/spec.json','noise_cases':NOISE+'/case_level_results.csv','noise_report':'docs/NOISE_SENSITIVITY_REPORT.md','noise_protocol':'docs/NOISE_SENSITIVITY_FROZEN.md','manuscript_outline':'docs/MANUSCRIPT_OUTLINE.md','publication_positioning':'docs/PUBLICATION_POSITIONING_AND_GAPS.md'})
for key,name,axes,explanation in [
 ('noise_effect','paired_effects','Noise scenario / median paired CO-minus-LVEF recovery error','Thirty independent case clusters. Primary 99% intervals cross zero for noisier LVEF and more precise CO: grid-wide persistence is not established. Five Bonferroni intervals target approximate 95% family coverage, conditional on bootstrap validity. Crossing zero establishes neither equivalence nor reversal.'),
 ('noise_recovery','paired_recovery','CO recovery error / LVEF recovery error, both box-normalized','Thirty paired cases per panel; below the diagonal favors LVEF. Wins are 24, 30, 17, 18 and 28 across scenarios. Panel limits differ; these are repeated cases, not independent cohorts.'),
 ('noise_targets','per_target_errors','Noise scenario / native-unit target MAE','C_l_sys and C_a use mL/mmHg; R_a uses mmHg*s/mL. C_l_sys responds most strongly; C_a differences are small and its axis range is narrow. MAEs do not decompose the median paired combined endpoint.'),
 ('noise_fit','fit_versus_recovery','ODE revealed residual / scenario SD versus box-normalized recovery error','Good observation fit can coexist with parameter error. Each panel has 150 logical records on 30 cases, with coincident exact-cache points. Scenario SD changes the horizontal ruler; no clinical acceptance threshold is implied.'),
 ('noise_common','common_output_fit','Noise scenario / common-eight clean ODE RMSE on baseline SDs','Same baseline evaluation scales in every scenario. More precise CO approaches LVEF on this observation score, but observation fit is separate from target recovery and cannot override the primary paired conclusion.')]:
 FIGURES.append((key,NOISE+'/'+name+'.png','Saved synthetic noise study: 30 case clusters',axes,explanation,'Local synthetic evaluation using Tong, Sing Long and Schiavazzi model, solver and pretrained assets; no clinical or novelty claim'))
for key,path,*_ in FIGURES:FILES[key]=path
from .report_registry import EXTRA_FILES
FILES.update(EXTRA_FILES)
def resolve(key):
    if key not in FILES:raise KeyError('Unknown evidence ID')
    path=(ROOT/FILES[key]).resolve()
    config=ROOT/'config/project_paths.json'
    allowed=[ROOT]
    if config.exists():
        settings=json.loads(config.read_text(encoding='utf-8'))
        allowed.append((ROOT/settings['evidence_store']).resolve())
    if not any(path.is_relative_to(base) for base in allowed) or not path.is_file():raise FileNotFoundError('Evidence unavailable in connected clone')
    return path
def evidence():
    studies={}
    for key in ['baseline','adaptive','ordering','robustness','noise']:
        path=resolve(key);studies[key]={'source':FILES[key],'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'data':json.loads(path.read_text())}
    return dict(robustness_design=json.loads(resolve('robustness_spec').read_text())['design'],robustness_examples=json.loads(resolve('robustness_examples').read_text()),studies=studies,report_values=json.loads((__import__('pathlib').Path(__file__).parent/'report_values.json').read_text()),figures=[dict(id=k,study=s,axes=a,explanation=e,attribution=t) for k,path,s,a,e,t in FIGURES],downloads=[dict(id=k,path=v) for k,v in FILES.items() if not any(k==f[0] for f in FIGURES)])
