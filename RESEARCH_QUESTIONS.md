# Research Questions

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

Each research question below maps directly to the seven core research objectives and defines the empirical criteria used to answer it.

---

## RQ1: Eye-Tracking Discriminative Effectiveness
**Question:** *To what extent can engineered eye-tracking features from multi-task reading recordings (ETDD70) distinguish dyslexic from non-dyslexic children under strict participant-independent cross-validation?*

- **Evaluation Metrics:** Balanced accuracy, ROC-AUC, sensitivity, specificity, and macro-F1 across 5-fold / 10-fold `GroupKFold` (grouped by participant ID).
- **Sub-question:** Which reading paradigm (syllable matrix, meaningful prose, or pseudo-text) yields the highest participant-independent separability?

## RQ2: Feature-Group Attribution & Explainability
**Question:** *Which functional eye-tracking feature groups (fixation duration, saccadic kinematics, regressions/revisits, or global task metrics) contribute most to classification, and how stable are SHAP-based explanations across participant folds?*

- **Evaluation Criteria:** Feature-group ablation (single-group vs. leave-one-group-out performance), fold-wise SHAP rank correlation (Kendall's $\tau$ / Spearman's $\rho$), and alignment with oculomotor reading theory.

## RQ3: Neuroimaging-Derived Group Discrimination
**Question:** *Can task-fMRI features derived from `ds003126` (word vs. pseudohomophone reading) reliably distinguish children with dyslexia, children with isolated spelling deficits (SpD), and typical readers, and how does removing identifier leakage affect the repository's existing EEG baseline?*

- **Evaluation Criteria:** Participant-independent classification performance on ROI-level fMRI activation/connectivity features (binary and 3-group), contrasted with a leakage-free re-evaluation of the Confused-EEG pipeline (excluding `SubjectID` and `VideoID` and enforcing subject-grouped splits).

## RQ4: Baseline vs. Optimised ML Models
**Question:** *Do hyperparameter-optimised ML models (tuned via nested cross-validation) outperform untuned linear and tree-based baselines on small clinical cohorts ($N = 58\text{–}70$), or are performance differences within fold-to-fold variance?*

- **Evaluation Criteria:** Paired statistical comparison (e.g., Wilcoxon signed-rank test / confidence intervals across outer CV folds) between default baselines (Logistic Regression, Linear SVM, Random Forest, XGBoost, MLP) and nested-CV tuned equivalents.

## RQ5: Cross-Dataset Consistency (Child vs. Adult)
**Question:** *How consistent are discriminative feature rankings, effect directions, and model generalisation patterns between pediatric cohorts (ETDD70, `ds003126`) and adult cohorts reported in the literature or represented in the EEG benchmark?*

- **Evaluation Criteria:** Comparative synthesis of top-ranked oculomotor/neurophysiological biomarkers, compensatory mechanisms in adult readers (e.g., regression/entropy reliance vs. child fixation/decoding delays), and domain-shift failure modes.

## RQ6: Data Augmentation for Unseen-Participant Generalisation
**Question:** *Does applying data augmentation (e.g., SMOTE or physiological-bound-preserving noise injection) strictly inside training folds improve generalisation to unseen participants compared to non-augmented training?*

- **Evaluation Criteria:** Paired ablation of `No Augmentation` vs. `In-Fold Augmentation` on identical outer `GroupKFold` test folds, measuring changes in ROC-AUC, balanced accuracy, and calibration.

## RQ7: Translational Limitations for Early Dyslexia Identification
**Question:** *What methodological, developmental, linguistic, and clinical limitations constrain the translation of current eye-tracking and neuroimaging ML findings to true early (pre-reading or early-school) dyslexia screening?*

- **Evaluation Criteria:** Structured assessment of cohort age gaps (ages 9–10 vs. pre-readers aged 4–6), sample-size uncertainty, orthographic depth specificity (Czech, German, Spanish, Swedish), and modality/proxy constraints.

---

## References

- Banfi, C., et al. (2020). *Language, Cognition and Neuroscience*. https://doi.org/10.1080/23273798.2020.1859569
- Kapoor, S., & Narayanan, A. (2023). *Patterns*, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
- Lundberg, S. M., & Lee, S.-I. (2017). *NeurIPS*, 30.
- Sedmidubský, J., et al. (2024). *SISAP 2024* (pp. 1–14). Springer.
- Wang, H., et al. (2013). *AIED 2013 Workshops, CEUR Workshop Proceedings*, Vol. 1009.
