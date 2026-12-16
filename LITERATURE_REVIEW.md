# Literature Review

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Introduction

Developmental dyslexia is a neurobiological learning disorder characterised by persistent difficulties in accurate and/or fluent word recognition, decoding, and spelling despite adequate intelligence and educational opportunity. Conventional diagnosis relies on standardised behavioural and psychometric batteries administered after reading failure becomes apparent. Recent computational research leverages **eye-tracking**, **neuroimaging (fMRI, sMRI, DTI, EEG)**, and **machine learning (ML)** to identify objective biomarkers earlier and more consistently.

---

## 2. Eye-Tracking-Based Dyslexia Classification

### 2.1 Foundational Studies
- **Rello & Ballesteros (2015)** pioneered ML-based dyslexia screening from eye-tracking measures in Spanish readers (children and adults), training an SVM on fixation duration, saccade length, regression count, and reading time to achieve **80.18%** accuracy.
- **Nilsson Benfatto et al. (2016)** demonstrated scalable school-age screening in 185 Swedish second-grade children (97 high-risk/dyslexic, 88 controls) using <1 minute of binocular reading recordings and predictive modelling with resampling, establishing that brief oculomotor profiles strongly predict reading disability.

### 2.2 Feature Engineering vs. End-to-End Deep Learning
- **Traditional Feature Engineering:** Raatikainen et al. (2021) combined Random Forest feature selection with SVM on reading eye movements (`Array`, 100087). Vajs et al. (2022) introduced spatiotemporal eye-tracking feature sets in children (`Sensors`, 4900). Shalileh et al. (2023) integrated eye-movement metrics with demographic variables in school pupils (`PLOS ONE`, e0292047).
- **Holistic & Deep Representations:** Nerušil et al. (2021) proposed a holistic CNN/signal-processing approach on raw gaze trajectories (`Scientific Reports`, 15687). Vajs et al. (2023) transformed gaze plots into visual representations classified by VGG16 (`Brain Sciences`, 405).
- **ETDD70 Benchmark:** Dostálová et al. (2024) and Sedmidubský et al. (2024) released **ETDD70** (70 Czech children aged 9–10; 35 dyslexic, 35 control; 250 Hz across syllable, meaningful-text, and pseudo-text tasks), reporting ~90% accuracy across MLP, ResNet, and XGBoost baselines.

### 2.3 Developmental Differences: Child vs. Adult Eye-Tracking
Children exhibit developing oculomotor control, longer fixations, and pronounced phonological decoding bottlenecks on pseudo-words. Adults with dyslexia frequently develop compensatory strategies (context prediction, expanded visual span) that mask raw reading-speed deficits, shifting discriminative signal toward subtle regressive saccades, scanpath entropy, and low-frequency word fixations. Consequently, classifiers trained on child cohorts do not transfer directly to adults without age-matched normalisation.

---

## 3. Neuroimaging-Based Dyslexia Classification

### 3.1 Structural MRI and Diffusion Tensor Imaging
- **Tamboer et al. (2016)** applied SVM classification to structural MRI scans of university students with and without dyslexia (`NeuroImage: Clinical`), demonstrating individual-level neuroanatomical predictability.
- **Cui et al. (2016)** used DTI white-matter connectivity features with SVM (`Human Brain Mapping`), identifying disrupted structural connectivity in left-hemisphere reading tracts.
- **Płoński et al. (2017)** evaluated a multi-parameter structural MRI ML approach across a multisite pediatric sample (`Human Brain Mapping`), highlighting both neuroanatomical separability and cross-site heterogeneity challenges.

### 3.2 Task-Based Functional MRI (`ds003126`)
- **Banfi et al. (2020)** collected 3T task-fMRI and T1w MRI from 58 children (20 dyslexic, 16 isolated spelling deficits [SpD], 22 typical controls) reading 60 words and 60 pseudohomophones (`OpenNeuro ds003126`). Functional MRI literature consistently implicates hypoactivation in the left temporoparietal cortex and ventral occipitotemporal cortex (Visual Word Form Area) alongside compensatory frontal/right-hemisphere patterns. Moving from univariate group contrasts to single-subject ML classification on `ds003126` enables testing whether neural activity separates dyslexia from isolated spelling deficits.

### 3.3 Electroencephalography (EEG) & Cognitive-State Proxies
- In dyslexia research, EEG studies examine spectral power (theta, alpha, beta, gamma), event-related potentials (N170, mismatch negativity), and functional connectivity.
- By contrast, the **Confused-EEG** dataset (Wang et al., 2013) used in the repository's existing `model/train.py` pipeline records single-channel NeuroSky EEG from *adult* MOOC learners watching video clips to detect cognitive confusion—achieving weak above-chance performance in the original study. Recognising this distinction is essential so adult cognitive-state EEG is treated strictly as a methodological/pipeline audit rather than a pediatric dyslexia biomarker.

---

## 4. Methodological Rigour: Validation, Leakage, Augmentation, and XAI

