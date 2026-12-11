import builtins
import re
import time

import streamlit as st

import pipelines  # your existing code, unchanged

STEPS = [
    "Searching the web",
    "Reading the best source",
    "Writing the report",
    "Reviewing the report",
]

st.set_page_config(page_title="Research Agent", page_icon="🔎", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;700&display=swap');
.block-container {max-width: 960px; padding-top: 3.5rem;}
h1, h2, h3 {font-family: 'Sora', sans-serif; letter-spacing: -0.02em;}
.hero {background: linear-gradient(120deg, #14325c, #0f6e78); color: #fff;
       padding: 2rem 2.2rem; border-radius: 18px; margin-bottom: 1.2rem;}
.hero h1 {color: #fff; margin: 0; padding: 0;}
.hero p {margin: .5rem 0 0; opacity: .85;}
.steps {display: flex; flex-wrap: wrap; gap: 8px; margin: .8rem 0;}
.step {flex: 1 1 160px; padding: .7rem .9rem; border-radius: 10px; font-size: .9rem;
       border: 1px solid rgba(128,128,128,.3);}
.step.active {border: 2px solid #e0a100; background: rgba(224,161,0,.12);}
.step.done {border-color: #14958a; background: rgba(20,149,138,.14);}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {border-radius: 10px;}
.hero {background: linear-gradient(120deg,#0b1f4d,#4527a0,#0f7c82,#0b1f4d); background-size: 300% 300%;
       animation: flow 12s ease infinite; text-align: center; padding: 3rem 2rem;
       box-shadow: 0 18px 40px rgba(69,39,160,.35);}
.hero h1 {font-size: 2.8rem;}
@keyframes flow {0%,100% {background-position: 0% 50%;} 50% {background-position: 100% 50%;}}
.step {text-align: center; padding: 1rem; border-radius: 14px; transition: all .3s;}
.step b {display: block; font-size: 1.7rem;}
.step.active {animation: pulse 1.4s ease-in-out infinite;}
@keyframes pulse {50% {box-shadow: 0 0 22px rgba(224,161,0,.7); transform: translateY(-3px);}}
[data-testid="stMetric"] {border: 1px solid rgba(128,128,128,.3); border-radius: 14px; padding: .8rem 1rem;}
.stButton button:hover {transform: translateY(-2px); transition: .2s;}
@media (prefers-reduced-motion: reduce) {.hero, .step.active {animation: none;}}
</style>
""", unsafe_allow_html=True)


def to_text(value):
    """Turn a string, LangChain message or content list into plain text."""
    value = getattr(value, "content", value)
    if isinstance(value, list):
        return "\n".join(v.get("text", "") if isinstance(v, dict) else str(v) for v in value)
    return str(value)


def show_steps(box, current):
    """Draw the four agents; 'current' is the index of the one working now."""
    html = ""
    for i, label in enumerate(STEPS):
        state, icon = ("done", "✓") if i < current else ("active", "●") if i == current else ("", "○")
        html += f'<div class="step {state}"><b>{["🔍", "📖", "✍️", "🧐"][i]}</b>{icon} {label}</div>'
    box.markdown(f'<div class="steps">{html}</div>', unsafe_allow_html=True)


def run_with_progress(topic):
    """Run the pipeline and follow its own 'step N' prints to show progress."""
    box = st.empty()
    show_steps(box, 0)

    def tracking_print(*args, **kwargs):
        builtins.print(*args, **kwargs)  # keep the terminal logs
        line = " ".join(str(a) for a in args).strip()
        for i in range(len(STEPS)):
            if line.startswith(f"step {i + 1} -"):
                show_steps(box, i)

    pipelines.print = tracking_print
    try:
        with st.spinner("Agents are working, this can take a minute"):
            result = pipelines.run_research_pipeline(topic)
    except Exception as e:
        st.error(f"The run failed: {e}\n\nCheck your API keys and connection, then try again.")
        return None
    finally:
        del pipelines.print

    show_steps(box, len(STEPS))
    return result


history = st.session_state.setdefault("history", [])

with st.sidebar:
    st.header("Past research")
    if not history:
        st.caption("Your reports from this session will appear here.")
    for i, item in enumerate(reversed(history)):
        if st.button(item["topic"], key=f"h{i}", use_container_width=True):
            st.session_state.current = item

st.markdown('<div class="hero"><h1>Research Agent</h1>'
            '<p>Search, read, write and review any topic in one run.</p></div>',
            unsafe_allow_html=True)


def use_example(text):
    st.session_state.topic = text


examples = ["Solid-state batteries", "AI agents in healthcare", "India's semiconductor push"]
for col, text in zip(st.columns(3), examples):
    col.button(text, on_click=use_example, args=(text,), use_container_width=True)

with st.form("research"):
    topic = st.text_input("Research topic", key="topic", placeholder="What do you want to research?")
    submitted = st.form_submit_button("Start research", type="primary", use_container_width=True)

if submitted:
    if not topic.strip():
        st.warning("Enter a topic first.")
    else:
        st.session_state.pop("current", None)
        started = time.time()
        result = run_with_progress(topic.strip())
        if result:
            item = {"topic": topic.strip(), "result": result, "seconds": time.time() - started}
            history.append(item)
            st.session_state.current = item
            st.rerun()

item = st.session_state.get("current")
if not item and not submitted:
    show_steps(st.empty(), -1)
if item:
    result = item["result"]
    report = to_text(result["report"])
    feedback = to_text(result["feedback"])
    words = len(report.split())
    name = "".join(c if c.isalnum() else "_" for c in item["topic"])[:50]

    st.subheader(item["topic"])
    found = re.findall(r"https?://[^\s\)\]\}\"'<>,\\]+",
                       to_text(result["search_results"]) + " " + report)
    sources = list(dict.fromkeys(u.rstrip(".:;") for u in found))
    a, b, c, d = st.columns(4)
    d.metric("Sources", len(sources))
    a.metric("Words", words)
    b.metric("Reading time", f"{max(1, round(words / 200))} min")
    c.metric("Research time", f"{item['seconds']:.0f} sec")

    d1, d2 = st.columns(2)
    d1.download_button("Download report", report, f"{name}.md",
                       type="primary", use_container_width=True)
    d2.download_button("Download report with review",
                       f"{report}\n\n---\n\n## Critic review\n\n{feedback}",
                       f"{name}_reviewed.md", use_container_width=True)

    tabs = st.tabs(["Report", "Critic review", "Search results", "Scraped content", "Sources"])
    for tab, text in zip(tabs, [report, feedback,
                                to_text(result["search_results"]),
                                to_text(result["scraped_content"])]):
        with tab, st.container(border=True):
            st.markdown(text)
    with tabs[4]:
        if not sources:
            st.info("No links were found in this run.")
        for url in sources:
            st.link_button(url.split("/")[2], url, help=url, use_container_width=True)