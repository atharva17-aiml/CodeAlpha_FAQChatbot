from pathlib import Path
import streamlit as st

from chatbot import FAQChatbot

THRESHOLD = 0.20
WARNING_THRESHOLD = 0.55

BASE_DIR = Path(__file__).parent
CSS_CANDIDATES = [
    BASE_DIR / "assets" / "style.css",
]

st.set_page_config(
    page_title="CodeAlpha FAQ Chatbot",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)


def load_css() -> None:
    for path in CSS_CANDIDATES:
        if path.exists():
            css = path.read_text(encoding="utf-8")
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
            return


@st.cache_resource
def load_chatbot() -> FAQChatbot:
    return FAQChatbot(
        faq_file=str(BASE_DIR / "faqs.json"),
        threshold=THRESHOLD,
        warning_threshold=WARNING_THRESHOLD,
    )


load_css()

try:
    chatbot = load_chatbot()
except Exception as exc:
    st.error(f"Failed to initialize FAQ chatbot: {exc}")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Chat"

if "pending_query" not in st.session_state:
    st.session_state.pending_query = None


def confidence_label(similarity_pct: float, matched: bool, low_confidence: bool) -> tuple[str, str]:
    if not matched or similarity_pct < chatbot.threshold * 100:
        return "Unmatched", "badge-low"
    if low_confidence:
        return "Moderate match", "badge-warn"
    return "High match", ""


def submit_query(query: str) -> None:
    cleaned = query.strip()
    if not cleaned:
        return

    st.session_state.messages.append({"role": "user", "content": cleaned})

    try:
        result = chatbot.get_response(cleaned, top_k=3)
    except Exception as exc:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"Error generating response: {exc}",
                "category": "Error",
                "similarity": 0.0,
                "matched": False,
                "low_confidence": False,
                "alternatives": [],
            }
        )
        return

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["answer"],
            "category": result["category"],
            "similarity": result["similarity"] * 100,
            "matched": result.get("matched", False),
            "low_confidence": result.get("low_confidence", False),
            "alternatives": result.get("alternatives", []),
        }
    )


