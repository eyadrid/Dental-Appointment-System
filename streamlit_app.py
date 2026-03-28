import streamlit as st
from langchain_core.messages import HumanMessage, AIMessageChunk
try:
    from dental_agent.agent import dental_graph
except ImportError:
    st.error("Module 'dental_agent' non trouvé. Vérifiez vos fichiers.")

st.set_page_config(
    page_title="DentaBook AI",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@400;500;600&display=swap');

    /* Variables et Base */
    :root {
        --mint:      #00C9A7;
        --navy:      #0B2239;
        --border:    #E2E8EF;
        --smoke:     #F4F7F9;
        --text:      #1A2B3C;
    }

    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .main .block-container { background: var(--smoke); padding-top: 1.5rem !important; }
    
    /* Masquer les éléments Streamlit inutiles */
    #MainMenu, footer{ visibility: hidden; }

    /* Barre latérale */
    [data-testid="stSidebar"] { background-color: var(--navy) !important; }
    [data-testid="stSidebar"] * { color: #C9D6E0 !important; }
    [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.1); }

    /* Section Hero */
    .hero {
        background: linear-gradient(135deg, var(--navy) 0%, #163D60 100%);
        border-radius: 16px;
        padding: 30px 40px;
        margin-bottom: 25px;
        color: white;
    }
    .hero h1 {
        font-family: 'DM Serif Display', serif;
        font-size: 2.2rem;
        margin: 0;
        color: white !important;
    }
    .hero p { opacity: 0.8; margin-top: 5px; font-size: 1.1rem; }

    /* Cartes de Statistiques */
    .stat-row { display: flex; gap: 15px; margin-bottom: 25px; }
    .stat-card {
        flex: 1;
        background: white;
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 18px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.03);
    }
    .stat-card .num { font-family: 'DM Serif Display', serif; font-size: 1.8rem; color: var(--mint); }
    .stat-card .lbl { font-size: 0.75rem; color: #7A8FA0; text-transform: uppercase; font-weight: 600; }

    /* LE FIX : Cadre blanc pour le chat */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: white !important;
        border-radius: 16px !important;
        border: 1px solid var(--border) !important;
        padding: 25px !important;
        box-shadow: 0 4px 20px rgba(0,0,0,0.05) !important;
        min-height: 500px;
    }
    
    .chat-header {
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        color: #7A8FA0;
        margin-bottom: 20px;
        border-bottom: 1px solid var(--border);
        padding-bottom: 10px;
    }

    /* Style des bulles de chat */
    [data-testid="stChatMessageUser"] .stMarkdown {
        background: var(--navy) !important;
        color: white !important;
        border-radius: 15px 15px 2px 15px !important;
        padding: 12px 16px !important;
    }
    [data-testid="stChatMessageAssistant"] .stMarkdown {
        background: var(--smoke) !important;
        border: 1px solid var(--border) !important;
        border-radius: 15px 15px 15px 2px !important;
        padding: 12px 16px !important;
    }

    /* Pills (Spécialités) */
    .pill {
        display: inline-block;
        background: rgba(0,201,167,0.1);
        color: var(--mint) !important;
        border-radius: 20px;
        padding: 4px 12px;
        font-size: 0.75rem;
        margin: 3px;
        border: 1px solid rgba(0,201,167,0.2);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []
if "show_examples" not in st.session_state:
    st.session_state.show_examples = False

with st.sidebar:
    st.markdown("## 🦷 DentaBook")
    st.markdown("---")
    
    st.markdown("### 🛠️ Actions")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.conversation_history = []
        st.rerun()
    
    if st.button("💡 View Examples", use_container_width=True):
        st.session_state.show_examples = not st.session_state.show_examples
        st.rerun()

    st.markdown("---")
    st.markdown("### 🏥 Specializations")
    specs = ["General", "Oral Surgeon", "Orthodontist", "Cosmetic", "Pediatric", "Emergency"]
    st.markdown("".join([f'<span class="pill">{s}</span>' for s in specs]), unsafe_allow_html=True)


# Hero Header
st.markdown(
    """
    <div class="hero">
        <h1>Dental Appointment System</h1>
        <p>Book, reschedule, or cancel your visit with our AI assistant</p>
    </div>
    """, unsafe_allow_html=True
)

# Stat Cards
st.markdown(
    """
    <div class="stat-row">
        <div class="stat-card"><div class="num">7</div><div class="lbl">Specializations</div></div>
        <div class="stat-card"><div class="num">24/7</div><div class="lbl">Instant Access</div></div>
        <div class="stat-card"><div class="num">AI</div><div class="lbl">Scheduling Agent</div></div>
    </div>
    """, unsafe_allow_html=True
)

# Affichage des Exemples
if st.session_state.show_examples:
    with st.expander("📋 Common Questions", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            st.code("Show available orthodontist slots")
            st.code("Book 1000082 with Dr. Anderson on 5/10 9:00")
        with c2:
            st.code("Reschedule my appointment for tomorrow")
            st.code("Any emergency dentists today?")

chat_container = st.container(border=True)

with chat_container:
    st.markdown('<div class="chat-header">💬 Conversation History</div>', unsafe_allow_html=True)
    
    # Rendu des messages existants
    for msg in st.session_state.messages:
        # Icônes personnalisées : 👤 pour l'humain, 🦷 pour l'assistant
        avatar = "👤" if msg["role"] == "user" else "🦷"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

user_input = st.chat_input("Ask about slots, bookings, cancellations...")

if user_input:
    # Sauvegarde du message utilisateur
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.session_state.conversation_history.append(HumanMessage(content=user_input))

    # Affichage immédiat du message utilisateur dans le cadre blanc
    with chat_container:
        with st.chat_message("user", avatar="👤"):
            st.markdown(user_input)

        # Logique de l'Assistant
        with st.chat_message("assistant", avatar="🦷"):
            placeholder = st.empty()
            full_response = ""

            try:
                for event_type, data in dental_graph.stream(
                    {"messages": st.session_state.conversation_history},
                    stream_mode=["messages", "values"],
                    config={"recursion_limit": 20},
                ):
                    if event_type == "messages":
                        chunk, meta = data
                        if (isinstance(chunk, AIMessageChunk) and chunk.content and not getattr(chunk, "tool_calls", None)):
                            full_response += chunk.content
                            placeholder.markdown(full_response + "▌")

                    elif event_type == "values":
                        st.session_state.conversation_history = data.get("messages", [])

                placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})

            except Exception as exc:
                placeholder.error(f"⚠️ Error connection with Agent: {exc}")