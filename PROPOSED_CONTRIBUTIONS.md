# Proposed Scientific Contributions

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Framing of Novelty

Consistent with best practices in ML-based science (Kapoor & Narayanan, 2023), **this work does not claim novelty merely for applying a new or different classifier to an existing public dataset.** Instead, our contribution is a **reproducible, zero-leakage experimental and interpretive framework** that resolves methodological ambiguities across eye-tracking and neuroimaging dyslexia benchmarks.

---

## 2. Seven Core Contributions

### Contribution 1: Systematic ML Model Comparison Under Uniform Zero-Leakage Controls
- Benchmark diverse model families—linear models (Logistic Regression, Linear SVM), kernel methods (RBF SVM), tree ensembles (Random Forest, XGBoost), and neural networks (MLP)—under identical participant-grouped splits, in-fold scaling, and in-fold feature selection.
- Quantify not only point estimates (accuracy, ROC-AUC, macro-F1) but also **fold-to-fold variance** across small clinical cohorts.

### Contribution 2: Functional Feature-Group Analysis (Eye-Tracking)
- Decompose ETDD70 oculomotor metrics into scientifically meaningful groups (fixation duration, saccadic kinematics, regressions/revisits, and whole-task global metrics) and evaluate both **single-group predictive power** and **leave-one-group-out degradation** across syllable, meaningful-text, and pseudo-text tasks.

### Contribution 3: Baseline vs. Optimised Model Experiments
- Conduct controlled **default baseline vs. nested-CV optimised** experiments (strict separation of inner tuning loop and outer evaluation loop) to empirically test whether hyperparameter tuning provides statistically defensible gains on $N = 58\text{–}70$ cohorts or risks overfitting to inner-fold noise.

### Contribution 4: Augmentation vs. Non-Augmentation Ablation Experiments
- Perform paired experiments comparing **non-augmented** training against **strictly in-fold augmented** training (e.g., SMOTE and bounded physiological perturbation) to measure true impact on **unseen-participant generalisation**—demonstrating the quantitative difference between leaky pre-split augmentation and valid in-fold augmentation.

### Contribution 5: Participant-Independent Validation & Leakage Audit
- Enforce `GroupKFold` / Leave-One-Subject-Out validation across all modalities.
- Provide a concrete **leakage audit** of the repository's existing EEG pipeline (`model/train.py`), quantifying the performance gap between identifier-leaky random splits (`SubjectID`, `VideoID`) and subject-independent physiological evaluation on Confused-EEG (Wang et al., 2013).

### Contribution 6: Neuroimaging Feature Interpretation (`ds003126` & EEG)
- Extend OpenNeuro `ds003126` (Banfi et al., 2020) from group-level GLM contrasts to **participant-independent ML classification** and **ROI-level interpretability** (using SHAP / linear weights mapped to left-hemisphere reading-network regions), examining separability between dyslexia, isolated spelling deficits (SpD), and typical controls.

### Contribution 7: Cross-Dataset Scientific Synthesis (Child vs. Adult & Early Detection Limits)
- Synthesise empirical findings across child eye-tracking (ETDD70), child fMRI (`ds003126`), adult cognitive-state EEG (Confused-EEG), and published adult/child eye-tracking literature (Rello & Ballesteros, 2015; Nilsson Benfatto et al., 2016; Nerušil et al., 2021; Vajs et al., 2022, 2023).
- Deliver an evidence-based assessment of **developmental compensation**, **orthographic depth**, and **age-gap limitations** for real-world early dyslexia screening.

---

## 3. Proposed Repository Execution Plan (Awaiting Approval)

Once this scientific direction is approved, subsequent implementation in the repository will follow a clean, modular structure without breaking existing smoke tests:
1. **Audit & Refactor EEG Baseline:** Add subject-independent evaluation mode alongside existing `train.py` to document leakage vs. true physiological performance.
2. **ETDD70 Pipeline:** Implement `pymovements`/CSV feature extraction, feature-group partitioning, nested-CV baseline vs. optimised comparison, in-fold augmentation ablation, and SHAP stability analysis.
3. **`ds003126` fMRI Pipeline:** Implement ROI feature extraction (extending `view_fmri.py` / `nilearn`), participant-independent classification (dyslexia vs. control vs. SpD), and ROI attribution maps.
4. **Cross-Dataset Synthesis:** Aggregate metrics, XAI rankings, and limitations into reproducible experiment reports.

---

## 4. References

- Banfi, C., Koschutnig, K., Moll, K., Schulte-Körne, G., Fink, A., & Landerl, K. (2020). Reading-related functional activity in children with isolated spelling deficits and dyslexia. *Language, Cognition and Neuroscience*. https://doi.org/10.1080/23273798.2020.1859569
- Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns*, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
- Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *NeurIPS*, 30.
- Nerušil, B., et al. (2021). *Scientific Reports*, 11, 15687. https://doi.org/10.1038/s41598-021-95275-1
- Nilsson Benfatto, M., et al. (2016). *PLoS ONE*, 11(12), e0165508.
- Rello, L., & Ballesteros, M. (2015). *Proceedings of W4A '15*.
- Sedmidubský, J., et al. (2024). *SISAP 2024* (pp. 1–14). Springer.
- Vajs, I., et al. (2022). *Sensors*, 22(13), 4900. https://doi.org/10.3390/s22134900
- Vajs, I., et al. (2023). *Brain Sciences*, 13(3), 405. https://doi.org/10.3390/brainsci13030405
- Wang, H., et al. (2013). *AIED 2013 Workshops, CEUR Workshop Proceedings*, Vol. 1009.