### 4.1 Participant-Level Validation & Data Leakage
**Kapoor & Narayanan (2023)** documented how data leakage causes widespread reproducibility failures in ML-based science. In physiological and eye-tracking studies with multiple trials per participant, random row-level splits allow subject-specific oculomotor or EEG signatures—or explicit identifiers like `SubjectID`—to leak across train and test sets. Strict **participant-independent validation** (`GroupKFold` / Leave-One-Subject-Out) with **in-fold scaling and feature selection** is mandatory for clinical validity.

### 4.2 Data Augmentation Under Small Sample Sizes
Clinical dyslexia datasets typically contain 50–200 participants. Oversampling methods such as SMOTE (Chawla et al., 2002) or physiological signal jittering are often proposed to mitigate small-$N$ overfitting. However, applying augmentation *before* cross-validation leaks synthetic neighbours across splits; rigorous evaluation requires applying augmentation **strictly inside training folds** and verifying physiological plausibility.

### 4.3 Explainable AI (XAI)
Post-hoc attribution frameworks such as **SHAP** (Lundberg & Lee, 2017) and **LIME** (Ribeiro et al., 2016) quantify feature contributions to model predictions. In dyslexia detection, XAI bridges black-box classifiers and cognitive neuroscience by confirming whether models rely on theoretically grounded markers (e.g., regression counts, fixation durations, left-hemisphere reading-network ROIs) rather than recording artifacts.

---

## 5. References

- Banfi, C., Koschutnig, K., Moll, K., Schulte-Körne, G., Fink, A., & Landerl, K. (2020). Reading-related functional activity in children with isolated spelling deficits and dyslexia. *Language, Cognition and Neuroscience*. https://doi.org/10.1080/23273798.2020.1859569
- Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic Minority Over-sampling Technique. *Journal of Artificial Intelligence Research*, 16, 321–357.
- Cui, Z., Xia, Z., Su, M., Shu, H., & Gong, G. (2016). Disrupted white matter connectivity underlying developmental dyslexia: A machine learning approach. *Human Brain Mapping*, 37(4), 1443–1458. https://doi.org/10.1002/hbm.23112
- Dostálová, N., et al. (2024). *ETDD70: Eye-tracking dyslexia dataset* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.13332134
- Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns*, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
- Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems (NeurIPS)*, 30.
- Nerušil, B., Polec, J., Škunda, J., & Kačur, J. (2021). Eye tracking based dyslexia detection using a holistic approach. *Scientific Reports*, 11, 15687. https://doi.org/10.1038/s41598-021-95275-1
- Nilsson Benfatto, M., Öqvist Seimyr, G., Ygge, J., Pansell, T., Rydberg, A., & Jacobson, C. (2016). Screening for dyslexia using eye tracking during reading. *PLoS ONE*, 11(12), e0165508.
- Płoński, P., et al. (2017). Multi-parameter machine learning approach to the neuroanatomical basis of developmental dyslexia. *Human Brain Mapping*, 38(2), 900–908. https://doi.org/10.1002/hbm.23426
- Raatikainen, P., Hautala, J., Loberg, O., Kärkkäinen, T., Leppänen, P., & Nieminen, P. (2021). Detection of developmental dyslexia with machine learning using eye movement data. *Array*, 12, 100087. https://doi.org/10.1016/j.array.2021.100087
- Rello, L., & Ballesteros, M. (2015). Detecting readers with dyslexia using machine learning with eye tracking measures. *Proceedings of W4A '15*.
- Ribeiro, M. T., Singh, S., & Guestrin, C. (2016). "Why should I trust you?": Explaining the predictions of any classifier. *Proceedings of KDD '16*, 1135–1144.
- Sedmidubský, J., Dostálová, N., Švaříček, R., & Culemann, W. (2024). ETDD70: Eye-tracking dataset for classification of dyslexia using AI-based methods. *SISAP 2024* (pp. 1–14). Springer.
- Shalileh, S., Ignatov, D., Lopukhina, A., & Dragoy, O. (2023). Identifying dyslexia in school pupils from eye movement and demographic data using artificial intelligence. *PLOS ONE*, 18(11), e0292047. https://doi.org/10.1371/journal.pone.0292047
- Tamboer, P., Vorst, H. C. M., Ghebreab, S., & Scholte, H. S. (2016). Machine learning and dyslexia: Classification of individual structural neuro-imaging scans of students with and without dyslexia. *NeuroImage: Clinical*, 11, 508–514. https://doi.org/10.1016/j.nicl.2016.03.014
- Vajs, I., Ković, V., Papić, T., Savić, A. M., & Janković, M. M. (2022). Spatiotemporal eye-tracking feature set for improved recognition of dyslexic reading patterns in children. *Sensors*, 22(13), 4900. https://doi.org/10.3390/s22134900
- Vajs, I., Ković, V., Papić, T., Savić, A. M., & Janković, M. M. (2023). Dyslexia detection in children using eye tracking data based on VGG16 network. *Brain Sciences*, 13(3), 405. https://doi.org/10.3390/brainsci13030405
- Wang, H., Li, Y., Hu, X., Yang, Y., Meng, Z., & Chang, K. (2013). Using EEG to improve Massive Open Online Courses feedback interaction. *AIED 2013 Workshops, CEUR Workshop Proceedings*, Vol. 1009.
