import json
import streamlit as st
from main import get_persona_reactions, get_web_search_summary

st.set_page_config(page_title="Idea Pressure Tester", layout="centered")

st.title("Idea Pressure Tester")
st.caption("Pitch your idea. Four personas will judge it.")

show_teach_mode = st.checkbox("Show me how it works")

# Session state initialization for idea input
if "idea_input" not in st.session_state:
    st.session_state.idea_input = ""

if "test_started" not in st.session_state:
    st.session_state.test_started = False

def set_idea(idea_text):
    st.session_state.idea_input = idea_text
    st.session_state.test_started = False

# Text area for user input
st.text_area("Your Startup Idea", key="idea_input", height=100)

# Example buttons (pill-like)
cols = st.columns([1, 1, 1])
with cols[0]:
    st.button("An app that finds study partners nearby", on_click=set_idea, args=("An app that finds study partners nearby",), use_container_width=True)
with cols[1]:
    st.button("A subscription box for local street food", on_click=set_idea, args=("A subscription box for local street food",), use_container_width=True)
with cols[2]:
    st.button("AI that writes university assignment citations automatically", on_click=set_idea, args=("AI that writes university assignment citations automatically",), use_container_width=True)

if st.button("Pressure Test It", type="primary"):
    if not st.session_state.idea_input.strip():
        st.warning("Please enter an idea first.")
    else:
        st.session_state.test_started = True

if st.session_state.test_started:
    st.divider()
    
    # 1. Fetch Persona Reactions
    try:
        with st.spinner("Analyzing your idea..."):
            personas, sys_prompt, raw_json = get_persona_reactions(st.session_state.idea_input)
            st.session_state.system_prompt = sys_prompt
            st.session_state.raw_json_response = raw_json
            
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Customer")
            st.info(personas.get("customer", "N/A"))
            
            st.subheader("Competitor")
            st.warning(personas.get("competitor", "N/A"))
            
        with col2:
            st.subheader("Investor")
            st.success(personas.get("investor", "N/A"))
            
            st.subheader("Skeptic")
            st.error(personas.get("skeptic", "N/A"))
            
    except Exception as e:
        st.error(f"Failed to analyze idea: {e}")

    # 2. Web Search Summary
    try:
        with st.spinner("Searching the web..."):
            search_summary, search_req = get_web_search_summary(st.session_state.idea_input)
            st.session_state.search_request = search_req
            
        st.subheader("Similar ideas on the web")
        st.write(search_summary)
        
    except Exception as e:
        st.error(f"Failed to perform web search: {e}")

    # Teach mode
    if show_teach_mode:
        st.divider()
        st.subheader("Teach Mode")
        with st.expander("Role prompting"):
            st.code(st.session_state.get("system_prompt", ""), language="text")
        with st.expander("Structured output"):
            st.code(st.session_state.get("raw_json_response", ""), language="json")
        with st.expander("Tool usage"):
            st.code(json.dumps(st.session_state.get("search_request", {}), indent=2), language="json")

    # Reset button
    def reset():
        st.session_state.test_started = False
        st.session_state.idea_input = ""
        
    if st.button("Try another idea", on_click=reset):
        pass # The state is updated and on_click handles reset, UI will update.
