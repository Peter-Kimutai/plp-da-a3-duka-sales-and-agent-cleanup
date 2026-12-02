"""Reusable cleaning pipeline for the mobile-money agent network."""
from __future__ import annotations
import numpy as np
import pandas as pd

CANONICAL_TYPES = {"deposit": "Deposit", "withdrawal": "Withdrawal"}


def clean_agent_data(txns: pd.DataFrame, agents: pd.DataFrame):
    """Clean raw agent transactions and merge with the agent register.

    Rules applied (in order)
    ------------------------
    1. Uniqueness ....... drop duplicate txn_id (keep first).
    2. Consistency ...... trim + case-fold txn_type; map to Deposit/Withdrawal.
    3. Validity(amount) . coerce to numeric.
    4. Completeness ..... impute missing/invalid amount with per-txn_type
                          median; flag via amount_imputed.
    5. Validity(dates) .. parse mixed '-' and '/' formats; drop unparseable.
    6. Accuracy ......... flag IQR outliers per txn_type (Q3 + 1.5*IQR).
    7. Integrity ........ left-join agents; unknown-agent rows kept with
                          county='Unknown' and agent_known=False.

    Returns
    -------
    clean_df : DataFrame with columns
        txn_id, agent_id, txn_type, amount, txn_date,
        amount_imputed, is_outlier, county, agent_known
    log : DataFrame with columns
        step, dimension, issue, rows_affected, action
    """
    log = []
    df = txns.copy()

    # 1 — Uniqueness
    dup_mask = df.duplicated(subset="txn_id", keep="first")
    df = df.loc[~dup_mask].copy()
    log.append(("uniqueness", "Uniqueness", "Duplicate txn_id rows",
                int(dup_mask.sum()), "dropped"))

    # 2 — Consistency: txn_type
    df["txn_type"] = (df["txn_type"].astype(str)
                      .str.strip().str.lower()
                      .map(CANONICAL_TYPES))
    bad_type = int(df["txn_type"].isna().sum())
    df = df.dropna(subset=["txn_type"]).copy()
    log.append(("consistency", "Consistency",
                "txn_type not in {Deposit, Withdrawal}",
                bad_type, "standardised or dropped if unmappable"))

    # 3 — Validity: amount
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # 4 — Completeness: impute with per-txn_type median
    df["amount_imputed"] = df["amount"].isna()
    n_bad = int(df["amount_imputed"].sum())
    median_by_type = df.groupby("txn_type")["amount"].transform("median")
    df["amount"] = df["amount"].fillna(median_by_type)
    log.append(("completeness", "Completeness",
                "Missing / invalid amount",
                n_bad, "imputed with txn_type median; flagged"))

    # 5 — Validity: txn_date
    df["txn_date"] = pd.to_datetime(df["txn_date"], format="mixed",
                                    errors="coerce")
    bad_dates = int(df["txn_date"].isna().sum())
    df = df.dropna(subset=["txn_date"]).copy()
    log.append(("validity", "Validity", "Unparseable txn_date",
                bad_dates, "dropped after mixed-format parse"))

    # 6 — Accuracy: IQR outliers per txn_type
    df["is_outlier"] = False
    for t, grp in df.groupby("txn_type"):
        q1, q3 = grp["amount"].quantile([0.25, 0.75])
        hi = q3 + 1.5 * (q3 - q1)
        df.loc[(df["txn_type"] == t) & (df["amount"] > hi), "is_outlier"] = True
    log.append(("accuracy", "Accuracy",
                "Amounts above Q3+1.5*IQR (per txn_type)",
                int(df["is_outlier"].sum()), "flagged, not dropped"))

    # 7 — Integrity: merge agent register
    merged = df.merge(agents[["agent_id", "county"]], on="agent_id",
                      how="left", validate="many_to_one")
    n_unknown = int(merged["county"].isna().sum())
    merged["agent_known"] = merged["county"].notna()
    merged["county"] = merged["county"].fillna("Unknown")
    log.append(("merge", "Integrity", "agent_id missing from register",
                n_unknown, "kept; county='Unknown'; agent_known=False"))

    cols = ["txn_id", "agent_id", "txn_type", "amount", "txn_date",
            "amount_imputed", "is_outlier", "county", "agent_known"]
    clean_df = merged[cols].sort_values(["txn_date", "txn_id"]).reset_index(drop=True)

    log_df = pd.DataFrame(log,
        columns=["step", "dimension", "issue", "rows_affected", "action"])
    return clean_df, log_df
