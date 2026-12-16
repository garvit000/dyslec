# Research Gap Analysis

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Methodological Gaps Across Literature Domains

### 1.1 Existing AI-Based Dyslexia Detection Approaches
Prior AI studies have demonstrated promising classification accuracy across eye-tracking, structural/functional MRI, EEG, and handwriting modalities. However, the literature is fragmented into single-modality, single-dataset proof-of-concept papers with inconsistent preprocessing, small sample sizes ($N \approx 30\text{–}185$), and limited cross-study comparability (Kapoor & Narayanan, 2023).

### 1.2 Eye-Tracking-Based Classification
Foundational studies (Rello & Ballesteros, 2015; Nilsson Benfatto et al., 2016) and recent benchmarks (Raatikainen et al., 2021; Nerušil et al., 2021; Vajs et al., 2022, 2023; Shalileh et al., 2023; Sedmidubský et al., 2024) establish that fixations, saccades, and regressions distinguish dyslexic from typical readers at ~80–92% accuracy. **Gap:** Most studies report aggregate accuracy on a single cohort without decomposing which *functional feature groups* (temporal vs. spatial vs. regressive) drive performance or whether those feature rankings hold across tasks and age groups.

### 1.3 Neuroimaging-Based Classification
Structural and diffusion MRI studies using SVM and multi-parameter ML (Tamboer et al., 2016; Cui et al., 2016; Płoński et al., 2017) show above-chance classification (~70–84%) of dyslexia from neuroanatomical and white-matter features. Functional MRI studies such as Banfi et al. (2020) (`ds003126`) focus on univariate/group-level GLM contrasts between dyslexia, isolated spelling deficits (SpD), and typical readers. **Gap:** Predictive single-subject ML classification and out-of-sample interpretation on `ds003126`—particularly distinguishing *dyslexia* from *isolated spelling deficits*—remain underexplored compared to binary dyslexic-vs-control studies.

### 1.4 Traditional ML vs. Deep Learning & Optimised Pipelines
While deep architectures (e.g., VGG16 scanpath classifiers in Vajs et al., 2023; ResNet/MLP in Sedmidubský et al., 2024; 3D CNNs for fMRI) are increasingly popular, rigorous head-to-head comparisons against well-regularised traditional ML (Logistic Regression, SVM, Random Forest, XGBoost) under identical nested cross-validation splits are rare. **Gap:** It is often unclear whether reported gains from complex models stem from genuine representational power, hyperparameter tuning, or uncontrolled validation leakage.

### 1.5 Feature Extraction and Selection Methods
Existing pipelines—including the current repository's `model/train.py`—frequently perform feature selection (e.g., `mutual_info_classif`) or scaling across the *entire dataset* or before participant-level splitting. **Gap:** Feature selection and scaling outside cross-validation folds inflate apparent performance and distort feature importance rankings (Kapoor & Narayanan, 2023).

### 1.6 Data Augmentation Approaches
Small clinical cohorts ($N = 58\text{–}70$) motivate oversampling and synthetic data generation (e.g., SMOTE, time-series jittering, synthetic scanpath expansion). **Gap:** Numerous applied papers apply SMOTE *prior* to train/test splitting, leaking test-subject neighbourhood structure into training folds. Furthermore, few studies run controlled **ablation experiments** (augmentation vs. no augmentation strictly inside training folds) to test whether augmentation actually improves *unseen-participant* generalisation.

### 1.7 Participant-Level Validation Methods
When multiple trials, reading tasks, or time-windows exist per participant, random row-level splits allow samples from the same individual to appear in both train and test sets. For example, in the existing repository (`model/train.py`), `SubjectID` and `VideoID` are included as input features and rows are split randomly (`train_test_split`), meaning the ~94.5% test accuracy reflects subject/video memorisation rather than generalisable neurophysiological signal. **Gap:** Strict participant-independent validation (`GroupKFold` / Leave-One-Subject-Out) is not yet universally enforced as the baseline standard.

### 1.8 Explainable AI (XAI) Approaches
Post-hoc XAI methods such as SHAP and LIME are increasingly attached to dyslexia classifiers (e.g., SHAP on XGBoost/eye-tracking; Grad-CAM/SHAP on fMRI). **Gap:** Explanations are rarely tested for *fold-to-fold stability* under participant-independent CV or *cross-dataset consistency* across child and adult cohorts.

---

## 2. What Has Already Been Investigated on the Selected Datasets

| Dataset | Modality & Cohort | Already Investigated | Remaining Scientific Gap |
| :--- | :--- | :--- | :--- |
| **ETDD70** (Dostálová et al., 2024; Sedmidubský et al., 2024) | 250 Hz eye-tracking; 70 Czech children (9–10 yrs; 35 dyslexic, 35 control); 3 reading tasks | Benchmark release; baseline ML/DL classification (MLP, ResNet, XGBoost ~90% accuracy); `pymovements` integration | Systematic feature-group ablation, nested-CV baseline vs. optimised comparison, strict in-fold augmentation ablation, and cross-age synthesis with adult cohorts |
| **OpenNeuro `ds003126`** (Banfi et al., 2020) | 3T task-fMRI & T1w; 58 children (20 dyslexic, 16 SpD, 22 control); word/pseudohomophone reading | Group-level GLM activation contrasts across reading/spelling profiles | Participant-independent ML classification (including 3-group / SpD vs. dyslexia discrimination) and ROI-level XAI interpretation |
| **Confused-EEG** (Wang et al., 2013; repo `model/train.py`) | Single-channel EEG; adult MOOC learners; confusion vs. non-confusion | Pilot affective-state classification (Wang et al., 2013); repo Keras MLP (~94.5% with `SubjectID`/`VideoID` & random split) | Auditing identifier/split leakage, evaluating genuine spectral EEG signal under subject-independent CV, and documenting why adult confusion EEG is a non-clinical proxy |

