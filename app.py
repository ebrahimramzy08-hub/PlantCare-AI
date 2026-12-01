import streamlit as st
from plantcare.engine import diagnose, get_diseases, PLANTS, symptom_catalog

st.set_page_config(page_title="PlantCare AI", page_icon="🌱", layout="wide")

st.markdown("""
<style>
.main {background-color: #f7faf7;}
.hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#123d2b,#28734b); color: white;}
.hero h1 {color:white; margin-bottom:.2rem;}
.small-muted {color:#617267; font-size:.92rem;}
.result-card {padding:1rem; border:1px solid #dce8df; border-radius:14px; background:white;}
</style>
""", unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []

st.markdown('<div class="hero"><h1>🌱 PlantCare AI</h1><div>Rule-Based Plant Disease Diagnosis Expert System</div><p>Identify possible plant diseases from observed symptoms and receive practical guidance.</p></div>', unsafe_allow_html=True)
st.write("")

with st.sidebar:
    st.header("About the system")
    st.write("PlantCare AI uses an expert knowledge base and rule-based inference. It does not analyze photographs.")
    st.info("A result is a possible diagnosis, not a laboratory-confirmed diagnosis.")
    st.markdown("**Inference methods**")
    st.write("- Forward chaining: symptoms → possible disease")
    st.write("- Backward chaining: test a disease hypothesis against symptoms")
    st.divider()
    if st.button("Clear diagnosis history"):
        st.session_state.history = []
        st.rerun()

col1, col2 = st.columns([1, 1.25], gap="large")
with col1:
    st.subheader("1. Plant information")
    plant = st.selectbox("Select crop", options=list(PLANTS.keys()))
    st.caption(PLANTS[plant]["description"])
    st.subheader("2. Observed symptoms")
    symptoms = symptom_catalog(plant)
    selected = st.multiselect(
        "Select all symptoms you can observe",
        options=list(symptoms.keys()),
        format_func=lambda x: symptoms[x],
        help="Choose only symptoms you can actually observe. More specific symptoms improve the rule matching."
    )
    st.subheader("3. Additional information")
    severity = st.select_slider("How severe does the damage look?", options=["Mild", "Moderate", "Severe"], value="Moderate")
    plant_part = st.selectbox("Main affected part", ["Leaves", "Stem", "Roots", "Fruits / tubers", "Whole plant", "Not sure"])
    run = st.button("🔍 Diagnose plant", type="primary", use_container_width=True)

with col2:
    st.subheader("Diagnosis results")
    if run:
        if not selected:
            st.warning("Please select at least one symptom before diagnosis.")
        else:
            results = diagnose(plant, selected)
            st.session_state.history.insert(0, {
                "plant": plant, "symptoms": selected, "top": results[0] if results else None
            })
            if results:
                best = results[0]
                st.success("Analysis completed")
                st.markdown(f"### Possible diagnosis: **{best['name']}**")
                st.metric("Rule match score", f"{best['score']}%")
                st.progress(best["score"] / 100)
                st.write(best["summary"])
                st.markdown("**Why did the system suggest this?**")
                for reason in best["matched"]:
                    st.write(f"- {reason}")
                if best["missing"]:
                    st.markdown("**Other symptoms that may help confirm it:**")
                    for item in best["missing"]:
                        st.write(f"- {item}")
                st.markdown("**Recommended actions**")
                for action in best["actions"]:
                    st.write(f"- {action}")
                if len(results) > 1:
                    with st.expander("View other possible matches"):
                        for item in results[1:]:
                            st.write(f"**{item['name']} — {item['score']}%**")
                            st.write(item["summary"])
                st.caption("The score indicates how strongly the selected symptoms match this rule set. It is not a medically or scientifically calibrated probability.")
            else:
                st.warning("The knowledge base could not find a strong match. Record more symptoms and consult an agricultural specialist.")
    else:
        st.info("Choose a crop and its visible symptoms, then select **Diagnose plant**.")
        st.markdown("""
        **How to use**
        1. Select tomato, potato, or pepper.
        2. Choose the visible symptoms.
        3. Press Diagnose plant.
        4. Review the suggested disease, matched evidence, and actions.
        """)

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Knowledge base coverage")
    st.write(f"**{len(get_diseases())} disease rules** across **{len(PLANTS)} crops**.")
    for crop, data in PLANTS.items():
        st.write(f"- {crop}: {len(data['diseases'])} disease rules")
with right:
    st.subheader("Recent diagnosis history")
    if not st.session_state.history:
        st.caption("No diagnosis has been run in this session.")
    else:
        for item in st.session_state.history[:5]:
            name = item["top"]["name"] if item["top"] else "No strong match"
            st.write(f"- **{item['plant']}** → {name}")

st.divider()
st.caption("Educational prototype. Symptoms can overlap between diseases. Confirm important cases with a qualified agronomist or local agricultural extension service.")
