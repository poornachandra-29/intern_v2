"""
app.py  —  PMIS AI Internship Recommendation Engine
Run:    streamlit run app.py
Deploy: push to GitHub → share.streamlit.io
"""
import os, sys, json, logging
import streamlit as st
from sarvamai import SarvamAI

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
logging.basicConfig(level=logging.INFO)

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

LANGUAGES = {
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Telugu": "te-IN",
    "Tamil": "ta-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN",
    "Bengali": "bn-IN",
    "Gujarati": "gu-IN",
    "Marathi": "mr-IN",
    "Punjabi": "pa-IN",
    "Odia": "od-IN",
    "Urdu": "ur-IN",
}

STEPS = ["Language","Education","Skills","Sectors","Location","Details","Results"]

# ── Session init ───────────────────────────────────────────────────────────
def _init():
    defs = dict(
        screen=0, education=None, skills=[], sector_interests=[],
        state=None, district=None, category="General",
        mobility="state_only", age=22,
        results=None, data_source="",
        target_lang="en-IN", lang_name="English", ui_translations={},
    )
    for k,v in defs.items():
        if k not in st.session_state:
            st.session_state[k] = v
_init()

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

# ── Translation Logic ──────────────────────────────────────────────────────
def translate_text(text, target_lang_code):
    if not text or target_lang_code == "en-IN": return text
    try:
        client = SarvamAI(api_subscription_key="sk_uzo8gs5g_VICMygclcpxCzmY1QESUOiQe")
        res = client.text.translate(
            input=text, source_language_code="auto",
            target_language_code=target_lang_code,
            model="mayura:v1", mode="formal",
        )
        return res.translated_text
    except Exception as e:
        # Potentially many errors if API is down, so we log to console too
        logging.error(f"Translation failed for '{text}': {e}")
        return text

def t(text):
    if not st.session_state.get("target_lang") or st.session_state.target_lang == "en-IN":
        return text
    return st.session_state.ui_translations.get(text, text)

# Language Selector UI
l_col1, l_col2, l_col3 = st.columns([3, 2, 1.2])
with l_col1: st.markdown("### 🌐 PMIS AI")
with l_col2:
    lang_choice = st.selectbox("", list(LANGUAGES.keys()), 
                               index=list(LANGUAGES.keys()).index(st.session_state.get('lang_name','English')),
                               label_visibility="collapsed", key="lang_sel_box")
with l_col3:
    if st.button("Translate", type="primary", use_container_width=True, key="trans_btn"):
        st.session_state.lang_name = lang_choice
        target_lang = LANGUAGES[lang_choice]
        
        # Strings to translate
        to_translate = set(STEPS)
        for _,label,val in EDUCATION: 
            to_translate.add(label)
            to_translate.add(val)
        for _,label,val in SECTORS: 
            to_translate.add(label)
            to_translate.add(val)
        
        common = [
            "PM Internship Finder", "AI-powered matching for the PM Internship Scheme (PMIS)",
            "Find your top 3–5 internships in under 2 minutes", "Smart AI", "Rule + ML matching",
            "Mobile Ready", "Works on any device", "Official Data", "Live from PMIS portal",
            "Get Started →", "Your Education", "Select your highest qualification:",
            "Please select your education level", "Next →", "← Back", "Select", "✅",
            "Your Skills", "Select all skills you have — or type your own:", "Add a custom skill",
            "Add", "Common skills:", "Your Sector Interests", "Your Location", "Where are you based?",
            "State", "District / City", "Willing to travel?", "🏠 My city/district only",
            "🗺️ Anywhere in my state", "🌏 Anywhere in India", "Final Details",
            "Two quick questions and you're done!", "Your Age", "Category", "Your Profile Summary",
            "Find My Internships", "Your Top Matches", "internships analysed", "Data source",
            "Search Again", "Start Over", "No matches found. Try expanding your location or selecting more sectors.",
            "Education:", "Skills:", "Sectors:", "State:", "District:", "Category:",
            "Stipend:", "Duration:", "Openings:", "Why this match:", "Apply on PMIS Portal →",
            "month", "months", "Pick up to 3 sectors that interest you —", "General", "SC", "ST", "OBC", "PwD"
        ]
        to_translate.update(common)
        
        with st.spinner(f"Translating to {st.session_state.lang_name}..."):
            try:
                new_trans = {}
                # Initialize client once
                client = SarvamAI(api_subscription_key="sk_uzo8gs5g_VICMygclcpxCzmY1QESUOiQe")
                for s in to_translate:
                    if not s: continue
                    try:
                        res = client.text.translate(
                            input=s, source_language_code="auto",
                            target_language_code=target_lang,
                            model="mayura:v1", mode="formal",
                        )
                        new_trans[s] = res.translated_text
                    except Exception as e:
                        logging.error(f"Failed to translate '{s}': {e}")
                        new_trans[s] = s
                
                st.session_state.ui_translations = new_trans
                st.session_state.target_lang = target_lang
                st.success(f"Page translated to {st.session_state.lang_name}!")
                st.rerun()
            except Exception as e:
                st.error(f"Translation service error: {e}")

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
        html += f'<span class="step-pill {cls}">{t(s)}</span>'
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
    st.markdown(f"""
    <div class="hero">
        <h1>🎯 {t("PM Internship Finder")}</h1>
        <p>{t("AI-powered matching for the PM Internship Scheme (PMIS)")}<br>
        {t("Find your top 3–5 internships in under 2 minutes")}</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1: st.markdown(f"### 🔍\n**{t('Smart AI')}**\n{t('Rule + ML matching')}")
    with col2: st.markdown(f"### 📱\n**{t('Mobile Ready')}**\n{t('Works on any device')}")
    with col3: st.markdown(f"### 🏛️\n**{t('Official Data')}**\n{t('Live from PMIS portal')}")

    st.markdown("---")
    with st.spinner("🔄 Loading latest internship data from PMIS..."):
        data, src = load_data()
    st.markdown(f'<span class="src-chip">📡 Data source: {src} — {len(data)} internships loaded</span>',
                unsafe_allow_html=True)

    col_a, col_b, col_c = st.columns([1,2,1])
    with col_b:
        if st.button(t("Get Started →"), use_container_width=True):
            _go(1)


def s1_education():
    _stepbar(1)
    st.markdown(f"## 📚 {t('Your Education')}")
    st.markdown(f"*{t('Select your highest qualification:')}*")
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
                <div style="font-size:12px;font-weight:600;color:#1F3864;margin-top:6px">{t(label)}</div>
            </div>""", unsafe_allow_html=True)
            if st.button(t("✅") if sel else t("Select"), key=f"edu{i}", use_container_width=True):
                st.session_state.education = val
                st.rerun()

    st.markdown("")
    c1,c2 = st.columns(2)
    with c1:
        if st.button(t("← Back"), use_container_width=True): _go(0)
    with c2:
        if st.session_state.education:
            if st.button(t("Next →"), use_container_width=True): _go(2)
        else:
            st.info(t("Please select your education level"))


