from pathlib import Path
import os, re, hashlib
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
DATA = ROOT / "data" / "interviews"
EXPECTED = {
    "interview_1_President_and_CEO.txt": "President & CEO",
    "interview_2_Chief_Operating_Officer.txt": "Chief Operating Officer",
    "interview_3_Head_of_Learning.txt": "Head of Learning",
    "interview_4_Head_of_Org_Effectiveness.txt": "Head of Org Effectiveness",
    "interview_5_Project_Manager.txt": "Project Manager",
}
THEMES = {
    "Decision rights & bureaucracy": ["approval", "decision", "escalat", "hierarch", "bureaucr", "sign off", "sign-off", "slow"],
    "Silos & cross-functional delivery": ["silo", "cross-functional", "cross functional", "department", "handoff", "touchpoint", "integrat", "networked"],
    "Grantee experience & mission impact": ["grantee", "community", "grant", "responsive", "proactive", "partnering", "funding"],
    "Role clarity, capability & workload": ["role", "skill", "capabilit", "generalist", "specialist", "workload", "matrix", "supervisor"],
    "Change readiness & communication": ["change", "resistan", "communication", "rumor", "rumour", "engagement", "flavor of the year", "flavour of the year"],
    "Leadership alignment & accountability": ["leadership", "accountab", "executive", "CEO", "ownership", "priority"],
    "Strengths to preserve": ["mission", "values", "passion", "diversity", "peer", "knowledge", "work-life", "legacy"],
}

def safe_name(name):
    name = Path(name).name
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", name).strip(" .")
    if not name.lower().endswith(".txt"):
        name += ".txt"
    return name[:140] or "interview.txt"

def load_interviews():
    DATA.mkdir(parents=True, exist_ok=True)
    docs = []
    for p in sorted(DATA.glob("*.txt")):
        raw = p.read_text(encoding="utf-8", errors="replace")
        docs.append({"file": p.name, "speaker": EXPECTED.get(p.name, p.stem.replace("_", " ")),
                     "text": raw, "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
                     "core": p.name in EXPECTED})
    return docs

def save_interviews(uploaded_files):
    DATA.mkdir(parents=True, exist_ok=True)
    saved, skipped = [], []
    for f in uploaded_files:
        name = safe_name(f.name)
        target = DATA / name
        payload = f.getvalue()
        if target.exists() and target.read_bytes() == payload:
            skipped.append(name)
            continue
        if target.exists():
            stem, suffix = target.stem, target.suffix
            i = 2
            while (DATA / f"{stem}_{i}{suffix}").exists():
                i += 1
            target = DATA / f"{stem}_{i}{suffix}"
        target.write_bytes(payload)
        saved.append(target.name)
    return saved, skipped

def api_client():
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        return None
    try:
        from openai import OpenAI
        return OpenAI(api_key=key)
    except Exception:
        return None

def model_name():
    return os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

def ask_model(system, user, temperature=0.1):
    client = api_client()
    if not client:
        return None, "AI is not connected. Add OPENAI_API_KEY to the local .env file. The evidence browser, matrix and quote audit still work without it."
    try:
        r = client.chat.completions.create(model=model_name(), temperature=temperature,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
        return r.choices[0].message.content, None
    except Exception as e:
        return None, f"AI request failed: {e}"

def evidence_records(docs):
    rows = []
    for d in docs:
        lines = d["text"].splitlines()
        for line_no, line in enumerate(lines, 1):
            s = line.strip()
            if s.startswith("- "):
                statement = s[2:].strip()
                rows.append({"speaker": d["speaker"], "file": d["file"], "line": line_no,
                    "statement": statement, "source_line": s, "verified": s in lines,
                    "sha256": hashlib.sha256(s.encode("utf-8")).hexdigest()})
    return rows

def bullet_records(docs):
    return [{"speaker": r["speaker"], "file": r["file"], "line": r["line"],
             "quote": r["statement"], "verified": r["verified"]} for r in evidence_records(docs)]

def theme_matrix(docs):
    matrix = {}
    for row in evidence_records(docs):
        haystack = row["statement"].lower()
        for theme, terms in THEMES.items():
            if any(term.lower() in haystack for term in terms):
                matrix.setdefault(theme, []).append(row)
    return matrix

def evidence_context(docs):
    return "\n\n".join(f"SOURCE FILE: {d['file']}\nINTERVIEWEE: {d['speaker']}\n---\n{d['text']}" for d in docs)

def retrieve_evidence(question, docs, limit=12):
    terms = set(re.findall(r"[a-zA-Z]{3,}", question.lower()))
    scored = []
    for row in evidence_records(docs):
        words = set(re.findall(r"[a-zA-Z]{3,}", row["statement"].lower()))
        score = len(terms & words)
        if score:
            scored.append((score, row))
    scored.sort(key=lambda x: (-x[0], x[1]["file"], x[1]["line"]))
    return [r for _, r in scored[:limit]]

def header(title, subtitle):
    st.title(title)
    st.markdown(f'<p class="small-muted">{subtitle}</p>', unsafe_allow_html=True)
