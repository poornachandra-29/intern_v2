"""
app.py  —  PMIS AI Internship Recommendation Engine
Run:    streamlit run app.py
Deploy: push to GitHub → share.streamlit.io
"""
import os, sys, json, logging
import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
logging.basicConfig(level=logging.INFO)

# ── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PM Internship Finder | SIH25034",
    page_icon="🎯",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── CSS ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* hide streamlit chrome */
#MainMenu, footer, header {visibility:hidden;}

body, .stApp { background:#f0f4ff; font-family:'Segoe UI',sans-serif; }

/* hero banner */
.hero {
    background: linear-gradient(135deg,#1F3864 0%,#2E75B6 100%);
    color: white; border-radius: 20px;
    padding: 32px 24px; text-align: center; margin-bottom: 28px;
}
.hero h1  { font-size:2rem; margin:0 0 6px; }
.hero p   { font-size:.95rem; opacity:.85; margin:0; }

/* step pills */
.steps {
    display:flex; justify-content:center; gap:6px;
    margin-bottom:20px; flex-wrap:wrap;
}
.step-done    { background:#1F3864; color:white; }
.step-current { background:#2E75B6; color:white; font-weight:700; }
.step-todo    { background:#dde8f8; color:#555; }
.step-pill {
    padding:5px 14px; border-radius:20px;
    font-size:12px; white-space:nowrap;
}

/* result card */
.card {
    background:white; border-radius:16px;
    padding:20px; margin-bottom:18px;
    box-shadow:0 2px 14px rgba(0,0,0,.07);
    border-left:5px solid #2E75B6;
}
.card-header {
    display:flex; justify-content:space-between;
    align-items:flex-start; flex-wrap:wrap; gap:10px;
}
.card-title  { font-size:1.1rem; font-weight:700; color:#1F3864; }
.match-badge {
    background:linear-gradient(135deg,#1F3864,#2E75B6);
    color:white; padding:6px 16px; border-radius:20px;
    font-size:1.1rem; font-weight:700; white-space:nowrap;
}
.tag {
    display:inline-block; background:#e8f4fd; color:#1F3864;
    border-radius:12px; padding:3px 11px; font-size:12px;
    font-weight:600; margin:2px;
}
.why-box {
    background:#f8fbff; border-radius:10px;
    padding:10px 14px; margin-top:10px; font-size:13px;
}
.score-row { margin-top:8px; display:flex; flex-wrap:wrap; gap:8px; }
.score-pill {
    background:#f0f4ff; border:1px solid #c5d8f0;
    border-radius:10px; padding:3px 10px; font-size:12px; color:#1F3864;
}
.apply-btn {
    display:inline-block; margin-top:14px;
    background:linear-gradient(135deg,#1F3864,#2E75B6);
    color:white !important; padding:9px 20px; border-radius:10px;
    text-decoration:none; font-weight:600; font-size:14px;
}

/* source chip */
.src-chip {
    display:inline-block; background:#e2f0d9; color:#375623;
    border-radius:20px; padding:3px 12px; font-size:12px;
    font-weight:600; margin-bottom:16px;
}

/* Streamlit button override */
.stButton>button {
    width:100%; border-radius:12px; font-size:15px;
    font-weight:600; padding:12px;
    background:linear-gradient(135deg,#1F3864,#2E75B6) !important;
    color:white !important; border:none !important;
}
</style>
""", unsafe_allow_html=True)

# ── Constants ──────────────────────────────────────────────────────────────
EDUCATION = [
    ("📚", "10th Class",  "10th"),
    ("🎓", "12th Class",  "12th"),
    ("🔧", "ITI",         "ITI"),
    ("📜", "Diploma",     "Diploma"),
    ("🏆", "Graduate",    "Graduate"),
]

SKILLS = [
    "MS Excel","Tally","MS Office","Data Entry","Accounting",
    "Customer Service","Communication","Sales","Python","SQL",
    "AutoCAD","Mechanical","Electrical","Welding","Hardware",
    "Banking","Finance","Bookkeeping","Inventory","Logistics",
    "Networking","Troubleshooting","Lab Testing","Chemistry",
    "Quality Control","Documentation","Research","Teaching",
]

SECTORS = [
    ("🏦","Banking & Finance",       "Banking & Financial Services"),
    ("💻","IT & Software",           "IT & Software Development"),
    ("🛒","Retail",                  "Retail & Consumer Durables"),
    ("🏥","Healthcare",              "Healthcare"),
    ("🚗","Automotive",              "Automotive"),
    ("🏭","Manufacturing",           "Manufacturing & Industrial"),
    ("💊","Pharmaceuticals",         "Pharmaceuticals"),
    ("📡","Telecom",                 "Telecom"),
    ("🧴","FMCG",                   "FMCG"),
    ("🏗️","Infrastructure",         "Infrastructure & Construction"),
    ("🏨","Travel & Hotels",         "Travel & Hospitality"),
    ("🌾","Agriculture",             "Agriculture"),
    ("⛏️","Metals & Mining",         "Metals & Mining"),
    ("⚡","Oil & Energy",            "Oil, Gas & Energy"),
    ("📊","Consulting",              "Consulting Services"),
]

STATES = {
    "Andhra Pradesh": ["Visakhapatnam","Vijayawada","Guntur","Tirupati","Kurnool","Nellore"],
    "Telangana":      ["Hyderabad","Warangal","Nizamabad","Karimnagar","Khammam"],
    "Tamil Nadu":     ["Chennai","Coimbatore","Madurai","Salem","Tiruchirappalli"],
    "Karnataka":      ["Bengaluru","Mysuru","Hubli","Mangaluru","Belagavi"],
    "Maharashtra":    ["Mumbai","Pune","Nagpur","Nashik","Aurangabad"],
    "Gujarat":        ["Ahmedabad","Surat","Vadodara","Rajkot","Bhavnagar"],
    "Rajasthan":      ["Jaipur","Jodhpur","Udaipur","Kota","Bikaner"],
    "Uttar Pradesh":  ["Lucknow","Kanpur","Agra","Varanasi","Meerut"],
    "West Bengal":    ["Kolkata","Asansol","Siliguri","Durgapur","Howrah"],
    "Delhi":          ["New Delhi","North Delhi","South Delhi","East Delhi"],
    "Madhya Pradesh": ["Bhopal","Indore","Gwalior","Jabalpur","Ujjain"],
    "Punjab":         ["Chandigarh","Ludhiana","Amritsar","Jalandhar"],
    "Haryana":        ["Gurugram","Faridabad","Ambala","Hisar","Rohtak"],
    "Kerala":         ["Thiruvananthapuram","Kochi","Kozhikode","Thrissur"],
    "Bihar":          ["Patna","Gaya","Bhagalpur","Muzaffarpur"],
    "Jharkhand":      ["Ranchi","Jamshedpur","Dhanbad","Bokaro"],
    "Odisha":         ["Bhubaneswar","Cuttack","Rourkela","Berhampur"],
    "Assam":          ["Guwahati","Silchar","Dibrugarh","Jorhat"],
}

STEPS = ["Language","Education","Skills","Sectors","Location","Details","Results"]

# ── Session init ───────────────────────────────────────────────────────────
def _init():
    defs = dict(
        screen=0, education=None, skills=[], sector_interests=[],
        state=None, district=None, category="General",
        mobility="state_only", age=22,
        results=None, data_source="",
    )
    for k,v in defs.items():
        if k not in st.session_state:
            st.session_state[k] = v
_init()

# ── Data loaders (cached) ──────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def load_data():
    try:
        from scraper.pmis_scraper import scrape_pmis
        return scrape_pmis(use_cache=True)
    except Exception:
        p = os.path.join(BASE,"data","internships.json")
        with open(p,encoding="utf-8") as f: d = json.load(f)
        return d, "Sample data"

@st.cache_resource(show_spinner=False)
def load_embeddings(_n):
    try:
        from engine.ml_engine import precompute
        data, _ = load_data()
        cp = os.path.join(BASE,"models","emb.pkl")
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        return precompute(data, cp)
    except Exception:
        return None

# ── Step bar ───────────────────────────────────────────────────────────────
def _stepbar(cur):
    html = '<div class="steps">'
    for i,s in enumerate(STEPS):
        if i < cur:   cls = "step-done"
        elif i == cur: cls = "step-current"
        else:          cls = "step-todo"
        html += f'<span class="step-pill {cls}">{s}</span>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

# ── go helpers ─────────────────────────────────────────────────────────────
def _go(n):
    st.session_state.screen = n
    st.rerun()

# ══════════════════════════════════════════════════════════════════════════
# SCREENS
# ══════════════════════════════════════════════════════════════════════════

def s0_welcome():
    st.markdown("""
    <div class="hero">
        <h1>🎯 PM Internship Finder</h1>
        <p>AI-powered matching for the PM Internship Scheme (PMIS)<br>
        Find your top 3–5 internships in under 2 minutes</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1: st.markdown("### 🔍\n**Smart AI**\nRule + ML matching")
    with col2: st.markdown("### 📱\n**Mobile Ready**\nWorks on any device")
    with col3: st.markdown("### 🏛️\n**Official Data**\nLive from PMIS portal")

    st.markdown("---")
    with st.spinner("🔄 Loading latest internship data from PMIS..."):
        data, src = load_data()
    st.markdown(f'<span class="src-chip">📡 Data source: {src} — {len(data)} internships loaded</span>',
                unsafe_allow_html=True)

    col_a, col_b, col_c = st.columns([1,2,1])
    with col_b:
        if st.button("Get Started →", use_container_width=True):
            _go(1)


def s1_education():
    _stepbar(1)
    st.markdown("## 📚 Your Education")
    st.markdown("*Select your highest qualification:*")
    st.markdown("")

    cols = st.columns(5)
    for i,(icon,label,val) in enumerate(EDUCATION):
        with cols[i]:
            sel = st.session_state.education == val
            bg  = "#e8f4fd" if sel else "white"
            brd = "#1F3864" if sel else "#dde8f8"
            st.markdown(f"""
            <div style="background:{bg};border:2px solid {brd};border-radius:14px;
                        padding:14px 8px;text-align:center;min-height:90px;">
                <div style="font-size:28px">{icon}</div>
                <div style="font-size:12px;font-weight:600;color:#1F3864;margin-top:6px">{label}</div>
            </div>""", unsafe_allow_html=True)
            if st.button("✅" if sel else "Select", key=f"edu{i}", use_container_width=True):
                st.session_state.education = val
                st.rerun()

    st.markdown("")
    c1,c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True): _go(0)
    with c2:
        if st.session_state.education:
            if st.button("Next →", use_container_width=True): _go(2)
        else:
            st.info("Please select your education level")


def s2_skills():
    _stepbar(2)
    st.markdown("## 🛠️ Your Skills")
    st.markdown("*Select all skills you have — or type your own:*")

    custom = st.text_input("Add a custom skill", placeholder="e.g. Tally, Driving, Stitching...",
                           key="csk")
    if custom:
        col_add, _ = st.columns([1,3])
        with col_add:
            if st.button("➕ Add"):
                s = custom.strip().title()
                if s and s not in st.session_state.skills:
                    st.session_state.skills.append(s)
                st.rerun()

    st.markdown("**Common skills:**")
    cols = st.columns(4)
    for i,sk in enumerate(SKILLS):
        with cols[i%4]:
            checked = sk in st.session_state.skills
            if st.checkbox(sk, value=checked, key=f"sk_{sk}"):
                if sk not in st.session_state.skills:
                    st.session_state.skills.append(sk)
            else:
                if sk in st.session_state.skills:
                    st.session_state.skills.remove(sk)

    if st.session_state.skills:
        st.success(f"✅ {len(st.session_state.skills)} selected: {', '.join(st.session_state.skills[:6])}{'...' if len(st.session_state.skills)>6 else ''}")

    st.markdown("")
    c1,c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True): _go(1)
    with c2:
        if st.button("Next →", use_container_width=True): _go(3)


def s3_sectors():
    _stepbar(3)
    st.markdown("## 🏭 Your Sector Interests")
    n = len(st.session_state.sector_interests)
    st.markdown(f"*Pick up to 3 sectors that interest you — {n}/3 selected:*")

    cols = st.columns(3)
    for i,(icon,label,val) in enumerate(SECTORS):
        with cols[i%3]:
            sel = val in st.session_state.sector_interests
            bg  = "#e8f4fd" if sel else "white"
            brd = "#1F3864" if sel else "#dde8f8"
            st.markdown(f"""
            <div style="background:{bg};border:2px solid {brd};border-radius:12px;
                        padding:10px 6px;text-align:center;min-height:72px;margin-bottom:4px;">
                <div style="font-size:22px">{icon}</div>
                <div style="font-size:12px;font-weight:600;color:#1F3864">{label}</div>
            </div>""", unsafe_allow_html=True)
            lbl = "✅ Remove" if sel else "Select"
            if st.button(lbl, key=f"sec{i}", use_container_width=True):
                if sel:
                    st.session_state.sector_interests.remove(val)
                elif n < 3:
                    st.session_state.sector_interests.append(val)
                else:
                    st.warning("Max 3 sectors — remove one first.")
                st.rerun()

    st.markdown("")
    c1,c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True): _go(2)
    with c2:
        if st.session_state.sector_interests:
            if st.button("Next →", use_container_width=True): _go(4)
        else:
            st.info("Select at least one sector")


def s4_location():
    _stepbar(4)
    st.markdown("## 📍 Your Location")
    st.markdown("*Where are you based?*")

    state_opts = [""] + sorted(STATES.keys())
    cur_state  = st.session_state.state or ""
    state_idx  = state_opts.index(cur_state) if cur_state in state_opts else 0

    state = st.selectbox("State", state_opts, index=state_idx, key="ss")
    if state:
        st.session_state.state = state
        dist_opts = [""] + STATES.get(state,[])
        cur_dist  = st.session_state.district or ""
        dist_idx  = dist_opts.index(cur_dist) if cur_dist in dist_opts else 0
        district  = st.selectbox("District / City", dist_opts, index=dist_idx, key="dd")
        if district:
            st.session_state.district = district

    mob = st.radio(
        "Willing to travel?",
        ["local_only","state_only","pan_india"],
        format_func=lambda x:{
            "local_only":"🏠 My city/district only",
            "state_only":"🗺️ Anywhere in my state",
            "pan_india": "🌏 Anywhere in India",
        }[x],
        index=["local_only","state_only","pan_india"].index(
            st.session_state.mobility),
        horizontal=True, key="mob"
    )
    st.session_state.mobility = mob

    st.markdown("")
    c1,c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True): _go(3)
    with c2:
        if st.session_state.state:
            if st.button("Next →", use_container_width=True): _go(5)
        else:
            st.info("Please select your state")


def s5_details():
    _stepbar(5)
    st.markdown("## 📋 Final Details")
    st.markdown("*Two quick questions and you're done!*")

    c1,c2 = st.columns(2)
    with c1:
        age = st.slider("🎂 Your Age", 18, 30, st.session_state.age)
        st.session_state.age = age
    with c2:
        cats = ["General","SC","ST","OBC","PwD"]
        cat  = st.selectbox("📋 Category",cats,
                            index=cats.index(st.session_state.category))
        st.session_state.category = cat

    st.markdown("---")
    st.markdown("### Your Profile Summary")
    c1,c2 = st.columns(2)
    with c1:
        st.write(f"**Education:** {st.session_state.education or '—'}")
        st.write(f"**Skills:** {', '.join(st.session_state.skills[:5]) or 'None'}"
                 + ("..." if len(st.session_state.skills)>5 else ""))
        st.write(f"**Sectors:** {', '.join(st.session_state.sector_interests) or '—'}")
    with c2:
        st.write(f"**State:** {st.session_state.state or '—'}")
        st.write(f"**District:** {st.session_state.district or '—'}")
        st.write(f"**Category:** {st.session_state.category}")

    st.markdown("")
    c1,c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True): _go(4)
    with c2:
        if st.button("🔍 Find My Internships", use_container_width=True):
            _run()


def _run():
    with st.spinner("🤖 AI engine is matching your profile..."):
        data, src = load_data()
        embs      = load_embeddings(len(data))
        candidate = {
            "education":        st.session_state.education or "Graduate",
            "skills":           st.session_state.skills,
            "sector_interests": st.session_state.sector_interests,
            "state":            st.session_state.state or "",
            "district":         st.session_state.district or "",
            "category":         st.session_state.category,
            "mobility":         st.session_state.mobility,
            "age":              st.session_state.age,
        }
        try:
            from engine.recommender import recommend
            res = recommend(candidate, data, embs)
            res["data_source"] = src
        except Exception as e:
            res = {"results":[], "message":str(e), "data_source":src, "total_filtered":0}
    st.session_state.results     = res
    st.session_state.data_source = src
    _go(6)


def s6_results():
    _stepbar(6)
    res  = st.session_state.results or {}
    rows = res.get("results",[])
    msg  = res.get("message","")
    src  = res.get("data_source","")
    tot  = res.get("total_filtered",0)

    st.markdown(f"""
    <div class="hero">
        <h1>🎯 Your Top Matches</h1>
        <p>{tot} internships analysed &nbsp;•&nbsp; Data: {src}</p>
    </div>""", unsafe_allow_html=True)

    if msg:
        st.info(msg)

    if not rows:
        st.warning("No matches found. Try expanding your location or selecting more sectors.")
        if st.button("🔄 Start Over", use_container_width=True):
            for k in ["results","skills","sector_interests","education","state","district"]:
                st.session_state[k] = [] if k in ["skills","sector_interests"] else None
            _go(1)
        return

    for rank, r in enumerate(rows, 1):
        i  = r["internship"]
        sc = r["total_score"]

        # Badge colour
        if sc >= 80:   bc,bb = "#155724","#d4edda"
        elif sc >= 55: bc,bb = "#856404","#fff3cd"
        else:          bc,bb = "#666","#f0f0f0"

        # Card HTML
        st.markdown(f"""
        <div class="card">
          <div class="card-header">
            <div>
              <span style="font-size:22px">{i.get('logo','🏢')}</span>
              <span class="card-title"> &nbsp;{i.get('company')}</span>
              <div style="margin-top:6px">
                <span class="tag">{i.get('sector','')}</span>
                <span class="tag">📍 {i.get('district','')}, {i.get('state','')}</span>
                <span class="tag">🏷️ {i.get('role','Internship')}</span>
              </div>
            </div>
            <div style="background:{bb};color:{bc};padding:8px 18px;
                        border-radius:20px;font-size:1.2rem;font-weight:700">
              {sc}% Match
            </div>
          </div>
          <div style="margin-top:10px;font-size:13px;color:#444">
            💰 Stipend: <strong>₹{i.get('stipend',5000):,}/month</strong> &nbsp;|&nbsp;
            ⏱️ Duration: <strong>{i.get('duration',12)} months</strong> &nbsp;|&nbsp;
            👥 Openings: <strong>{i.get('openings',1)}</strong>
          </div>
        """, unsafe_allow_html=True)

        # Why matched
        expls = r.get("explanations",[])
        if expls:
            lines = "".join(f"<div>{e}</div>" for e in expls)
            st.markdown(f'<div class="why-box"><strong>Why this match:</strong>{lines}</div>',
                        unsafe_allow_html=True)

        # Score breakdown
        st.markdown(f"""
          <div class="score-row">
            <span class="score-pill">🎯 Sector: {r.get('sector_pts',0)} pts</span>
            <span class="score-pill">📍 Location: {r.get('location_pts',0)} pts</span>
            <span class="score-pill">🧠 Skills (ML): {r.get('skill_pts',0)} pts</span>
            <span class="score-pill">⭐ Diversity: {r.get('diversity_pts',0)} pts</span>
            <span class="score-pill">📊 Total: {sc} / 100</span>
          </div>
          <a class="apply-btn" href="https://pminternship.mca.gov.in" target="_blank">
            Apply on PMIS Portal →
          </a>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("")  # spacing

    st.markdown("---")
    c1,c2,c3 = st.columns([1,2,1])
    with c2:
        if st.button("🔄 Search Again", use_container_width=True):
            for k in ["results","skills","sector_interests","education","state","district"]:
                st.session_state[k] = [] if k in ["skills","sector_interests"] else None
            _go(1)

# ── Router ─────────────────────────────────────────────────────────────────
SCREENS = [s0_welcome, s1_education, s2_skills, s3_sectors,
           s4_location, s5_details, s6_results]

SCREENS[st.session_state.screen]()
