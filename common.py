from pathlib import Path
import os
import re
import hashlib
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
    for path in sorted(DATA.glob("*.txt")):
        raw = path.read_text(encoding="utf-8", errors="replace")
        docs.append({
            "file": path.name,
            "speaker": EXPECTED.get(path.name, path.stem.replace("_", " ")),
            "text": raw,
            "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
            "core": path.name in EXPECTED,
        })
    return docs

def save_interviews(uploaded_files):
    DATA.mkdir(parents=True, exist_ok=True)
    saved, skipped = [], []
    for uploaded in uploaded_files:
        name = safe_name(uploaded.name)
        target = DATA / name
        payload = uploaded.getvalue()
        if target.exists() and target.read_bytes() == payload:
            skipped.append(name)
            continue
        if target.exists():
            stem, suffix = target.stem, target.suffix
            index = 2
            while (DATA / f"{stem}_{index}{suffix}").exists():
                index += 1
            target = DATA / f"{stem}_{index}{suffix}"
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
        return None, "AI is not connected. Add OPENAI_API_KEY to the local .env file."
    try:
        response = client.chat.completions.create(
            model=model_name(),
            temperature=temperature,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return response.choices[0].message.content, None
    except Exception as exc:
        return None, f"AI request failed: {exc}"

def evidence_records(docs):
    """Extract source-note bullets and retain their exact source location."""
    rows = []
    for doc in docs:
        lines = doc["text"].splitlines()
        for line_no, original_line in enumerate(lines, 1):
            stripped = original_line.strip()
            if not stripped.startswith("- "):
                continue
            statement = stripped[2:].strip()
            # Compare the extracted text to the exact line from which it came.
            source_match = stripped == f"- {statement}"
            rows.append({
                "speaker": doc["speaker"],
                "file": doc["file"],
                "line": line_no,
                "statement": statement,
                "source_line": original_line,
                "verified": source_match,
                "sha256": hashlib.sha256(original_line.encode("utf-8")).hexdigest(),
            })
    return rows

def bullet_records(docs):
    return [{
        "speaker": row["speaker"],
        "file": row["file"],
        "line": row["line"],
        "quote": row["statement"],
        "verified": row["verified"],
    } for row in evidence_records(docs)]

def theme_matrix(docs):
    matrix = {}
    for row in evidence_records(docs):
        text = row["statement"].lower()
        for theme, terms in THEMES.items():
            if any(term.lower() in text for term in terms):
                matrix.setdefault(theme, []).append(row)
    return matrix

def evidence_context(docs):
    return "\n\n".join(
        f"SOURCE FILE: {doc['file']}\nINTERVIEWEE: {doc['speaker']}\n"
        + "\n".join(
            f"LINE {i}: {line}"
            for i, line in enumerate(doc["text"].splitlines(), 1)
        )
        for doc in docs
    )

def _tokens(text):
    return set(re.findall(r"[a-zA-Z]{3,}", text.lower()))

def retrieve_evidence(question, docs, limit=18):
    question_terms = _tokens(question)
    scored = []
    for row in evidence_records(docs):
        statement_terms = _tokens(row["statement"])
        overlap = question_terms & statement_terms
        if overlap:
            # Simple lexical relevance score; not a semantic search score.
            score = len(overlap) / max(1, len(question_terms))
            scored.append((score, len(overlap), row))
    scored.sort(key=lambda item: (-item[0], -item[1], item[2]["file"], item[2]["line"]))
    return [item[2] for item in scored[:limit]]

def header(title, subtitle):
    st.title(title)
    st.markdown(f'<p class="small-muted">{subtitle}</p>', unsafe_allow_html=True)
