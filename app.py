import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="HR SmartFlow", layout="wide")

# ===============================
# Hospital Settings
# ===============================

HOSPITAL_SETTINGS = {
    "hospital_name": "Demo Hospital",
    "ed_capacity": 20,
    "overload_threshold": 0.90,
    "severe_overload_threshold": 1.20
}

# ===============================
# Functions
# ===============================

def validate_inputs(temp, hr, sbp, rr, spo2):
    errors = []

    if temp < 30 or temp > 45:
        errors.append("Invalid temperature value")
    if hr < 30 or hr > 220:
        errors.append("Invalid heart rate value")
    if sbp < 50 or sbp > 250:
        errors.append("Invalid systolic blood pressure value")
    if rr < 5 or rr > 60:
        errors.append("Invalid respiratory rate value")
    if spo2 < 0 or spo2 > 100:
        errors.append("Invalid oxygen saturation value")

    return errors


def get_overload_mode(current_patients):
    ed_capacity = HOSPITAL_SETTINGS["ed_capacity"]
    occupancy = current_patients / ed_capacity

    if occupancy >= HOSPITAL_SETTINGS["severe_overload_threshold"]:
        mode = "Severe Overload Mode"
        high_threshold = 4
        medium_threshold = 2
    elif occupancy >= HOSPITAL_SETTINGS["overload_threshold"]:
        mode = "Overload Mode"
        high_threshold = 5
        medium_threshold = 3
    else:
        mode = "Normal Mode"
        high_threshold = 7
        medium_threshold = 5

    return mode, occupancy, high_threshold, medium_threshold


def classify_patient(temp, hr, sbp, rr, spo2, consciousness, oxygen_support, current_patients):
    errors = validate_inputs(temp, hr, sbp, rr, spo2)

    if errors:
        return "Invalid Input", 0, errors, "N/A", "N/A", 9

    score = 0
    reasons = []

    # Respiratory Rate - NEWS2-based
    if rr <= 8:
        score += 3
        reasons.append("Very low respiratory rate")
    elif 9 <= rr <= 11:
        score += 1
        reasons.append("Low respiratory rate")
    elif 21 <= rr <= 24:
        score += 2
        reasons.append("Elevated respiratory rate")
    elif rr >= 25:
        score += 3
        reasons.append("Very high respiratory rate")

    # Oxygen Saturation
    if spo2 <= 91:
        score += 3
        reasons.append("Low oxygen saturation")
    elif 92 <= spo2 <= 93:
        score += 2
        reasons.append("Reduced oxygen saturation")
    elif 94 <= spo2 <= 95:
        score += 1
        reasons.append("Borderline oxygen saturation")

    # Oxygen Support
    if oxygen_support:
        score += 2
        reasons.append("Patient is on oxygen support")

    # Blood Pressure
    if sbp <= 90:
        score += 3
        reasons.append("Very low blood pressure")
    elif 91 <= sbp <= 100:
        score += 2
        reasons.append("Low blood pressure")
    elif 101 <= sbp <= 110:
        score += 1
        reasons.append("Borderline low blood pressure")
    elif sbp >= 220:
        score += 3
        reasons.append("Very high blood pressure")

    # Heart Rate
    if hr <= 40:
        score += 3
        reasons.append("Very low heart rate")
    elif 41 <= hr <= 50:
        score += 1
        reasons.append("Low heart rate")
    elif 91 <= hr <= 110:
        score += 1
        reasons.append("Elevated heart rate")
    elif 111 <= hr <= 130:
        score += 2
        reasons.append("High heart rate")
    elif hr >= 131:
        score += 3
        reasons.append("Very high heart rate")

    # Consciousness
    if consciousness != "Alert":
        score += 3
        reasons.append("Altered consciousness")

    # Temperature
    if temp <= 35:
        score += 3
        reasons.append("Low temperature")
    elif 35.1 <= temp <= 36:
        score += 1
        reasons.append("Slightly low temperature")
    elif 38.1 <= temp <= 39:
        score += 1
        reasons.append("High temperature")
    elif temp >= 39.1:
        score += 2
        reasons.append("Very high temperature")

    mode, occupancy, high_threshold, medium_threshold = get_overload_mode(current_patients)

    if score >= high_threshold:
        priority = "🔴 Priority 1 - Immediate"
        sort_order = 1
    elif score >= medium_threshold:
        priority = "🟠 Priority 2 - Urgent"
        sort_order = 2
    else:
        priority = "🟢 Priority 3 - Stable"
        sort_order = 3

    reasons.append(mode)

    return priority, score, reasons, mode, round(occupancy * 100, 1), sort_order


