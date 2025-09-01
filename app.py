
import streamlit as st
import pandas as pd
import datetime as dt

st.set_page_config(page_title="Walk & Calorie Tracker", page_icon="🏃", layout="centered")

# --- Helpers ---
MET_MAP = {
    "Easy (4.0 km/h)": 3.0,
    "Brisk (5.5–6.0 km/h)": 3.8,
    "Very brisk (6.5+ km/h)": 4.3,
}

def walk_kcal(minutes: float, weight_kg: float, met: float) -> float:
    # ACSM formula: kcal = MET * 3.5 * weight(kg) / 200 * minutes
    return max(0.0, met * 3.5 * weight_kg / 200.0 * minutes)

# --- State init ---
if "log" not in st.session_state:
    st.session_state.log = pd.DataFrame(columns=[
        "date", "minutes", "pace", "MET", "cal_burned", "calories_consumed",
        "net_calories", "weight_change_kg", "est_weight_kg_after"
    ])

if "current_weight" not in st.session_state:
    st.session_state.current_weight = 90.0  # default starting weight

# --- UI ---
st.title("🏃 Walk & Calorie Tracker")
st.caption("Enter today's walk time and calories eaten. The app estimates calories burned and day-to-day weight change (simple model).")

with st.sidebar:
    st.header("⚙️ Settings")
    start_weight = st.number_input("Starting weight (kg)", 30.0, 300.0, value=st.session_state.current_weight, step=0.5)
    kcal_per_kg = st.number_input("kcal per kg fat", 7000, 9000, value=7700, step=100)
    pace = st.selectbox("Walking pace", list(MET_MAP.keys()), index=1)
    met = MET_MAP[pace]
    custom = st.checkbox("Use custom MET")
    if custom:
        met = st.slider("Custom MET", 1.5, 8.0, value=met, step=0.1)
    st.write("ℹ️ Rough guide: Easy≈3.0, Brisk≈3.8, Very Brisk≈4.3")

    if st.button("Reset weight to starting value"):
        st.session_state.current_weight = float(start_weight)
        st.success(f"Weight reset to {start_weight:.1f} kg")

    if st.button("Clear history"):
        st.session_state.log = st.session_state.log.iloc[0:0]
        st.success("History cleared.")

    st.markdown("---")
    st.caption("💾 You can **Download CSV** below and later **Upload** to restore history.")

st.subheader("📝 Add today's entry")

c1, c2 = st.columns(2)
with c1:
    date = st.date_input("Date", dt.date.today())
    minutes = st.number_input("Walking time (minutes)", min_value=0, max_value=1440, value=30, step=5)
with c2:
    calories_consumed = st.number_input("Calories consumed today", min_value=0, max_value=20000, value=2000, step=50)

# Calculate live preview (not yet applied)
preview_burned = walk_kcal(minutes, st.session_state.current_weight, met)
preview_net = float(calories_consumed - preview_burned)
preview_delta_kg = - preview_net / float(kcal_per_kg)
preview_weight_after = st.session_state.current_weight + preview_delta_kg

st.markdown("### 📊 Preview (before saving)")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Calories burned", f"{preview_burned:.0f} kcal")
net_label = "Net calories (consumed − burned)"
m2.metric(net_label, f"{preview_net:.0f} kcal")
m3.metric("Est. weight change", f"{preview_delta_kg:.3f} kg")
m4.metric("Est. weight after", f"{preview_weight_after:.2f} kg")

if st.button("➕ Add entry / Save today"):
    burned = preview_burned
    net = preview_net
    delta = preview_delta_kg
    new_w = st.session_state.current_weight + delta

    row = {
        "date": pd.to_datetime(date),
        "minutes": int(minutes),
        "pace": pace,
        "MET": float(met),
        "cal_burned": float(burned),
        "calories_consumed": int(calories_consumed),
        "net_calories": float(net),
        "weight_change_kg": float(delta),
        "est_weight_kg_after": float(new_w),
    }
    st.session_state.log = pd.concat([st.session_state.log, pd.DataFrame([row])], ignore_index=True)
    st.session_state.current_weight = float(new_w)
    st.success(f"Saved! Estimated weight is now {new_w:.2f} kg")

# --- History & charts ---
if not st.session_state.log.empty:
    log = st.session_state.log.copy().sort_values("date")
    st.subheader("📈 Progress")
    st.line_chart(log.set_index("date")["est_weight_kg_after"], height=220)
    st.dataframe(log, use_container_width=True)

    csv_bytes = log.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download history (CSV)", data=csv_bytes, file_name="walk_tracker_history.csv", mime="text/csv")

    uploaded = st.file_uploader("Upload history CSV to restore/merge", type=["csv"])
    if uploaded is not None:
        try:
            new_log = pd.read_csv(uploaded, parse_dates=["date"])
            required_cols = {"date", "minutes", "pace", "MET", "cal_burned", "calories_consumed", "net_calories", "weight_change_kg", "est_weight_kg_after"}
            if not required_cols.issubset(set(new_log.columns)):
                st.error("CSV missing required columns. Please upload a file previously downloaded from this app.")
            else:
                merged = pd.concat([st.session_state.log, new_log], ignore_index=True)
                merged = merged.drop_duplicates(subset=["date"], keep="last").sort_values("date")
                st.session_state.log = merged.reset_index(drop=True)
                st.session_state.current_weight = float(merged.iloc[-1]["est_weight_kg_after"])
                st.success("History restored/merged!")
        except Exception as e:
            st.error(f"Could not read CSV: {e}")

st.markdown("---")
st.caption("⚠️ This is a **simple** estimator using only intake minus walking calories. "
           "It does **not** include your normal daily energy expenditure or metabolic adaptations. "
           "For more accuracy, track total intake vs. estimated TDEE.")
