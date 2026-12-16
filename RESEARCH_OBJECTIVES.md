# Research Objectives

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Overarching Goal

To establish a rigorous, participant-independent, and explainable machine learning (ML) evaluation framework for dyslexia detection and related reading/cognitive phenotype classification across **eye-tracking** and **neuroimaging** modalities, while critically evaluating generalisation across **child and adult** cohorts and identifying translational limitations for early screening.

---

## 2. Specific Research Objectives

### Objective 1: Eye-Tracking Classification Effectiveness
**Investigate:** *How effectively can eye-tracking features distinguish dyslexic and non-dyslexic readers?*

- Quantify classification performance (balanced accuracy, ROC-AUC, sensitivity, specificity, macro-F1) on the **ETDD70** benchmark (70 Czech children aged 9–10; 35 dyslexic, 35 non-dyslexic; 250 Hz binocular recordings across syllable, meaningful-text, and pseudo-text reading tasks; Dostálová et al., 2024; Sedmidubský et al., 2024) under strict participant-independent validation (`GroupKFold` / Leave-One-Subject-Out).
- Establish how task structure (syllable matrix vs. continuous meaningful text vs. pseudo-text) affects discriminative power.

### Objective 2: Eye-Tracking Feature Attribution & Group Analysis
**Investigate:** *Which eye-tracking features contribute most to classification?*

- Partition engineered oculomotor features into interpretable functional groups:
  1. **Temporal / Fixation Duration Metrics** (mean/median/total fixation duration, dwell time)
  2. **Spatial / Saccadic Metrics** (saccade amplitude, velocity, count, forward vs. regressive ratio)
  3. **Regression & Revisit Metrics** (inter-word/intra-word regressions, ROI revisit counts)
  4. **Whole-Task / Global Reading Metrics** (total reading time, fixation count, scanpath dispersion)
- Apply permutation importance and **SHapley Additive exPlanations (SHAP)** strictly within cross-validation folds to determine which feature groups and individual biomarkers drive predictions, and verify alignment with established oculomotor theories of dyslexia.

### Objective 3: Neuroimaging-Derived Feature Discrimination
**Investigate:** *Can neuroimaging-derived features distinguish dyslexia-related groups?*

- Evaluate **fMRI** features from OpenNeuro **`ds003126`** (58 children: 20 dyslexic, 16 with isolated spelling deficits [SpD], 22 typical controls; 3T BOLD during word and pseudohomophone reading; Banfi et al., 2020) using ROI-level activation contrasts and functional connectivity features across the left-hemisphere reading network (ventral occipitotemporal cortex / VWFA, temporoparietal cortex, inferior frontal gyrus).
- Audit and contrast the repository's existing **EEG** pipeline (`model/train.py`, trained on the adult **Confused-EEG** dataset; Wang et al., 2013), explicitly separating identifier leakage (`SubjectID`, `VideoID`) from genuine neurophysiological spectral power features (`Alpha1/2`, `Beta1/2`, `Gamma1/2`, `Theta`, `Delta`).

### Objective 4: Baseline vs. Optimised ML Model Comparison
**Investigate:** *How do baseline and optimised ML models compare?*

- Conduct controlled, leak-free comparisons between:
  - **Untuned / Default Baselines:** Logistic Regression, Linear/RBF SVM, Random Forest, XGBoost, and Multi-Layer Perceptron (MLP).
  - **Nested-CV Optimised Models:** Hyperparameter-tuned counterparts using nested cross-validation (inner loop for tuning + feature selection, outer loop for unbiased participant-independent evaluation).
- Measure whether hyperparameter optimisation yields statistically meaningful gains over simple linear/tree baselines on small clinical cohorts ($N = 58\text{–}70$), or whether gains are within fold-to-fold variance.

### Objective 5: Cross-Dataset Consistency (Child vs. Adult)
**Investigate:** *How consistent are findings across independent child and adult datasets?*

