import streamlit as st
import pandas as pd
from pathlib import Path
from agent.agent import generate_rca

st.set_page_config(page_title="RCM AI Agent", layout="wide")
st.title("RCM AI Agent")

csv_path = Path("data/rcm_incidents.csv")
sql_path = Path("data/sql_queries.txt")

if not csv_path.exists():
    st.error("rcm_incidents.csv not found in the data folder.")
    st.stop()

df = pd.read_csv(csv_path)

st.subheader("Incident History")
st.dataframe(df, use_container_width=True)

st.subheader("SQL Knowledge Base")
if sql_path.exists():
    st.code(sql_path.read_text(), language="sql")
else:
    st.warning("sql_queries.txt not found")

def triage_issue(issue_text: str):
    issue_text = issue_text.strip().lower()

    if not issue_text:
        return None

    mapping = [
        {
            "key": "claim",
            "incident": "Claim stuck in Pending",
            "category": "Billing",
            "resolution": "Restart billing workflow",
            "validation": [
                "Check charge posting status",
                "Verify billing entity is active",
                "Confirm encounter exists",
            ],
        },
        {
            "key": "charge",
            "incident": "Charge missing",
            "category": "Revenue",
            "resolution": "Rebuild charge",
            "validation": [
                "Check CHARGE records",
                "Verify BILL_ITEM linkage",
                "Confirm order was completed",
            ],
        },
        {
            "key": "patient",
            "incident": "Patient duplicate",
            "category": "Registration",
            "resolution": "Merge patient records",
            "validation": [
                "Check PERSON / PERSON_ALIAS records",
                "Verify MRN and alias data",
                "Confirm no duplicate encounter",
            ],
        },
        {
            "key": "order",
            "incident": "Order not generated",
            "category": "Orders",
            "resolution": "Verify order interface",
            "validation": [
                "Check ORDER_CATALOG setup",
                "Verify ORDER_ACTION history",
                "Confirm order status and catalog",
            ],
        },
        {
            "key": "insurance",
            "incident": "Insurance inactive",
            "category": "Benefits",
            "resolution": "Update insurance eligibility",
            "validation": [
                "Check HEALTH_PLAN active status",
                "Verify encounter coverage",
                "Confirm benefits eligibility feed",
            ],
        },
        {
            "key": "encounter",
            "incident": "Encounter missing",
            "category": "Billing",
            "resolution": "Verify encounter creation",
            "validation": [
                "Check ENCOUNTER record",
                "Verify FIN and MRN alias",
                "Confirm encounter is active",
            ],
        },
    ]

    for item in mapping:
        if item["key"] in issue_text:
            row = df[df["incident"].str.contains(item["incident"], case=False, na=False)]
            if not row.empty:
                result = row.iloc[0].to_dict()
                result["validation"] = item["validation"]
                return result

    matches = df[df["incident"].str.contains(issue_text, case=False, na=False)]
    if not matches.empty:
        result = matches.iloc[0].to_dict()
        result["validation"] = ["Review related records in the matching workflow"]
        return result

    return None

st.divider()

issue = st.text_input(
    "Describe your RCM issue",
    placeholder="Example: Claim stuck in Pending"
)

if st.button("Analyze Issue"):
    result = triage_issue(issue)

    if result is None:
        st.error("No matching incident found.")
    else:
        st.success("Triage Result")

        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Matched Incident:** {result['incident']}")
            st.write(f"**Category:** {result['category']}")
        with col2:
            st.write(f"**Likely Resolution:** {result['resolution']}")
            st.write("**Confidence:** Medium")

        st.subheader("Validation Steps")
        for step in result["validation"]:
            st.write(f"- {step}")

        rca = generate_rca(
            issue,
            result["category"],
            result["resolution"],
            result["validation"]
        )

        st.subheader("Draft RCA")
        st.write(rca)
        