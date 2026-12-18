# Model and Feature-Set Comparison Report (Prompt 7A)

**Prespecified Primary Feature Set:** `E4_combined_3task` (`99` features across `T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text`)  
**Secondary Comparative Feature Sets:** `E1_T1_Syllables` (`33`), `E2_T4_Meaningful_Text` (`33`), `E3_T5_Pseudo_Text` (`33`), `E5_combined_with_contrasts` (`103`)

---

## 1. Complete Cross-Experiment Matrix (`30` Fixed Configurations + `1` Nested Selection)

| Feature Set | Role | Model | Bal. Acc (Mean ± SD) | Accuracy | F1 | ROC-AUC | PR-AUC | Sensitivity | Specificity | MCC | Pooled Bal. Acc | Pooled ROC-AUC |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E4_combined_3task`** | **Primary** | **`nested_model_selection`** | **`0.8345 ± 0.1517`** | **`0.8286`** | **`0.8135`** | **`0.9050`** | **`0.9342`** | **`0.7643`** | **`0.9048`** | **`0.6760`** | **`0.8286`** | **`0.8759`** |
| `E4_combined_3task` | Primary | `logistic_regression` | `0.8762 ± 0.0877` | `0.8714` | `0.8673` | `0.9384` | `0.9584` | `0.8143` | `0.9381` | `0.7594` | `0.8714` | `0.9184` |
| `E4_combined_3task` | Primary | `svm` | `0.8234 ± 0.1148` | `0.8143` | `0.8034` | `0.9213` | `0.9480` | `0.7643` | `0.8825` | `0.6451` | `0.8143` | `0.8865` |
| `E4_combined_3task` | Primary | `xgboost` | `0.7948 ± 0.1249` | `0.7857` | `0.7768` | `0.8884` | `0.8992` | `0.7929` | `0.7968` | `0.5904` | `0.7857` | `0.8555` |
| `E4_combined_3task` | Primary | `lightgbm` | `0.7694 ± 0.1107` | `0.7571` | `0.7545` | `0.8702` | `0.8858` | `0.7643` | `0.7746` | `0.5340` | `0.7571` | `0.8314` |
| `E4_combined_3task` | Primary | `random_forest` | `0.7538 ± 0.1356` | `0.7429` | `0.7352` | `0.8970` | `0.9121` | `0.7393` | `0.7683` | `0.5065` | `0.7429` | `0.8539` |
| `E4_combined_3task` | Primary | `dummy` | `0.5206 ± 0.0393` | `0.5286` | `0.5073` | `0.5206` | `0.5115` | `0.5014` | `0.5397` | `0.0414` | `0.5286` | `0.5286` |
| `E1_T1_Syllables` | Secondary | `random_forest` | `0.8095 ± 0.1754` | `0.8000` | `0.7841` | `0.8589` | `0.9039` | `0.8000` | `0.8190` | `0.6353` | `0.8000` | `0.8122` |
| `E1_T1_Syllables` | Secondary | `xgboost` | `0.8077 ± 0.1428` | `0.8000` | `0.7961` | `0.8471` | `0.8571` | `0.7964` | `0.8190` | `0.6305` | `0.8000` | `0.8098` |
| `E1_T1_Syllables` | Secondary | `svm` | `0.8032 ± 0.0922` | `0.7857` | `0.7586` | `0.8680` | `0.9171` | `0.7143` | `0.8921` | `0.6226` | `0.7857` | `0.8237` |
| `E1_T1_Syllables` | Secondary | `logistic_regression` | `0.7823 ± 0.1206` | `0.7714` | `0.7665` | `0.8924` | `0.9251` | `0.7964` | `0.7683` | `0.5752` | `0.7714` | `0.8384` |
| `E1_T1_Syllables` | Secondary | `lightgbm` | `0.7698 ± 0.1445` | `0.7571` | `0.7393` | `0.8285` | `0.8191` | `0.7714` | `0.7683` | `0.5497` | `0.7571` | `0.7914` |
| `E2_T4_Meaningful_Text` | Secondary | `xgboost` | `0.8835 ± 0.0824` | `0.8714` | `0.8635` | `0.9134` | `0.9313` | `0.8750` | `0.8921` | `0.7772` | `0.8714` | `0.8841` |
| `E2_T4_Meaningful_Text` | Secondary | `logistic_regression` | `0.8359 ± 0.1259` | `0.8143` | `0.7925` | `0.9630` | `0.9674` | `0.8179` | `0.8540` | `0.6902` | `0.8143` | `0.9200` |
| `E2_T4_Meaningful_Text` | Secondary | `svm` | `0.8345 ± 0.1042` | `0.8143` | `0.7901` | `0.9300` | `0.9381` | `0.7929` | `0.8762` | `0.6814` | `0.8143` | `0.8808` |
| `E2_T4_Meaningful_Text` | Secondary | `lightgbm` | `0.8028 ± 0.1645` | `0.7857` | `0.7491` | `0.8994` | `0.9086` | `0.7357` | `0.8698` | `0.6157` | `0.7857` | `0.8192` |
| `E2_T4_Meaningful_Text` | Secondary | `random_forest` | `0.7986 ± 0.0722` | `0.7857` | `0.7779` | `0.9259` | `0.9371` | `0.7893` | `0.8079` | `0.6015` | `0.7857` | `0.8784` |
| `E3_T5_Pseudo_Text` | Secondary | `random_forest` | `0.8250 ± 0.1146` | `0.8143` | `0.8076` | `0.8929` | `0.9302` | `0.7643` | `0.8857` | `0.6607` | `0.8143` | `0.8800` |
| `E3_T5_Pseudo_Text` | Secondary | `svm` | `0.8244 ± 0.1153` | `0.8143` | `0.7944` | `0.8929` | `0.9230` | `0.7393` | `0.9095` | `0.6643` | `0.8143` | `0.8808` |
| `E3_T5_Pseudo_Text` | Secondary | `logistic_regression` | `0.8226 ± 0.1005` | `0.8143` | `0.8072` | `0.9012` | `0.9327` | `0.7643` | `0.8810` | `0.6560` | `0.8143` | `0.8882` |
| `E3_T5_Pseudo_Text` | Secondary | `xgboost` | `0.8208 ± 0.1068` | `0.8143` | `0.8167` | `0.8973` | `0.9051` | `0.7893` | `0.8524` | `0.6458` | `0.8143` | `0.8416` |
| `E3_T5_Pseudo_Text` | Secondary | `lightgbm` | `0.7940 ± 0.1297` | `0.7857` | `0.7867` | `0.8682` | `0.8922` | `0.7643` | `0.8238` | `0.5982` | `0.7857` | `0.8335` |
| `E5_combined_with_contrasts` | Secondary | `logistic_regression` | `0.8929 ± 0.0904` | `0.8857` | `0.8790` | `0.9629` | `0.9760` | `0.8143` | `0.9714` | `0.7910` | `0.8857` | `0.9396` |
| `E5_combined_with_contrasts` | Secondary | `svm` | `0.8282 ± 0.0797` | `0.8143` | `0.7943` | `0.8764` | `0.9229` | `0.7357` | `0.9206` | `0.6626` | `0.8143` | `0.8645` |
| `E5_combined_with_contrasts` | Secondary | `xgboost` | `0.7948 ± 0.1249` | `0.7857` | `0.7768` | `0.8925` | `0.8967` | `0.7929` | `0.7968` | `0.5904` | `0.7857` | `0.8580` |
| `E5_combined_with_contrasts` | Secondary | `lightgbm` | `0.7948 ± 0.1347` | `0.7857` | `0.7711` | `0.8847` | `0.8962` | `0.7643` | `0.8254` | `0.5880` | `0.7857` | `0.8482` |
| `E5_combined_with_contrasts` | Secondary | `random_forest` | `0.7681 ± 0.1242` | `0.7571` | `0.7447` | `0.8968` | `0.9246` | `0.7393` | `0.7968` | `0.5344` | `0.7571` | `0.8620` |

*(Note: `dummy` baseline yielded `0.5206 ± 0.0393` across `E1`–`E5` identically since predictions do not depend on input features.)*

---

## 2. Exploratory Comparative Observations (Not Redefining Primary `E4`)

1. **Regularised Linear Models Excelled on Combined Feature Spaces (`E4`, `E5`):** With `N=56` outer training participants and `99–103` features, strongly regularised `logistic_regression` (`C=0.01–0.5`, L1/L2) outperformed nonlinear tree ensembles by `+0.081` to `+0.122` balanced accuracy on `E4`.
2. **Exploratory `E5` Contrasts & `E2` Meaningful Text:** On the secondary `E5` feature set, `logistic_regression` reached `0.8929 ± 0.0904` balanced accuracy (`0.9396` pooled ROC-AUC; `TN=34, FP=1, FN=7, TP=28`). Among single tasks (`33` features), `E2` (`T4_Meaningful_Text`) achieved the highest single-task discrimination (`xgboost` `0.8835 ± 0.0824` balanced accuracy; `logistic_regression` `0.9630` mean ROC-AUC / `0.9200` pooled ROC-AUC), followed by `E3` (`T5_Pseudo_Text`, `~0.82`) and `E1` (`T1_Syllables`, `~0.77–0.81`).
3. **Sensitivity vs. Specificity Pattern:** Across `E4` and `E5`, linear/SVM models exhibited higher specificity (`0.88–0.97`) than sensitivity (`0.74–0.81`) at the default `0.5` probability threshold, indicating conservative false-positive rates (`1–4` false positives out of `35` controls) with `7–10` missed dyslexic cases out of `35`.