- Compare feature importance rankings, oculomotor/neurophysiological effect directions, and classification boundaries across:
  - **Child cohorts:** ETDD70 (ages 9–10, eye-tracking) and `ds003126` (children, fMRI).
  - **Adult / cross-age cohorts:** Findings reported in adult/mixed-age eye-tracking benchmarks (e.g., Rello & Ballesteros, 2015; Nerušil et al., 2021) and adult EEG cognitive-state data (Confused-EEG).
- Account for developmental compensation effects in adults (e.g., masked reading-speed deficits, reliance on regressive/entropy patterns) versus overt decoding bottlenecks in children.

### Objective 6: Impact of Data Augmentation on Unseen-Participant Generalisation
**Investigate:** *Can suitable data augmentation improve generalisation to unseen participants?*

- Compare **non-augmented** vs. **augmented** training pipelines where augmentation (e.g., SMOTE, Gaussian jittering, physiological-bound-preserving synthetic sampling) is applied **exclusively inside the training fold** of participant-independent cross-validation.
- Test whether synthetic oversampling improves out-of-sample recall/ROC-AUC on unseen participants or merely inflates training fit / introduces synthetic boundary artifacts.

### Objective 7: Translational Limitations for Early Dyslexia Identification
**Investigate:** *What are the limitations of applying these findings to early dyslexia identification?*

- Critically evaluate:
  - **Age mismatch:** Most open benchmarks (ETDD70: ages 9–10; `ds003126`: school-age) capture *post-literacy* readers rather than pre-reading children (ages 4–6), where true *early* detection is needed before reading failure compounds.
  - **Sample size & statistical power:** Small $N$ ($58\text{–}70$) creates wide confidence intervals and high sensitivity to site/scanner/tracker protocols.
  - **Orthographic & linguistic specificity:** Czech (ETDD70), German (`ds003126`), Swedish (Nilsson Benfatto et al., 2016), and Spanish (Rello & Ballesteros, 2015) differ in orthographic depth, limiting direct cross-linguistic transfer.
  - **Modality proxy & leakage risks:** Adult cognitive-confusion EEG cannot substitute for clinical pediatric dyslexia diagnosis, and identifier/preprocessing leakage invalidates clinical claims.

---

## 3. References

- Banfi, C., Koschutnig, K., Moll, K., Schulte-Körne, G., Fink, A., & Landerl, K. (2020). Reading-related functional activity in children with isolated spelling deficits and dyslexia. *Language, Cognition and Neuroscience*. https://doi.org/10.1080/23273798.2020.1859569
- Dostálová, N., Švaříček, R., Sedmidubský, J., Culemann, W., Šašinka, Č., Zezula, P., & Čeněk, J. (2024). *ETDD70: Eye-tracking dyslexia dataset* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.13332134
- Nerušil, B., Polec, J., Škunda, J., & Kačur, J. (2021). Eye tracking based dyslexia detection using a holistic approach. *Scientific Reports*, 11, 15687. https://doi.org/10.1038/s41598-021-95275-1
- Nilsson Benfatto, M., Öqvist Seimyr, G., Ygge, J., Pansell, T., Rydberg, A., & Jacobson, C. (2016). Screening for dyslexia using eye tracking during reading. *PLoS ONE*, 11(12), e0165508.
- Rello, L., & Ballesteros, M. (2015). Detecting readers with dyslexia using machine learning with eye tracking measures. *Proceedings of the 12th Web for All Conference (W4A '15)*.
- Sedmidubský, J., Dostálová, N., Švaříček, R., & Culemann, W. (2024). ETDD70: Eye-tracking dataset for classification of dyslexia using AI-based methods. *Proceedings of the 17th International Conference on Similarity Search and Applications (SISAP)* (pp. 1–14). Springer.
- Wang, H., Li, Y., Hu, X., Yang, Y., Meng, Z., & Chang, K. (2013). Using EEG to improve Massive Open Online Courses feedback interaction. *AIED 2013 Workshops, CEUR Workshop Proceedings*, Vol. 1009.