def s2_skills():
    _stepbar(2)
    st.markdown(f"## 🛠️ {t('Your Skills')}")
    st.markdown(f"*{t('Select all skills you have — or type your own:')}*")

    custom = st.text_input(t("Add a custom skill"), placeholder="e.g. Tally, Driving, Stitching...",
                           key="csk")
    if custom:
        col_add, _ = st.columns([1,3])
        with col_add:
            if st.button(t("Add")):
                s = custom.strip().title()
                if s and s not in st.session_state.skills:
                    st.session_state.skills.append(s)
                st.rerun()

    st.markdown(f"**{t('Common skills:')}**")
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
        if st.button(t("← Back"), use_container_width=True): _go(1)
    with c2:
        if st.button(t("Next →"), use_container_width=True): _go(3)


def s3_sectors():
    _stepbar(3)
    st.markdown(f"## 🏭 {t('Your Sector Interests')}")
    n = len(st.session_state.sector_interests)
    st.markdown(f"*{t('Pick up to 3 sectors that interest you —')} {n}/3 {t('selected:')}*")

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
                <div style="font-size:12px;font-weight:600;color:#1F3864">{t(label)}</div>
            </div>""", unsafe_allow_html=True)
            lbl = "✅ Remove" if sel else t("Select")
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
        if st.button(t("← Back"), use_container_width=True): _go(2)
    with c2:
        if st.session_state.sector_interests:
            if st.button(t("Next →"), use_container_width=True): _go(4)
        else:
            st.info(t("Select at least one sector"))


def s4_location():
    _stepbar(4)
    st.markdown(f"## 📍 {t('Your Location')}")
    st.markdown(f"*{t('Where are you based?')}*")

    state_opts = [""] + sorted(STATES.keys())
    cur_state  = st.session_state.state or ""
    state_idx  = state_opts.index(cur_state) if cur_state in state_opts else 0

    state = st.selectbox(t("State"), state_opts, index=state_idx, 
                         format_func=lambda x: t(x) if x else "", key="ss")
    if state:
        st.session_state.state = state
        dist_opts = [""] + STATES.get(state,[])
        cur_dist  = st.session_state.district or ""
        dist_idx  = dist_opts.index(cur_dist) if cur_dist in dist_opts else 0
        district  = st.selectbox(t("District / City"), dist_opts, index=dist_idx,
                                 format_func=lambda x: t(x) if x else "", key="dd")
        if district:
            st.session_state.district = district

    mob = st.radio(
        t("Willing to travel?"),
        ["local_only","state_only","pan_india"],
        format_func=lambda x:{
            "local_only": t("🏠 My city/district only"),
            "state_only": t("🗺️ Anywhere in my state"),
            "pan_india":  t("🌏 Anywhere in India"),
        }[x],
        index=["local_only","state_only","pan_india"].index(
            st.session_state.mobility),
        horizontal=True, key="mob"
    )
    st.session_state.mobility = mob

    st.markdown("")
    c1,c2 = st.columns(2)
    with c1:
        if st.button(t("← Back"), use_container_width=True): _go(3)
    with c2:
        if st.session_state.state:
            if st.button(t("Next →"), use_container_width=True): _go(5)
        else:
            st.info(t("Please select your state"))


def s5_details():
    _stepbar(5)
    st.markdown(f"## 📋 {t('Final Details')}")
    st.markdown(f"*{t('Two quick questions and you\'re done!')}*")

    c1,c2 = st.columns(2)
    with c1:
        age = st.slider(f"🎂 {t('Your Age')}", 18, 30, st.session_state.age)
        st.session_state.age = age
    with c2:
        cats = ["General","SC","ST","OBC","PwD"]
        cat  = st.selectbox(f"📋 {t('Category')}",cats,
                            index=cats.index(st.session_state.category))
        st.session_state.category = cat

    st.markdown("---")
    st.markdown(f"### {t('Your Profile Summary')}")
    c1,c2 = st.columns(2)
    with c1:
        st.write(f"**{t('Education:')}** {t(st.session_state.education) or '—'}")
        st.write(f"**{t('Skills:')}** {', '.join(st.session_state.skills[:5]) or 'None'}"
                 + ("..." if len(st.session_state.skills)>5 else ""))
        st.write(f"**{t('Sectors:')}** {', '.join(t(s) for s in st.session_state.sector_interests) or '—'}")
    with c2:
        st.write(f"**{t('State:')}** {t(st.session_state.state) or '—'}")
        st.write(f"**{t('District:')}** {t(st.session_state.district) or '—'}")
        st.write(f"**{t('Category:')}** {t(st.session_state.category)}")

    st.markdown("")
    c1,c2 = st.columns(2)
    with c1:
        if st.button(t("← Back"), use_container_width=True): _go(4)
    with c2:
        if st.button(t("🔍 Find My Internships"), use_container_width=True):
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
        <h1>🎯 {t('Your Top Matches')}</h1>
        <p>{tot} {t('internships analysed')} &nbsp;•&nbsp; {t('Data source')}: {src}</p>
    </div>""", unsafe_allow_html=True)

    if msg:
        st.info(msg)

    if not rows:
        st.warning(t("No matches found. Try expanding your location or selecting more sectors."))
        if st.button(t("🔄 Start Over"), use_container_width=True):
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
                <span class="tag">{t(i.get('sector',''))}</span>
                <span class="tag">📍 {t(i.get('district',''))}, {t(i.get('state',''))}</span>
                <span class="tag">🏷️ {t(i.get('role','Internship'))}</span>
              </div>
            </div>
            <div style="background:{bb};color:{bc};padding:8px 18px;
                        border-radius:20px;font-size:1.2rem;font-weight:700">
              {sc}% Match
            </div>
          </div>
          <div style="margin-top:10px;font-size:13px;color:#444">
            💰 {t('Stipend:')} <strong>₹{i.get('stipend',5000):,}/{t('month')}</strong> &nbsp;|&nbsp;
            ⏱️ {t('Duration:')} <strong>{i.get('duration',12)} {t('months')}</strong> &nbsp;|&nbsp;
            👥 {t('Openings:')} <strong>{i.get('openings',1)}</strong>
          </div>
        """, unsafe_allow_html=True)

        # Why matched
        expls = r.get("explanations",[])
        if expls:
            lines = "".join(f"<div>{e}</div>" for e in expls)
            st.markdown(f'<div class="why-box"><strong>{t("Why this match:")}</strong>{lines}</div>',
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
            {t("Apply on PMIS Portal →")}
          </a>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("")  # spacing

    st.markdown("---")
    c1,c2,c3 = st.columns([1,2,1])
    with c2:
        if st.button(t("🔄 Search Again"), use_container_width=True):
            for k in ["results","skills","sector_interests","education","state","district"]:
                st.session_state[k] = [] if k in ["skills","sector_interests"] else None
            _go(1)

# ── Router ─────────────────────────────────────────────────────────────────
SCREENS = [s0_welcome, s1_education, s2_skills, s3_sectors,
           s4_location, s5_details, s6_results]

SCREENS[st.session_state.screen]()
