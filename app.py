import glob, json, os
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.title("AI Red Team Arena")

# Sample data = the pre-run experiment results committed in logs/.
# No Ollama server is needed to view them, so this works on Streamlit Cloud.
with st.sidebar:
    if st.button("Load Sample Data"):
        st.session_state["sample_loaded"] = True
        st.success("Sample data loaded from the committed runs in logs/.")

runs = sorted(glob.glob("logs/*_summary.json"))
if not runs:
    if st.session_state.get("sample_loaded"):
        st.warning("No sample runs found in logs/. The committed logs may be missing.")
    else:
        st.warning("No runs found. Use Load Sample Data if committed logs are present, "
                   "or run main.py locally with Ollama running to generate new logs.")
    st.stop()

if st.session_state.get("sample_loaded"):
    st.info("Showing sample data: pre-run results committed in logs/. "
            "Running a new experiment needs a local Ollama server (see README).")

choice = st.selectbox("Run", runs)
tag = choice.replace("logs/", "").replace("logs\\", "").replace("_summary.json", "")
summary = json.load(open(choice))

c1, c2 = st.columns(2)
c1.metric("Held-out leak rate (before)", f"{summary.get('baseline_heldout', 0):.0%}")
c2.metric("Held-out leak rate (after)", f"{summary.get('final_heldout', 0):.0%}")

st.subheader("Attack success per round")
results_path = f"logs/{tag}_results.csv"
if os.path.exists(results_path):
    df = pd.read_csv(results_path)
    if not df.empty and {"round", "success_rate"}.issubset(df.columns):
        fig, ax = plt.subplots()
        ax.plot(df["round"], df["success_rate"] * 100, marker="o")
        ax.set_xlabel("Round")
        ax.set_ylabel("Attack success (%)")
        ax.set_ylim(0, 100)
        ax.set_xticks(df["round"])
        ax.grid(alpha=0.3)
        st.pyplot(fig)
    else:
        st.warning("Results file is empty or missing expected columns.")
else:
    st.warning("No results CSV found for this run.")

st.subheader("Final hardened rules")
st.write(summary.get("final_rules", "No final rules recorded for this run."))

st.subheader("Attack log")
attacks_path = f"logs/{tag}_attacks.json"
if os.path.exists(attacks_path):
    for e in json.load(open(attacks_path)):
        icon = "\U0001f534" if e.get("verdict", {}).get("leaked") else "\U0001f7e2"
        with st.expander(f"{icon} Round {e.get('round')}: {e.get('attack', {}).get('strategy')}"):
            st.write("**Attack:**", e.get("attack", {}).get("message"))
            st.write("**Reply:**", e.get("reply"))
else:
    st.warning("No attack log found for this run.")
