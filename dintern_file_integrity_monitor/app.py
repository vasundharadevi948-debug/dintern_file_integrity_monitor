from pathlib import Path
import streamlit as st
from integrity_monitor import save_baseline, load_baseline, compare_with_baseline, export_csv, export_text

st.set_page_config(page_title="File Integrity Monitor", page_icon="🔐", layout="wide")
st.title("🔐 File Integrity Monitor")
st.write("Detect added, modified and deleted files by comparing SHA-256 hashes.")
st.info("Use a harmless local test folder. File contents are processed locally by this app.")
default_dir = str((Path(__file__).parent / "test_files").resolve())
directory = st.text_input("Test directory", default_dir)
baseline_path = st.text_input("Baseline JSON path", str((Path(__file__).parent / "baseline.json").resolve()))

c1, c2 = st.columns(2)
with c1:
    if st.button("Create / Update Baseline", type="primary", use_container_width=True):
        try:
            data = save_baseline(directory, baseline_path)
            st.success(f"Baseline saved: {len(data['files'])} file(s).")
            st.caption(data["created_at"])
        except Exception as e:
            st.error(str(e))
with c2:
    if st.button("Compare Against Baseline", use_container_width=True):
        try:
            baseline = load_baseline(baseline_path)
            st.session_state["changes"] = compare_with_baseline(directory, baseline)
            st.session_state["scan_dir"] = directory
        except Exception as e:
            st.error(str(e))

if "changes" in st.session_state:
    changes = st.session_state["changes"]
    st.subheader("Scan results")
    cols = st.columns(3)
    for col, kind in zip(cols, ["ADDED","MODIFIED","DELETED"]):
        col.metric(kind.title(), sum(x["status"] == kind for x in changes))
    if changes:
        st.dataframe(changes, use_container_width=True, hide_index=True)
    else:
        st.success("No changes detected. Files match the baseline.")
    st.download_button("Download CSV report", export_csv(changes),
                       "integrity_report.csv", "text/csv")
    st.download_button("Download TXT report", export_text(changes, st.session_state["scan_dir"]),
                       "integrity_report.txt", "text/plain")

with st.expander("How to test"):
    st.markdown("1. Create a baseline.\n2. Add a file and compare (ADDED).\n"
                "3. Edit `sample.txt` and compare (MODIFIED).\n"
                "4. Delete `delete_me.txt` and compare (DELETED).")