def render_meta(message: dict) -> None:
    if "similarity" not in message:
        return

    sim = message["similarity"]
    matched = message.get("matched", sim >= chatbot.threshold * 100)
    low_conf = message.get("low_confidence", False)
    label, badge_cls = confidence_label(sim, matched, low_conf)

    st.markdown(
        f"""
        <div class="meta-row">
            <span class="badge {badge_cls}">{label} • {sim:.2f}%</span>
            <span>Category: <strong>{message['category']}</strong></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if low_conf:
        st.caption(
            "Closest FAQ match; confirm exceptions or edge cases with CodeAlpha."
        )

    alternatives = message.get("alternatives", [])
    threshold_pct = chatbot.threshold * 100
    warning_pct = chatbot.warning_threshold * 100
    if alternatives and threshold_pct <= sim < warning_pct:
        with st.expander("Other possibly related FAQs"):
            for alt in alternatives:
                st.markdown(f"**{alt['category']}** — {alt['answer']}")
                st.caption(f"Match score: {alt['similarity'] * 100:.2f}%")


# Solid purple sidebar matching the reference UI
with st.sidebar:
    st.markdown(
        """
        <div class="sb-brand">
            <div class="sb-logo">🤖</div>
            <div>
                <div class="sb-title">CodeAlpha AI</div>
                <div class="sb-sub">Internship FAQ Assistant</div>
            </div>
        </div>
        <div class="sb-profile">
            <div class="sb-avatar">AU</div>
            <div>
                <div class="sb-name">Atharva Unde</div>
                <div class="sb-role">AIML INTERN • 25 FAQs</div>
            </div>
        </div>
        <div class="sb-section">MAIN MENU</div>
        """,
        unsafe_allow_html=True,
    )

    nav_items = [
        ("Chat", "💬  Chat"),
        ("Examples", "💡  Examples"),
        ("Categories", "📚  Categories"),
        ("About", "ℹ️  About"),
    ]
    for key, label in nav_items:
        is_active = st.session_state.active_tab == key
        if st.button(
            label,
            key=f"nav_{key}",
            width="stretch",
            type="primary" if is_active else "secondary",
        ):
            st.session_state.active_tab = key
            st.rerun()

    st.markdown('<div class="sb-spacer"></div>', unsafe_allow_html=True)

    if st.button("🗑️  Clear Chat", key="clear_chat", width="stretch"):
        st.session_state.messages = []
        st.session_state.pending_query = None
        st.rerun()


if st.session_state.pending_query:
    queued = st.session_state.pending_query
    st.session_state.pending_query = None
    st.session_state.active_tab = "Chat"
    submit_query(queued)
    st.rerun()


# Centered workspace column
_, center, _ = st.columns([1, 5.2, 1])

with center:
    tab = st.session_state.active_tab

    if tab == "Chat":
        st.markdown(
            """
            <div class="page-head">
                <h2>💬 Internship FAQ Chat</h2>
                <p>Ask questions about tasks, GitHub naming, LinkedIn demos, or certificates.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not st.session_state.messages:
            st.markdown(
                '<div class="empty-note">Start a conversation or pick a quick question below:</div>',
                unsafe_allow_html=True,
            )
            quick_prompts = [
                "How many tasks should I complete?",
                "What are the available AI tasks?",
                "How do I upload my project?",
                "Will I get a certificate?",
            ]
            c1, c2 = st.columns(2)
            for idx, prompt in enumerate(quick_prompts):
                col = c1 if idx % 2 == 0 else c2
                with col:
                    if st.button(prompt, key=f"quick_{idx}", width="stretch"):
                        st.session_state.pending_query = prompt
                        st.rerun()
        else:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    if message["role"] == "assistant":
                        render_meta(message)

        st.markdown("</div>", unsafe_allow_html=True)

        user_input = st.chat_input("Ask something about your internship...")
        if user_input:
            submit_query(user_input)
            st.rerun()

    elif tab == "Examples":
        st.markdown(
            """
            <div class="page-head">
                <h2>💡 Example Questions</h2>
                <p>Click any question to test it directly in the chat.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        examples = [
            "How many tasks should I complete?",
            "What are the available AI tasks?",
            "How do I upload my project?",
            "Will I get a certificate?",
            "How can I contact CodeAlpha?",
            "Can I submit only the form without GitHub?",
        ]
        for idx, example in enumerate(examples):
            if st.button(example, key=f"ex_tab_{idx}", width="stretch"):
                st.session_state.pending_query = example
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    elif tab == "Categories":
        st.markdown(
            """
            <div class="page-head">
                <h2>📚 FAQ Categories</h2>
                <p>Browse topics available in faqs.json.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        categories = sorted({faq["category"] for faq in chatbot.faqs})
        selected = st.selectbox("Select a category", categories)
        matching = [f for f in chatbot.faqs if f["category"] == selected]
        for faq in matching:
            q = faq["questions"][0]
            st.markdown(f"**{q}**")
            st.caption(faq["answer"])
            if st.button("Ask this in Chat", key=f"ask_{faq['id']}"):
                st.session_state.pending_query = q
                st.rerun()
            st.divider()
        st.markdown("</div>", unsafe_allow_html=True)

    else:
        st.markdown(
            f"""
            <div class="page-head">
                <h2>ℹ️ About Assistant</h2>
                <p>NLTK preprocessing + TF-IDF cosine similarity over CodeAlpha FAQs.</p>
            </div>
                <p><strong>FAQs loaded:</strong> {len(chatbot.faqs)}</p>
                <p><strong>Question variations:</strong> {len(chatbot.questions)}</p>
                <p><strong>Match threshold:</strong> {chatbot.threshold:.2f}</p>
                <p><strong>Warning threshold:</strong> {chatbot.warning_threshold:.2f}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )   