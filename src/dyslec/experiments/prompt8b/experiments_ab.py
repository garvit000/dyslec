"""Experiments A (Simple Interpretable Baselines) and B (7-Way Task Ablation)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from dyslec.experiments.metrics import get_inner_scoring_dict
from dyslec.experiments.prompt8b.core import (
    Prompt8BContext,
    build_inner_cv_indices,
    evaluate_outer_cv_estimator,
    run_serial_nested_search_fold,
    summarize_oof_and_folds,
)


def run_experiment_a_baselines(
    ctx: Prompt8BContext,
    config: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Evaluate simple interpretable reading-behaviour baselines on identical outer folds."""
    b_cfg = config["baselines"]
    a3_cols = [
        f"{p}_{s}"
        for p in ("T1", "T4", "T5")
        for s in b_cfg["A3_3task_classic_24_suffixes"]
    ]
    baseline_sets: dict[str, list[str]] = {
        "A1_t4_core_4": list(b_cfg["A1_t4_core_4"]),
        "A2_t4_classic_8": list(b_cfg["A2_t4_classic_8"]),
        "A3_3task_classic_24": a3_cols,
    }

    all_folds: list[dict[str, Any]] = []
    all_oof: list[dict[str, Any]] = []
    all_summaries: list[dict[str, Any]] = []
    scoring = get_inner_scoring_dict()

    for b_name, cols in baseline_sets.items():
        missing = [c for c in cols if c not in ctx.e4_df.columns]
        if missing:
            raise ValueError(f"Baseline '{b_name}' references missing columns: {missing}")
        X_sub = ctx.e4_df[cols].to_numpy(dtype=float)

        # 1. Fixed default LogisticRegression(C=1.0, L2) — zero tuning
        def _fit_fixed_lr(X_tr, y_tr, g_tr, te_parts, fold_idx):
            pipe = Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(C=1.0, penalty="l2", solver="liblinear", max_iter=2000, random_state=ctx.random_seed)),
            ])
            pipe.fit(X_tr, y_tr)
            return pipe, {"baseline_set": b_name, "n_features": len(cols), "model_variant": "fixed_lr_C1"}

        f1, o1, s1 = evaluate_outer_cv_estimator(ctx, X_sub, f"{b_name}__fixed_lr", _fit_fixed_lr)
        s1.update({"baseline_set": b_name, "n_features": len(cols), "model_variant": "fixed_lr_C1"})
        all_folds.extend(f1)
        all_oof.extend(o1)
        all_summaries.append(s1)

        # 2. Inner-CV tuned LogisticRegression (C & L1/L2)
        def _fit_tuned_lr(X_tr, y_tr, g_tr, te_parts, fold_idx):
            inner_cv = build_inner_cv_indices(ctx, X_tr, y_tr, g_tr, te_parts)
            pipe = Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(solver="liblinear", max_iter=2000, random_state=ctx.random_seed)),
            ])
            gs = GridSearchCV(
                pipe,
                param_grid={"clf__C": [0.01, 0.05, 0.1, 0.5, 1.0, 5.0], "clf__penalty": ["l1", "l2"]},
                cv=inner_cv,
                scoring=scoring,
                refit="balanced_accuracy",
                n_jobs=1,
            )
            gs.fit(X_tr, y_tr)
            return gs.best_estimator_, {
                "baseline_set": b_name,
                "n_features": len(cols),
                "model_variant": "tuned_lr",
                "inner_cv_balanced_accuracy": float(gs.cv_results_["mean_test_balanced_accuracy"][gs.best_index_]),
            }

        f2, o2, s2 = evaluate_outer_cv_estimator(ctx, X_sub, f"{b_name}__tuned_lr", _fit_tuned_lr)
        s2.update({"baseline_set": b_name, "n_features": len(cols), "model_variant": "tuned_lr"})
        all_folds.extend(f2)
        all_oof.extend(o2)
        all_summaries.append(s2)

    return pd.DataFrame(all_summaries), pd.DataFrame(all_folds), pd.DataFrame(all_oof)


def _select_nested_from_fold_tables(
    fold_df: pd.DataFrame,
    oof_df: pd.DataFrame,
    combo_name: str,
    candidate_models: list[str],
) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame]:
    """Compute inner-CV nested model selection from existing per-family fold/OOF tables."""
    sub_f = fold_df[fold_df["model_name"].isin(candidate_models)].copy()
    sel_folds: list[dict[str, Any]] = []
    sel_oof: list[dict[str, Any]] = []

    for fold_idx in sorted(sub_f["outer_fold"].unique()):
        winner = sub_f[sub_f["outer_fold"] == fold_idx].sort_values(
            by=["inner_cv_balanced_accuracy", "inner_cv_roc_auc", "inner_cv_f1", "model_name"],
            ascending=[False, False, False, True],
        ).iloc[0]
        win_model = str(winner["model_name"])
        row = winner.to_dict()
        row["task_combination"] = combo_name
        row["selected_model_family"] = win_model
        row["model_name"] = "nested_model_selection"
        sel_folds.append(row)

        o_slice = oof_df[(oof_df["outer_fold"] == fold_idx) & (oof_df["model_name"] == win_model)].copy()
        o_slice["task_combination"] = combo_name
        o_slice["selected_model_family"] = win_model
        o_slice["model_name"] = "nested_model_selection"
        sel_oof.extend(o_slice.to_dict(orient="records"))

    sel_f_df = pd.DataFrame(sel_folds)
    sel_o_df = pd.DataFrame(sel_oof)
    summary = summarize_oof_and_folds(f"{combo_name}__nested_model_selection", sel_f_df, sel_o_df)
    summary["task_combination"] = combo_name
    summary["model_name"] = "nested_model_selection"
    summary["n_features"] = int(sel_f_df["n_features_input"].iloc[0]) if "n_features_input" in sel_f_df.columns else int(sel_f_df["n_features"].iloc[0])
    summary["selected_families"] = "; ".join(
        f"F{int(r['outer_fold'])}:{r['selected_model_family']}"
        for _, r in sel_f_df.sort_values("outer_fold").iterrows()
    )
    return summary, sel_f_df, sel_o_df


def run_experiment_b_task_ablation(
    ctx: Prompt8BContext,
    config: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Run 7-combination task ablation (T1, T4, T5, T1+T4, T1+T5, T4+T5, T1+T4+T5)."""
    ab_cfg = config["task_ablation"]
    candidates = list(ab_cfg["candidate_models"])
    n_iter = int(ab_cfg["randomized_n_iter"])

    p7a_folds = pd.read_csv(ctx.prompt7a_run_dir / "fold_metrics.csv")
    p7a_oof = pd.read_csv(ctx.prompt7a_run_dir / "oof_predictions.csv")

    existing_map = {
        "T1": "E1_T1_Syllables",
        "T4": "E2_T4_Meaningful_Text",
        "T5": "E3_T5_Pseudo_Text",
        "T1+T4+T5": "E4_combined_3task",
    }
    two_task_prefixes = {
        "T1+T4": ("T1_", "T4_"),
        "T1+T5": ("T1_", "T5_"),
        "T4+T5": ("T4_", "T5_"),
    }

    summary_rows: list[dict[str, Any]] = []
    fold_rows_all: list[pd.DataFrame] = []
    oof_rows_all: list[pd.DataFrame] = []

    # Reuse exact Prompt 7A outputs for T1, T4, T5, T1+T4+T5
    for combo, fs_key in existing_map.items():
        sub_f = p7a_folds[(p7a_folds["feature_set_key"] == fs_key) & (p7a_folds["model_name"].isin(candidates))].copy()
        sub_o = p7a_oof[(p7a_oof["feature_set_key"] == fs_key) & (p7a_oof["model_name"].isin(candidates))].copy()
        sub_f["task_combination"] = combo
        sub_o["task_combination"] = combo
        fold_rows_all.append(sub_f)
        oof_rows_all.append(sub_o)

        n_feat = int(sub_f["n_features_input"].iloc[0])
        for m in candidates:
            mf = sub_f[sub_f["model_name"] == m]
            mo = sub_o[sub_o["model_name"] == m]
            s = summarize_oof_and_folds(f"{combo}__{m}", mf, mo)
            s.update({"task_combination": combo, "model_name": m, "n_features": n_feat, "source": "prompt7a_reused"})
            summary_rows.append(s)

        sel_s, sel_f, sel_o = _select_nested_from_fold_tables(sub_f, sub_o, combo, candidates)
        sel_s["source"] = "prompt7a_reused"
        summary_rows.append(sel_s)
        fold_rows_all.append(sel_f)
        oof_rows_all.append(sel_o)

    # Execute the 3 new 2-task combinations serially using identical splits and specs
    for combo, prefixes in two_task_prefixes.items():
        cols = [c for c in ctx.e4_feature_cols if c.startswith(prefixes)]
        X_sub = ctx.e4_df[cols].to_numpy(dtype=float)
        combo_folds: list[dict[str, Any]] = []
        combo_oof: list[dict[str, Any]] = []

        for m in candidates:
            def _fit_m(X_tr, y_tr, g_tr, te_parts, fold_idx, _m=m, _cols=cols):
                est, meta = run_serial_nested_search_fold(
                    ctx, _m, X_tr, y_tr, g_tr, te_parts, randomized_n_iter=n_iter
                )
                meta.update({"task_combination": combo, "n_features_input": len(_cols)})
                return est, meta

            f_m, o_m, s_m = evaluate_outer_cv_estimator(ctx, X_sub, f"{combo}__{m}", _fit_m)
            s_m.update({"task_combination": combo, "model_name": m, "n_features": len(cols), "source": "prompt8b_new"})
            summary_rows.append(s_m)
            combo_folds.extend(f_m)
            combo_oof.extend(o_m)

        cf_df = pd.DataFrame(combo_folds)
        co_df = pd.DataFrame(combo_oof)
        co_df["task_combination"] = combo
        co_df["model_name"] = co_df["experiment_label"].str.split("__").str[1]
        fold_rows_all.append(cf_df)
        oof_rows_all.append(co_df)

        sel_s, sel_f, sel_o = _select_nested_from_fold_tables(cf_df, co_df, combo, candidates)
        sel_s["source"] = "prompt8b_new"
        summary_rows.append(sel_s)
        fold_rows_all.append(sel_f)
        oof_rows_all.append(sel_o)

    return (
        pd.DataFrame(summary_rows),
        pd.concat(fold_rows_all, ignore_index=True),
        pd.concat(oof_rows_all, ignore_index=True),
    )