def load_case(case_type):
    if case_type == "normal":
        return {
            "patient_id": "P-001",
            "temp": 37.0,
            "hr": 80,
            "sbp": 120,
            "rr": 18,
            "spo2": 98,
            "consciousness": "Alert",
            "oxygen_support": False
        }

    if case_type == "urgent":
        return {
            "patient_id": "P-002",
            "temp": 38.5,
            "hr": 115,
            "sbp": 100,
            "rr": 24,
            "spo2": 93,
            "consciousness": "Alert",
            "oxygen_support": False
        }

    if case_type == "critical":
        return {
            "patient_id": "P-003",
            "temp": 39.2,
            "hr": 135,
            "sbp": 85,
            "rr": 32,
            "spo2": 88,
            "consciousness": "Alert",
            "oxygen_support": True
        }


# ===============================
# Session State
# ===============================

if "queue" not in st.session_state:
    st.session_state.queue = []

if "case" not in st.session_state:
    st.session_state.case = load_case("normal")


# ===============================
# UI
# ===============================

st.title("HR SmartFlow")
st.caption("Smart Adaptive Emergency Triage and Patient Flow Prototype")

st.info(
    "This is a prototype clinical decision-support system. "
    "It recommends triage priority, while the final decision remains with healthcare professionals."
)

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.metric("Hospital", HOSPITAL_SETTINGS["hospital_name"])

with col_b:
    st.metric("ED Capacity", HOSPITAL_SETTINGS["ed_capacity"])

with col_c:
    st.metric("Current Queue", len(st.session_state.queue))


st.divider()

st.subheader("Demo Cases")

case_col1, case_col2, case_col3 = st.columns(3)

with case_col1:
    if st.button("Load Normal Case"):
        st.session_state.case = load_case("normal")

with case_col2:
    if st.button("Load Urgent Case"):
        st.session_state.case = load_case("urgent")

with case_col3:
    if st.button("Load Critical Case"):
        st.session_state.case = load_case("critical")


st.divider()

st.subheader("Patient Triage Form")

case = st.session_state.case

col1, col2 = st.columns(2)

with col1:
    patient_id = st.text_input("Patient ID", value=case["patient_id"])
    temp = st.number_input("Temperature (°C)", min_value=30.0, max_value=45.0, value=float(case["temp"]))
    hr = st.number_input("Heart Rate (bpm)", min_value=30, max_value=220, value=int(case["hr"]))
    sbp = st.number_input("Systolic Blood Pressure (mmHg)", min_value=50, max_value=250, value=int(case["sbp"]))

with col2:
    rr = st.number_input("Respiratory Rate", min_value=5, max_value=60, value=int(case["rr"]))
    spo2 = st.number_input("Oxygen Saturation (%)", min_value=0, max_value=100, value=int(case["spo2"]))
    consciousness = st.selectbox(
        "Consciousness Level",
        ["Alert", "Voice", "Pain", "Unresponsive"],
        index=["Alert", "Voice", "Pain", "Unresponsive"].index(case["consciousness"])
    )
    oxygen_support = st.checkbox("Oxygen Support", value=case["oxygen_support"])


current_patients = len(st.session_state.queue) + 1

priority, score, reasons, mode, occupancy, sort_order = classify_patient(
    temp=temp,
    hr=hr,
    sbp=sbp,
    rr=rr,
    spo2=spo2,
    consciousness=consciousness,
    oxygen_support=oxygen_support,
    current_patients=current_patients
)

st.divider()

st.subheader("Triage Result")

result_col1, result_col2, result_col3 = st.columns(3)

with result_col1:
    st.metric("Priority", priority)

with result_col2:
    st.metric("Score", score)

with result_col3:
    st.metric("ED Occupancy", f"{occupancy}%")


if mode == "Severe Overload Mode":
    st.error(f"Mode: {mode}")
elif mode == "Overload Mode":
    st.warning(f"Mode: {mode}")
else:
    st.success(f"Mode: {mode}")

st.write("Reasons:")
for reason in reasons:
    st.write(f"- {reason}")


if st.button("Add Patient to Queue"):
    new_patient = {
        "Patient ID": patient_id,
        "Priority": priority,
        "Score": score,
        "Mode": mode,
        "Occupancy": f"{occupancy}%",
        "Reasons": ", ".join(reasons),
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Sort Order": sort_order
    }

    st.session_state.queue.append(new_patient)
    st.success("Patient added to queue.")


st.divider()

st.subheader("Patient Queue")

if st.session_state.queue:
    queue_df = pd.DataFrame(st.session_state.queue)
    queue_df = queue_df.sort_values(by=["Sort Order", "Score"], ascending=[True, False])
    display_df = queue_df.drop(columns=["Sort Order"])

    st.dataframe(display_df, use_container_width=True)

    if st.button("Clear Queue"):
        st.session_state.queue = []
        st.warning("Queue cleared.")
else:
    st.write("No patients in the queue yet.")
