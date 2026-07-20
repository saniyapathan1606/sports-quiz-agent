"""
RAG Sports Quiz Generator
A premium, modern Streamlit dashboard UI for an existing RAG-based
sports quiz generation backend (ChromaDB + DuckDuckGo + Ollama).

Single-file app.py — UI/UX layer only. Backend logic lives in src/generator.py.
"""

import time
import random
import traceback

import streamlit as st

# ---------------------------------------------------------------------------
# Backend import (already implemented elsewhere in the project)
# ---------------------------------------------------------------------------
try:
    from src.generator import generate_quiz
    BACKEND_AVAILABLE = True
    BACKEND_IMPORT_ERROR = None
except Exception as _e:  # pragma: no cover
    BACKEND_AVAILABLE = False
    BACKEND_IMPORT_ERROR = str(_e)

    def generate_quiz(sport, difficulty, num_questions):  # type: ignore
        raise RuntimeError(
            "Backend module 'src.generator' could not be imported: "
            f"{BACKEND_IMPORT_ERROR}"
        )


# ---------------------------------------------------------------------------
# Page config — must be first Streamlit call
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="RAG Sports Quiz Generator",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded",
)

SPORT_ICONS = {
    "Cricket": "🏏",
    "Football": "⚽",
    "Basketball": "🏀",
    "Tennis": "🎾",
}

DIFFICULTY_COLORS = {
    "Easy": "#22c55e",
    "Medium": "#f59e0b",
    "Hard": "#ef4444",
}


