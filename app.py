
import hashlib

import streamlit as st

from pdf_processor import extract_pdf
from gemini_service import DEFAULT_MODEL
from analysis import analyze_paper, generate_questions, chat_with_paper


APP_TITLE = "AI Research Paper Analyst"
MAX_FILE_SIZE = 15 * 1024 * 1024


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📚",
    layout="wide"
)


# -------------------- PAGE DESIGN --------------------

st.markdown("""
<style>
.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
.hero {
    padding: 1.35rem 1.5rem;
    border: 1px solid rgba(128,128,128,.25);
    border-radius: 18px;
    margin-bottom: 1.2rem;
}
.hero h1 {
    margin: 0 0 .35rem 0;
    font-size: 2rem;
}
.hero p {
    margin: 0;
    opacity: .78;
}
</style>
""", unsafe_allow_html=True)


# -------------------- SESSION STATE --------------------

defaults = {
    "paper_hash": None,
    "paper_text": "",
    "paper_name": "",
    "page_count": 0,
    "analysis": None,
    "questions": None,
    "chat_history": [],
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# -------------------- HEADER --------------------

st.markdown(
    f"""
    <div class="hero">
        <h1>📚 {APP_TITLE}</h1>
        <p>Upload a research paper and explore its summary,
        methodology, viva questions and evidence-based Q&A.</p>
    </div>
    """,
    unsafe_allow_html=True
)


# -------------------- SIDEBAR --------------------

with st.sidebar:
    st.header("Settings")

    difficulty = st.selectbox(
        "Difficulty Level",
        ["Beginner", "Undergraduate", "Researcher"],
        index=1
    )

    st.caption(f"Gemini model: {DEFAULT_MODEL}")

    st.divider()

    st.markdown("**How to use**")
    st.markdown(
        "1. Upload a text-based PDF.\n"
        "2. Generate analysis or viva questions.\n"
        "3. Ask questions in Chat with Paper."
    )


# -------------------- PDF UPLOAD --------------------

uploaded_file = st.file_uploader(
    "Upload Research Paper (PDF)",
    type=["pdf"]
)

if uploaded_file is not None:
    pdf_bytes = uploaded_file.getvalue()

    if len(pdf_bytes) > MAX_FILE_SIZE:
        st.error("PDF 15 MB se badi hai. Chhoti PDF upload karo.")

    else:
        current_hash = hashlib.sha256(pdf_bytes).hexdigest()

        if current_hash != st.session_state.paper_hash:
            try:
                with st.spinner("PDF se text extract ho raha hai..."):
                    extracted_text, pages = extract_pdf(pdf_bytes)

                st.session_state.paper_hash = current_hash
                st.session_state.paper_text = extracted_text
                st.session_state.paper_name = uploaded_file.name
                st.session_state.page_count = pages
                st.session_state.analysis = None
                st.session_state.questions = None
                st.session_state.chat_history = []

                st.success("PDF successfully upload aur read ho gayi.")

            except Exception as exc:
                st.session_state.paper_hash = None
                st.session_state.paper_text = ""
                st.error(str(exc))


# -------------------- PDF INFORMATION --------------------

if st.session_state.paper_text:
    col1, col2, col3 = st.columns(3)

    col1.metric("Uploaded PDF", st.session_state.paper_name)
    col2.metric("Pages", st.session_state.page_count)
    col3.metric(
        "Extracted Characters",
        f"{len(st.session_state.paper_text):,}"
    )

    st.caption("Maximum 45,000 extracted characters are sent to Gemini.")

else:
    st.info("Start by uploading a research paper PDF above.")


# -------------------- MAIN TABS --------------------

analysis_tab, questions_tab, chat_tab = st.tabs([
    "📊 Structured Analysis",
    "🎓 Viva Questions",
    "💬 Chat with Paper"
])


# -------------------- ANALYSIS TAB --------------------

with analysis_tab:
    st.subheader("Structured Research Analysis")

    st.write(
        "Get the problem statement, methodology, key findings, "
        "limitations and citations."
    )

    if st.button(
        "Generate Structured Analysis",
        type="primary",
        disabled=not bool(st.session_state.paper_text)
    ):
        try:
            with st.spinner("Gemini is analyzing the paper..."):
                st.session_state.analysis = analyze_paper(
                    st.session_state.paper_text,
                    difficulty
                )
        except Exception as exc:
            st.error(f"Analysis failed: {exc}")

    if st.session_state.analysis:
        data = st.session_state.analysis

        st.subheader(data.get("title") or "Research Paper Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Problem Statement")
            st.write(data.get("problemStatement", "Not available"))

            st.markdown("#### Key Findings")
            for item in data.get("keyFindings", []):
                st.markdown(f"- {item}")

        with col2:
            st.markdown("#### Proposed Methodology")
            st.write(data.get("methodology", "Not available"))

            st.markdown("#### Limitations & Future Scope")
            for item in data.get("limitations", []):
                st.markdown(f"- {item}")

        st.markdown("#### Auto-Generated Citations")

        citations = data.get("citations") or {}

        st.markdown("**IEEE**")
        st.write(citations.get("ieee", "Not available"))

        st.markdown("**APA**")
        st.write(citations.get("apa", "Not available"))

        st.caption("AI-generated citations should be verified against the original paper.")


# -------------------- VIVA QUESTIONS TAB --------------------

with questions_tab:
    st.subheader("Viva / Study Questions")

    st.write("Generate five questions with answers and supporting evidence.")

    if st.button(
        "Generate Viva Questions",
        type="primary",
        disabled=not bool(st.session_state.paper_text)
    ):
        try:
            with st.spinner("Preparing viva questions..."):
                st.session_state.questions = generate_questions(
                    st.session_state.paper_text,
                    difficulty
                )
        except Exception as exc:
            st.error(f"Question generation failed: {exc}")

    if st.session_state.questions is not None:
        for index, item in enumerate(st.session_state.questions, start=1):
            with st.expander(f"Q{index}. {item.get('question', 'Question')}"):
                st.markdown("**Answer**")
                st.write(item.get("answer", "Not available"))

                st.markdown("**Source Evidence**")
                st.info(item.get("evidence", "Not available"))


# -------------------- CHAT TAB --------------------

with chat_tab:
    st.subheader("Chat with Paper")

    st.write("Ask questions about the uploaded research paper.")

    for entry in st.session_state.chat_history:
        with st.chat_message(entry["role"]):
            st.markdown(entry["content"])

    with st.form("chat_form", clear_on_submit=True):
        question = st.text_input(
            "Your question",
            placeholder="Ask something about the research paper..."
        )

        send = st.form_submit_button(
            "Ask Gemini",
            type="primary",
            disabled=not bool(st.session_state.paper_text)
        )

    if send:
        if not question.strip():
            st.warning("Pehle apna question likho.")

        else:
            st.session_state.chat_history.append({
                "role": "user",
                "content": question.strip()
            })

            try:
                with st.spinner("Gemini is preparing an answer..."):
                    answer = chat_with_paper(
                        st.session_state.paper_text,
                        question.strip()
                    )

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as exc:
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": f"Request failed: {exc}"
                })

            st.rerun()


# -------------------- FOOTER --------------------

st.divider()

st.caption(
    "AI-generated output can be inaccurate. "
    "Always verify research claims against the original paper."
)
