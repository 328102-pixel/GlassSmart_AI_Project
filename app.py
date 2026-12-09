from pathlib import Path
from io import StringIO
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

st.set_page_config(page_title="GlassSmart AI", page_icon="🪟", layout="wide")
st.title("🪟 GlassSmart AI")
st.write("An AI glass quoting and dispatch prototype. Enter measurements to compare glass options, or describe a customer request to classify it and find a suitable available employee.")
st.info("Classroom prototype. Prices are illustrative sample assumptions—not supplier quotes or guaranteed installation prices. A qualified glass professional must verify measurements, glass code requirements, site conditions, and the final quote.")

DATA_FILE = Path(__file__).parent / "glass_requests.csv"
EXPECTED = {"Quote": 30, "Repair": 30, "Replacement": 30}

@st.cache_data
def load_data(contents):
    data = pd.read_csv(StringIO(contents))
    required = {"request_text", "category"}
    if not required.issubset(data.columns):
        raise ValueError("CSV must contain request_text and category columns.")
    data = data[["request_text", "category"]].copy()
    if data.isna().any().any():
        raise ValueError("The CSV contains missing values.")
    for col in ["request_text", "category"]:
        data[col] = data[col].astype(str).str.strip()
        if (data[col] == "").any():
            raise ValueError("The CSV contains blank values.")
    if len(data) != 90 or data["category"].value_counts().to_dict() != EXPECTED:
        raise ValueError("Expected exactly 90 examples: 30 Quote, 30 Repair, and 30 Replacement.")
    return data

@st.cache_resource
def train_model(contents):
    data = load_data(contents)
    X_train, X_test, y_train, y_test = train_test_split(
        data["request_text"], data["category"], test_size=0.20,
        stratify=data["category"], random_state=42
    )
    model = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("classifier", LogisticRegression(max_iter=1000))
    ])
    model.fit(X_train, y_train)
    score = accuracy_score(y_test, model.predict(X_test))
    return model, score, len(X_test), data["category"].value_counts()

if not DATA_FILE.exists():
    st.error("Could not find glass_requests.csv. Keep it in the same folder as app.py.")
    st.stop()
try:
    csv_contents = DATA_FILE.read_text(encoding="utf-8-sig")
    data = load_data(csv_contents)
    model, accuracy, test_count, counts = train_model(csv_contents)
except Exception as e:
    st.error(f"Dataset problem: {e}")
    st.stop()

st.subheader("Practice data and model check")
m1,m2,m3,m4 = st.columns(4)
m1.metric("Practice requests", len(data))
m2.metric("Test accuracy", f"{accuracy:.1%}")
m3.metric("Test examples", test_count)
m4.metric("Training examples", len(data)-test_count)
cols = st.columns(3)
for col, label in zip(cols, ["Quote","Repair","Replacement"]):
    col.metric(label, int(counts.get(label,0)))
st.caption("Accuracy is measured on held-out fictional examples. It is not confidence in an individual prediction or proof of real-world performance.")

# Sample assumptions, intentionally editable in the source code
BASE_RATE = {"Clear": 12.00, "Tempered": 18.00, "Laminated": 24.00, "Insulated (double-pane)": 28.00}
QUALITY_MULTIPLIER = {"Basic": 0.90, "Standard": 1.00, "Premium": 1.20}
INSTALL_PER_SQFT = 12.00
SERVICE_FEE = 45.00
EDGE_PER_SQFT = 3.00
REMOVAL_PER_SQFT = 6.00

st.divider()
st.header("📐 Glass quote calculator")
st.write("Enter the finished opening dimensions. The calculator converts square inches to square feet and compares sample options.")
with st.form("quote_form"):
    c1,c2,c3 = st.columns(3)
    width = c1.number_input("Width (inches)", min_value=1.0, max_value=300.0, value=36.0, step=1.0)
    height = c2.number_input("Height (inches)", min_value=1.0, max_value=300.0, value=48.0, step=1.0)
    quantity = c3.number_input("Number of panels", min_value=1, max_value=100, value=1, step=1)
    c4,c5,c6 = st.columns(3)
    edgework = c4.checkbox("Include finished/polished edges")
    removal = c5.checkbox("Include old-glass removal allowance")
    install = c6.checkbox("Include installation allowance", value=True)
    submitted = st.form_submit_button("Compare glass options", type="primary", use_container_width=True)

if submitted:
    area_each = width * height / 144
    total_area = area_each * quantity
    st.success(f"Calculated area: {area_each:.2f} sq. ft. per panel • {total_area:.2f} sq. ft. total")
    rows=[]
    for glass, rate in BASE_RATE.items():
        for quality, mult in QUALITY_MULTIPLIER.items():
            material = total_area * rate * mult
            edge_cost = total_area * EDGE_PER_SQFT if edgework else 0
            install_cost = total_area * INSTALL_PER_SQFT if install else 0
            removal_cost = total_area * REMOVAL_PER_SQFT if removal else 0
            total = material + edge_cost + install_cost + removal_cost + SERVICE_FEE
            rows.append({
                "Glass type": glass, "Quality tier": quality,
                "Material": material, "Edges": edge_cost,
                "Installation allowance": install_cost, "Removal allowance": removal_cost,
                "Estimated total": total
            })
    result = pd.DataFrame(rows).sort_values("Estimated total")
    display = result.copy()
    for col in ["Material","Edges","Installation allowance","Removal allowance","Estimated total"]:
        display[col] = display[col].map(lambda x: f"${x:,.2f}")
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.caption("Every amount is a demonstration assumption in USD. The $45 service fee is included in each option. Taxes, permits, specialty hardware, access equipment, disposal, travel, and code-specific upgrades may change the final price.")
    st.write("**Sample rate assumptions (USD per sq. ft. of glass):**", ", ".join(f"{k}: ${v:.2f}" for k,v in BASE_RATE.items()))
    st.write("Quality multipliers:", ", ".join(f"{k}: {v:.2f}×" for k,v in QUALITY_MULTIPLIER.items()))

st.divider()
st.header("🧠 AI receptionist — classify a customer request")
request = st.text_area("What does the customer need?", placeholder="Example: I need a quote for a 36 by 48 inch tempered window.")
employees = [
    {"name":"Alex","skills":["Quote","Repair"]},
    {"name":"Jordan","skills":["Quote","Replacement"]},
    {"name":"Sam","skills":["Repair","Replacement"]},
    {"name":"Taylor","skills":["Quote","Repair","Replacement"]},
]
if "worker_status" not in st.session_state:
    st.session_state.worker_status = {e["name"]:"Available" for e in employees}
if "worker_accept" not in st.session_state:
    st.session_state.worker_accept = {e["name"]:True for e in employees}
if "request_log" not in st.session_state:
    st.session_state.request_log = []

st.subheader("Employee availability board")
st.write("Set each employee's status and whether they are accepting new requests.")
for e in employees:
    a,b,c = st.columns([1,2,1])
    a.write(f"**{e['name']}**")
    st.session_state.worker_status[e["name"]] = b.selectbox(
        f"{e['name']} status", ["Available","At a job site","Traveling","On break"],
        index=["Available","At a job site","Traveling","On break"].index(st.session_state.worker_status[e["name"]]),
        key=f"status_{e['name']}"
    )
    st.session_state.worker_accept[e["name"]] = c.checkbox(
        "Accepting requests", value=st.session_state.worker_accept[e["name"]],
        key=f"accept_{e['name']}"
    )
    st.caption("Skills: " + ", ".join(e["skills"]))

if st.button("Analyze request and find an employee", type="primary", use_container_width=True):
    if not request.strip():
        st.warning("Enter a customer request first.")
    else:
        category = model.predict([request.strip()])[0]
        eligible = [e for e in employees
                    if st.session_state.worker_status[e["name"]] == "Available"
                    and st.session_state.worker_accept[e["name"]]
                    and category in e["skills"]]
        st.write(f"**Predicted request category:** {category}")
        if eligible:
            chosen = eligible[len(st.session_state.request_log) % len(eligible)]
            st.success(f"Suggested employee: {chosen['name']}")
            assigned = chosen["name"]
        else:
            st.warning("No matching employee is currently available and accepting requests.")
            assigned = "No employee available"
        st.session_state.request_log.append({
            "Customer request":request.strip(),
            "Predicted category":category,
            "Suggested employee":assigned
        })

st.subheader("Recent request activity")
if st.session_state.request_log:
    st.dataframe(pd.DataFrame(st.session_state.request_log[::-1]), use_container_width=True, hide_index=True)
else:
    st.caption("No simulated requests yet.")

with st.expander("How it works"):
    st.markdown("1. A small text-classification model predicts Quote, Repair, or Replacement.\\n2. TF-IDF converts text into numeric features.\\n3. Logistic Regression learns from 90 fictional examples.\\n4. Dispatch rules check employee status, call acceptance, and skills.\\n5. The quote calculator uses dimensions and clearly labeled sample price assumptions.")
with st.expander("Important limitations and safety"):
    st.markdown("- This is a classroom prototype, not a production estimating system.\\n- Prices are illustrative and must be replaced with current supplier, labor, and business rates.\\n- Measurements must be verified on site by a qualified professional before ordering.\\n- Glass selection depends on location, building codes, safety glazing requirements, support, and intended use.\\n- The app does not determine structural suitability or provide installation instructions.\\n- It does not place orders, schedule crews, or contact customers.")
st.caption("GlassSmart AI • Classroom prototype • Review every estimate with a qualified glass professional.")