---

## 3. Non-Novelty Guardrail

> **Explicit Methodological Principle:** *We do not claim scientific novelty merely by applying a different classifier (e.g., substituting XGBoost, LightGBM, or a neural network) to an existing public dataset such as ETDD70 or `ds003126`.*

Simply reporting a higher accuracy number on a benchmark without controlling for participant-level leakage, feature-selection leakage, or in-fold augmentation does not constitute a defensible scientific contribution.

---

## 4. Defensible Research Contribution Supported by the Literature

The defensible contribution of this research lies in **methodological rigour, controlled ablation, and cross-modal/cross-age scientific synthesis**:
1. Enforcing **zero-leakage participant-independent validation** (and auditing existing leakage in `model/train.py` as a concrete case study).
2. Conducting **controlled, paired ablations** (baseline vs. nested-CV optimised; non-augmented vs. strictly in-fold augmented; functional feature-group ablations) across **eye-tracking (ETDD70)** and **neuroimaging (`ds003126` fMRI + EEG audit)**.
3. Evaluating **XAI feature stability (SHAP / permutation importance)** and **cross-dataset consistency** between child and adult reading/cognitive cohorts to establish realistic boundaries for early dyslexia screening.

---

## 5. References

- Banfi, C., Koschutnig, K., Moll, K., Schulte-Körne, G., Fink, A., & Landerl, K. (2020). Reading-related functional activity in children with isolated spelling deficits and dyslexia. *Language, Cognition and Neuroscience*. https://doi.org/10.1080/23273798.2020.1859569
- Cui, Z., Xia, Z., Su, M., Shu, H., & Gong, G. (2016). Disrupted white matter connectivity underlying developmental dyslexia: A machine learning approach. *Human Brain Mapping*, 37(4), 1443–1458. https://doi.org/10.1002/hbm.23112
- Dostálová, N., et al. (2024). *ETDD70: Eye-tracking dyslexia dataset* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.13332134
- Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns*, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
- Nerušil, B., Polec, J., Škunda, J., & Kačur, J. (2021). Eye tracking based dyslexia detection using a holistic approach. *Scientific Reports*, 11, 15687. https://doi.org/10.1038/s41598-021-95275-1
- Nilsson Benfatto, M., Öqvist Seimyr, G., Ygge, J., Pansell, T., Rydberg, A., & Jacobson, C. (2016). Screening for dyslexia using eye tracking during reading. *PLoS ONE*, 11(12), e0165508.
- Płoński, P., et al. (2017). Multi-parameter machine learning approach to the neuroanatomical basis of developmental dyslexia. *Human Brain Mapping*, 38(2), 900–908. https://doi.org/10.1002/hbm.23426
- Raatikainen, P., Hautala, J., Loberg, O., Kärkkäinen, T., Leppänen, P., & Nieminen, P. (2021). Detection of developmental dyslexia with machine learning using eye movement data. *Array*, 12, 100087. https://doi.org/10.1016/j.array.2021.100087
- Rello, L., & Ballesteros, M. (2015). Detecting readers with dyslexia using machine learning with eye tracking measures. *Proceedings of W4A '15*.
- Sedmidubský, J., Dostálová, N., Švaříček, R., & Culemann, W. (2024). ETDD70: Eye-tracking dataset for classification of dyslexia using AI-based methods. *SISAP 2024* (pp. 1–14). Springer.
- Shalileh, S., Ignatov, D., Lopukhina, A., & Dragoy, O. (2023). Identifying dyslexia in school pupils from eye movement and demographic data using artificial intelligence. *PLOS ONE*, 18(11), e0292047. https://doi.org/10.1371/journal.pone.0292047
- Tamboer, P., Vorst, H. C. M., Ghebreab, S., & Scholte, H. S. (2016). Machine learning and dyslexia: Classification of individual structural neuro-imaging scans of students with and without dyslexia. *NeuroImage: Clinical*, 11, 508–514. https://doi.org/10.1016/j.nicl.2016.03.014
- Vajs, I., Ković, V., Papić, T., Savić, A. M., & Janković, M. M. (2022). Spatiotemporal eye-tracking feature set for improved recognition of dyslexic reading patterns in children. *Sensors*, 22(13), 4900. https://doi.org/10.3390/s22134900
- Vajs, I., Ković, V., Papić, T., Savić, A. M., & Janković, M. M. (2023). Dyslexia detection in children using eye tracking data based on VGG16 network. *Brain Sciences*, 13(3), 405. https://doi.org/10.3390/brainsci13030405
- Wang, H., Li, Y., Hu, X., Yang, Y., Meng, Z., & Chang, K. (2013). Using EEG to improve Massive Open Online Courses feedback interaction. *AIED 2013 Workshops, CEUR Workshop Proceedings*, Vol. 1009.