# ---------------------------------------------------------------------------
# CSS — dark theme, glassmorphism, animated gradient background, glow, etc.
# ---------------------------------------------------------------------------
def inject_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', 'Poppins', sans-serif;
        }

        /* ---------------- Animated gradient background ---------------- */
        .stApp {
            background: linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #1a1a3f, #0f172a);
            background-size: 400% 400%;
            animation: gradientShift 18s ease infinite;
        }

        @keyframes gradientShift {
            0%   { background-position: 0% 50%; }
            50%  { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        /* Floating orbs for extra depth */
        .stApp::before {
            content: "";
            position: fixed;
            top: -10%;
            left: -10%;
            width: 40%;
            height: 40%;
            background: radial-gradient(circle, rgba(139,92,246,0.25), transparent 70%);
            filter: blur(60px);
            animation: floatOrb1 14s ease-in-out infinite;
            z-index: 0;
            pointer-events: none;
        }
        .stApp::after {
            content: "";
            position: fixed;
            bottom: -10%;
            right: -10%;
            width: 45%;
            height: 45%;
            background: radial-gradient(circle, rgba(34,211,238,0.2), transparent 70%);
            filter: blur(70px);
            animation: floatOrb2 16s ease-in-out infinite;
            z-index: 0;
            pointer-events: none;
        }

        @keyframes floatOrb1 {
            0%, 100% { transform: translate(0, 0) scale(1); }
            50% { transform: translate(60px, 40px) scale(1.15); }
        }
        @keyframes floatOrb2 {
            0%, 100% { transform: translate(0, 0) scale(1); }
            50% { transform: translate(-50px, -30px) scale(1.1); }
        }

        /* ---------------- Hide default chrome ---------------- */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {background: transparent !important;}

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1150px;
            position: relative;
            z-index: 1;
        }

        /* ---------------- Animated glowing title ---------------- */
        .glow-title {
            font-family: 'Poppins', sans-serif;
            font-weight: 800;
            font-size: 3.2rem;
            text-align: center;
            background: linear-gradient(90deg, #8b5cf6, #22d3ee, #ec4899, #8b5cf6);
            background-size: 300% auto;
            -webkit-background-clip: text;
            background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: shine 6s linear infinite, glowPulse 3s ease-in-out infinite;
            margin-bottom: 0.2rem;
            letter-spacing: 0.5px;
        }

        @keyframes shine {
            to { background-position: 300% center; }
        }
        @keyframes glowPulse {
            0%, 100% { filter: drop-shadow(0 0 12px rgba(139,92,246,0.5)); }
            50% { filter: drop-shadow(0 0 26px rgba(34,211,238,0.65)); }
        }

        .subtitle {
            text-align: center;
            color: #a1a1c2;
            font-size: 1.05rem;
            font-weight: 400;
            margin-bottom: 0.6rem;
        }

        .badge-row {
            display: flex;
            justify-content: center;
            gap: 10px;
            flex-wrap: wrap;
            margin-bottom: 2.2rem;
        }
        .tech-badge {
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(255,255,255,0.12);
            backdrop-filter: blur(10px);
            padding: 6px 16px;
            border-radius: 999px;
            font-size: 0.82rem;
            color: #e2e2f5;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        .tech-badge:hover {
            transform: translateY(-3px);
            border-color: rgba(139,92,246,0.6);
            box-shadow: 0 6px 20px rgba(139,92,246,0.25);
        }

        /* ---------------- Fade in animation ---------------- */
        .fade-in {
            animation: fadeIn 0.7s ease-in-out;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(14px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* ---------------- Glass cards (bordered containers) ---------------- */
        div[data-testid="stVerticalBlockBorderWrapper"] > div {
            background: rgba(255,255,255,0.055) !important;
            border: 1px solid rgba(255,255,255,0.12) !important;
            border-radius: 20px !important;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            box-shadow: 0 8px 32px rgba(0,0,0,0.35);
            padding: 0.4rem 0.4rem;
            transition: box-shadow 0.35s ease, transform 0.35s ease, border-color 0.35s ease;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] > div:hover {
            box-shadow: 0 12px 44px rgba(139,92,246,0.28);
            border-color: rgba(139,92,246,0.45) !important;
        }

        /* ---------------- Sidebar ---------------- */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #12102a 0%, #1c1840 100%);
            border-right: 1px solid rgba(255,255,255,0.08);
        }
        section[data-testid="stSidebar"] .block-container {
            padding-top: 2rem;
        }
        .sidebar-title {
            font-family: 'Poppins', sans-serif;
            font-weight: 700;
            font-size: 1.35rem;
            color: #fff;
            margin-bottom: 0.1rem;
        }
        .sidebar-sub {
            color: #9d9ac2;
            font-size: 0.85rem;
            margin-bottom: 1.4rem;
        }

        /* ---------------- Buttons ---------------- */
        div.stButton > button, div.stDownloadButton > button {
            background: linear-gradient(135deg, #8b5cf6, #6366f1);
            color: #fff !important;
            border: none;
            border-radius: 14px;
            padding: 0.65rem 1.4rem;
            font-weight: 600;
            font-size: 0.95rem;
            letter-spacing: 0.2px;
            box-shadow: 0 6px 20px rgba(99,102,241,0.4);
            transition: all 0.25s ease;
            width: 100%;
        }
        div.stButton > button:hover {
            transform: translateY(-3px) scale(1.015);
            box-shadow: 0 10px 28px rgba(139,92,246,0.55);
            filter: brightness(1.08);
        }
        div.stButton > button:active {
            transform: translateY(0px) scale(0.98);
        }

        /* Secondary-styled buttons (prev / restart) via key-based class hack not needed;
           keep uniform gradient look but slightly muted for nav row using nth-child in columns */

        /* ---------------- Radio options styled like chips ---------------- */
        div[role="radiogroup"] label {
            background: rgba(255,255,255,0.045);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 12px;
            padding: 10px 16px !important;
            margin-bottom: 8px;
            width: 100%;
            transition: all 0.25s ease;
        }
        div[role="radiogroup"] label:hover {
            background: rgba(139,92,246,0.15);
            border-color: rgba(139,92,246,0.5);
            transform: translateX(4px);
        }

        /* ---------------- Progress bar ---------------- */
        div[data-testid="stProgress"] > div > div {
            background: linear-gradient(90deg, #8b5cf6, #22d3ee) !important;
            border-radius: 999px;
        }
        div[data-testid="stProgress"] {
            background: rgba(255,255,255,0.08);
            border-radius: 999px;
        }

        /* ---------------- Question header ---------------- */
        .q-counter {
            display: inline-block;
            background: rgba(139,92,246,0.18);
            border: 1px solid rgba(139,92,246,0.4);
            color: #c4b5fd;
            font-weight: 600;
            font-size: 0.8rem;
            padding: 4px 14px;
            border-radius: 999px;
            margin-bottom: 0.8rem;
        }
        .q-text {
            font-family: 'Poppins', sans-serif;
            font-size: 1.25rem;
            font-weight: 600;
            color: #f4f4fb;
            margin-bottom: 1rem;
            line-height: 1.5;
        }

        .diff-pill {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 999px;
            margin-left: 8px;
            vertical-align: middle;
        }

        /* ---------------- Score card ---------------- */
        .score-wrap {
            display: flex;
            justify-content: center;
            margin: 1.2rem 0 0.6rem 0;
        }
        .score-circle {
            width: 220px;
            height: 220px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
            animation: popIn 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
            box-shadow: 0 0 50px rgba(139,92,246,0.35);
        }
        @keyframes popIn {
            0% { transform: scale(0.4); opacity: 0; }
            100% { transform: scale(1); opacity: 1; }
        }
        .score-inner {
            width: 178px;
            height: 178px;
            border-radius: 50%;
            background: #14122b;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }
        .score-pct {
            font-family: 'Poppins', sans-serif;
            font-size: 2.6rem;
            font-weight: 800;
            color: #fff;
        }
        .score-label {
            color: #a1a1c2;
            font-size: 0.85rem;
            margin-top: 4px;
        }

        .result-msg {
            text-align: center;
            font-family: 'Poppins', sans-serif;
            font-size: 1.4rem;
            font-weight: 700;
            margin: 1rem 0 0.4rem 0;
            animation: fadeIn 0.9s ease;
        }

        .stat-chip {
            text-align: center;
            padding: 14px 10px;
            border-radius: 16px;
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
        }
        .stat-num {
            font-size: 1.7rem;
            font-weight: 800;
            font-family: 'Poppins', sans-serif;
        }
        .stat-lbl {
            font-size: 0.78rem;
            color: #a1a1c2;
            margin-top: 2px;
        }

        .review-correct {
            border-left: 4px solid #22c55e !important;
        }
        .review-wrong {
            border-left: 4px solid #ef4444 !important;
        }

        hr {
            border-color: rgba(255,255,255,0.08);
        }

        ::-webkit-scrollbar { width: 10px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb {
            background: rgba(139,92,246,0.4);
            border-radius: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Data normalization helpers — support BOTH backend output shapes
# ---------------------------------------------------------------------------
def normalize_quiz(raw_quiz):
    """
    Normalize backend output into a consistent list of dicts:
        [{"question": str, "options": [str, ...], "answer": str}, ...]

    Supports:
      1) list of dicts: [{"question":..., "options":[...], "answer":...}, ...]
      2) dict of dicts: {"question1": {...}, "question2": {...}, ...}
    """
    if raw_quiz is None:
        return []

    items = []

    if isinstance(raw_quiz, list):
        items = raw_quiz
    elif isinstance(raw_quiz, dict):
        # Preserve insertion / natural order (question1, question2, ...)
        def sort_key(k):
            digits = "".join(ch for ch in str(k) if ch.isdigit())
            return int(digits) if digits else 0
        for key in sorted(raw_quiz.keys(), key=sort_key):
            items.append(raw_quiz[key])
    else:
        raise ValueError(f"Unsupported quiz format: {type(raw_quiz)}")

    normalized = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        question = item.get("question") or item.get("q") or f"Question {i + 1}"
        options = item.get("options") or item.get("choices") or []
        answer = item.get("answer") or item.get("correct_answer") or item.get("correct") or ""

        if not isinstance(options, list):
            options = list(options) if options else []

        normalized.append(
            {
                "question": str(question).strip(),
                "options": [str(o).strip() for o in options],
                "answer": str(answer).strip(),
            }
        )

    return normalized


def resolve_correct_option(question_dict):
    """
    Map a raw 'answer' value (which might be full text, a letter like 'A',
    or an index) to the exact string present in options, when possible.
    """
    options = question_dict["options"]
    answer = question_dict["answer"]

    if not options:
        return answer

    # Direct match
    for opt in options:
        if opt.strip().lower() == answer.strip().lower():
            return opt

    # Letter match: "A", "B", "C" ... or "A)" / "a."
    letter = answer.strip().upper().rstrip(").:").strip()
    if len(letter) == 1 and letter.isalpha():
        idx = ord(letter) - ord("A")
        if 0 <= idx < len(options):
            return options[idx]

    # Numeric index match ("1", "2", ...)
    if answer.strip().isdigit():
        idx = int(answer.strip()) - 1
        if 0 <= idx < len(options):
            return options[idx]

    # Substring match fallback
    for opt in options:
        if answer.strip().lower() in opt.strip().lower() or opt.strip().lower() in answer.strip().lower():
            return opt

    return answer


# ---------------------------------------------------------------------------
# Backend call wrapper with caching
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False, ttl=3600)
def _cached_generate_quiz(sport, difficulty, num_questions):
    return generate_quiz(sport, difficulty, num_questions)


def fetch_quiz(sport, difficulty, num_questions):
    raw = _cached_generate_quiz(sport, difficulty, num_questions)
    quiz = normalize_quiz(raw)
    if not quiz:
        raise ValueError("The generator returned an empty or unrecognized quiz format.")
    return quiz


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
def init_state():
    defaults = {
        "quiz": None,
        "quiz_generated": False,
        "quiz_submitted": False,
        "current_q": 0,
        "user_answers": {},
        "last_sport": None,
        "last_difficulty": None,
        "last_num_questions": None,
        "celebrated": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_quiz_progress():
    st.session_state.current_q = 0
    st.session_state.user_answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.celebrated = False


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="sidebar-title">🎛️ Quiz Controls</div>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-sub">Configure your sports trivia challenge</div>', unsafe_allow_html=True)

        sport = st.selectbox(
            "🏅 Choose a Sport",
            options=list(SPORT_ICONS.keys()),
            format_func=lambda s: f"{SPORT_ICONS[s]}  {s}",
        )

        difficulty = st.select_slider(
            "🎯 Difficulty",
            options=["Easy", "Medium", "Hard"],
            value="Medium",
        )

        num_questions = st.slider(
            "🔢 Number of Questions",
            min_value=1,
            max_value=10,
            value=5,
        )

        st.markdown("<br>", unsafe_allow_html=True)
        generate_clicked = st.button("🚀  Generate Quiz", use_container_width=True)

        st.markdown("---")
        st.markdown(
            """
            <div style="color:#8583ac; font-size:0.78rem; line-height:1.5;">
            💡 <b>Tip:</b> Once generated, your quiz stays put until you
            click <i>Generate Quiz</i> again — feel free to navigate
            between questions freely.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not BACKEND_AVAILABLE:
            st.markdown("---")
            st.error(f"⚠️ Backend not importable:\n\n`{BACKEND_IMPORT_ERROR}`")

        return sport, difficulty, num_questions, generate_clicked


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
def render_header():
    st.markdown('<div class="glow-title fade-in">🏆 RAG Sports Quiz Generator</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle fade-in">AI-generated sports trivia, grounded in real facts</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="badge-row fade-in">
            <span class="tech-badge">🧠 ChromaDB</span>
            <span class="tech-badge">🔎 DuckDuckGo</span>
            <span class="tech-badge">🦙 Ollama</span>
            <span class="tech-badge">⚡ Streamlit</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Welcome / empty state
# ---------------------------------------------------------------------------
def render_welcome():
    with st.container(border=True):
        st.markdown(
            """
            <div style="text-align:center; padding: 2.4rem 1rem;">
                <div style="font-size: 3.4rem; margin-bottom: 0.6rem;">🏏 ⚽ 🏀 🎾</div>
                <div style="font-family:'Poppins',sans-serif; font-size:1.4rem; font-weight:700; color:#f4f4fb; margin-bottom:0.5rem;">
                    Ready to test your sports knowledge?
                </div>
                <div style="color:#a1a1c2; font-size:0.95rem; max-width:520px; margin:0 auto;">
                    Pick a sport, set the difficulty, and choose how many questions
                    you'd like — then hit <b>Generate Quiz</b> in the sidebar to
                    let the AI build your personalized trivia challenge.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Quiz taking view
# ---------------------------------------------------------------------------
def render_quiz(sport, difficulty):
    quiz = st.session_state.quiz
    total = len(quiz)
    idx = st.session_state.current_q
    idx = max(0, min(idx, total - 1))
    st.session_state.current_q = idx

    answered_count = len(st.session_state.user_answers)
    progress = answered_count / total if total else 0

    col_a, col_b = st.columns([3, 1])
    with col_a:
        st.progress(progress, text=f"Progress: {answered_count}/{total} answered")
    with col_b:
        color = DIFFICULTY_COLORS.get(difficulty, "#8b5cf6")
        st.markdown(
            f"""
            <div style="text-align:right; padding-top:4px;">
                <span class="diff-pill" style="background:{color}22; color:{color}; border:1px solid {color}66;">
                    {difficulty.upper()}
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    q = quiz[idx]
    icon = SPORT_ICONS.get(sport, "🏆")

    with st.container(border=True):
        st.markdown(f'<div class="q-counter">{icon} Question {idx + 1} of {total}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="q-text fade-in">{q["question"]}</div>', unsafe_allow_html=True)

        options = q["options"] if q["options"] else ["No options available"]
        prev_answer = st.session_state.user_answers.get(idx)
        default_index = options.index(prev_answer) if prev_answer in options else None

        selected = st.radio(
            "Choose your answer:",
            options=options,
            index=default_index,
            key=f"radio_q_{idx}",
            label_visibility="collapsed",
        )

        if selected is not None:
            st.session_state.user_answers[idx] = selected

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

    nav_cols = st.columns([1, 1, 1])
    with nav_cols[0]:
        if st.button("⬅️  Previous", use_container_width=True, disabled=(idx == 0)):
            st.session_state.current_q -= 1
            st.rerun()
    with nav_cols[1]:
        if idx < total - 1:
            if st.button("Next  ➡️", use_container_width=True):
                st.session_state.current_q += 1
                st.rerun()
        else:
            st.button("Next  ➡️", use_container_width=True, disabled=True)
    with nav_cols[2]:
        submit_disabled = answered_count < total
        if st.button("✅  Submit Quiz", use_container_width=True, disabled=submit_disabled):
            st.session_state.quiz_submitted = True
            st.rerun()

    if answered_count < total:
        st.markdown(
            f"<div style='text-align:center; color:#8583ac; font-size:0.82rem; margin-top:0.4rem;'>"
            f"Answer all {total} questions to unlock Submit ({total - answered_count} remaining)"
            f"</div>",
            unsafe_allow_html=True,
        )

    # Quick question-jump strip
    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
    jump_cols = st.columns(total)
    for i in range(total):
        with jump_cols[i]:
            is_answered = i in st.session_state.user_answers
            is_current = i == idx
            label = f"{i + 1}"
            btn_style = "primary" if is_current else "secondary"
            if st.button(
                label,
                key=f"jump_{i}",
                use_container_width=True,
                type=btn_style,
                help="Answered ✅" if is_answered else "Not answered yet",
            ):
                st.session_state.current_q = i
                st.rerun()


# ---------------------------------------------------------------------------
# Results view
# ---------------------------------------------------------------------------
def compute_results():
    quiz = st.session_state.quiz
    answers = st.session_state.user_answers
    total = len(quiz)
    correct = 0
    breakdown = []

    for i, q in enumerate(quiz):
        correct_option = resolve_correct_option(q)
        user_choice = answers.get(i, "— No answer —")
        is_correct = user_choice.strip().lower() == correct_option.strip().lower()
        if is_correct:
            correct += 1
        breakdown.append(
            {
                "index": i,
                "question": q["question"],
                "user_choice": user_choice,
                "correct_choice": correct_option,
                "is_correct": is_correct,
            }
        )

    pct = round((correct / total) * 100) if total else 0
    return correct, total, pct, breakdown


def score_color(pct):
    if pct >= 80:
        return "#22c55e", "#16a34a"
    if pct >= 50:
        return "#f59e0b", "#d97706"
    return "#ef4444", "#dc2626"


def motivational_message(pct):
    if pct >= 80:
        return "🌟 Excellent! You're a true sports genius!", "#22c55e"
    if pct >= 50:
        return "👍 Good Job! Solid effort out there!", "#f59e0b"
    return "💪 Keep Practicing! You'll nail it next time!", "#ef4444"


def render_results(sport, difficulty, num_questions):
    correct, total, pct, breakdown = compute_results()
    c1, c2 = score_color(pct)
    msg, msg_color = motivational_message(pct)

    if pct > 80 and not st.session_state.celebrated:
        st.balloons()
        st.session_state.celebrated = True

    with st.container(border=True):
        st.markdown(
            f"""
            <div class="score-wrap">
                <div class="score-circle" style="background: conic-gradient({c1} {pct * 3.6}deg, rgba(255,255,255,0.08) {pct * 3.6}deg);">
                    <div class="score-inner">
                        <div class="score-pct" style="color:{c1};">{pct}%</div>
                        <div class="score-label">{correct} / {total} correct</div>
                    </div>
                </div>
            </div>
            <div class="result-msg" style="color:{msg_color};">{msg}</div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
        stat_cols = st.columns(3)
        with stat_cols[0]:
            st.markdown(
                f"""<div class="stat-chip"><div class="stat-num" style="color:#22c55e;">✅ {correct}</div>
                <div class="stat-lbl">Correct Answers</div></div>""",
                unsafe_allow_html=True,
            )
        with stat_cols[1]:
            st.markdown(
                f"""<div class="stat-chip"><div class="stat-num" style="color:#ef4444;">❌ {total - correct}</div>
                <div class="stat-lbl">Wrong Answers</div></div>""",
                unsafe_allow_html=True,
            )
        with stat_cols[2]:
            st.markdown(
                f"""<div class="stat-chip"><div class="stat-num" style="color:#8b5cf6;">🎯 {pct}%</div>
                <div class="stat-lbl">Accuracy</div></div>""",
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
    st.markdown(
        '<div style="font-family:\'Poppins\',sans-serif; font-weight:700; font-size:1.15rem; color:#f4f4fb; margin-bottom:0.6rem;">📋 Answer Review</div>',
        unsafe_allow_html=True,
    )

    icon = SPORT_ICONS.get(sport, "🏆")
    for item in breakdown:
        css_class = "review-correct" if item["is_correct"] else "review-wrong"
        status_icon = "✅" if item["is_correct"] else "❌"
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="{css_class}" style="padding-left: 10px;">
                    <div class="q-counter">{icon} Q{item['index'] + 1}</div>
                    <div class="q-text" style="font-size:1.05rem;">{status_icon} {item['question']}</div>
                    <div style="color:#c4c4e0; font-size:0.9rem; margin-bottom:2px;">
                        Your answer: <b style="color:{'#22c55e' if item['is_correct'] else '#ef4444'};">{item['user_choice']}</b>
                    </div>
                    {"" if item['is_correct'] else f'<div style="color:#c4c4e0; font-size:0.9rem;">Correct answer: <b style="color:#22c55e;">{item["correct_choice"]}</b></div>'}
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    action_cols = st.columns(2)
    with action_cols[0]:
        if st.button("🔁  Restart This Quiz", use_container_width=True):
            reset_quiz_progress()
            st.rerun()
    with action_cols[1]:
        if st.button("✨  Generate New Quiz", use_container_width=True):
            st.session_state.quiz = None
            st.session_state.quiz_generated = False
            reset_quiz_progress()
            _cached_generate_quiz.clear()
            st.rerun()


# ---------------------------------------------------------------------------
# Generation trigger
# ---------------------------------------------------------------------------
def handle_generation(sport, difficulty, num_questions, generate_clicked):
    if not generate_clicked:
        return

    if not BACKEND_AVAILABLE:
        st.error(
            "🚫 Cannot generate quiz — the backend module `src.generator` "
            "failed to import. Please check your project setup."
        )
        return

    icon = SPORT_ICONS.get(sport, "🏆")
    with st.spinner(f"{icon} Brewing up {num_questions} {difficulty.lower()} {sport} questions with Ollama... this can take a moment ⏳"):
        try:
            quiz = fetch_quiz(sport, difficulty, num_questions)
        except Exception as e:
            st.session_state.quiz = None
            st.session_state.quiz_generated = False
            err_text = str(e).lower()
            if "json" in err_text or "unrecognized" in err_text:
                st.error(
                    "😕 We couldn't parse the quiz data returned by the generator. "
                    "The AI's response may not have been valid JSON. Please try again."
                )
            elif "ollama" in err_text or "connection" in err_text or "timeout" in err_text:
                st.error(
                    "🦙 Ollama seems to be unavailable or timed out. "
                    "Please make sure Ollama is running locally and try again."
                )
            else:
                st.error(f"⚠️ Something went wrong while generating your quiz:\n\n`{e}`")
            with st.expander("🔍 Technical details"):
                st.code(traceback.format_exc())
            return

    st.session_state.quiz = quiz
    st.session_state.quiz_generated = True
    st.session_state.last_sport = sport
    st.session_state.last_difficulty = difficulty
    st.session_state.last_num_questions = num_questions
    reset_quiz_progress()
    st.success(f"🎉 Your {len(quiz)}-question {sport} quiz is ready!")
    time.sleep(0.4)
    st.rerun()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    init_state()
    inject_css()
    render_header()

    sport, difficulty, num_questions, generate_clicked = render_sidebar()

    handle_generation(sport, difficulty, num_questions, generate_clicked)

    if not st.session_state.quiz_generated or not st.session_state.quiz:
        render_welcome()
        return

    active_sport = st.session_state.last_sport or sport
    active_difficulty = st.session_state.last_difficulty or difficulty
    active_num_questions = st.session_state.last_num_questions or num_questions

    if st.session_state.quiz_submitted:
        render_results(active_sport, active_difficulty, active_num_questions)
    else:
        render_quiz(active_sport, active_difficulty)


if __name__ == "__main__":
    main()