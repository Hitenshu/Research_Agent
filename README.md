# MultiAgent Research Assistant

An AI app that researches any topic using a team of agents, built with Python and Streamlit.

**Live demo:** [Open the app](https://your-app-name.streamlit.app)

## How it works

1. **Search agent** finds recent information on your topic.
2. **Reader agent** scrapes the most relevant pages.
3. **Writer** drafts a research report.
4. **Critic** reviews the report.

## Features

- Live progress for each agent
- Report, critic review, search results, scraped content and sources tabs
- Markdown report download
- Session history in the sidebar

## Project structure

```
Research_Agent/
|-- agents.py          # Agents and chains
|-- tools.py           # Tools used by the agents
|-- pipelines.py       # Runs the research pipeline
|-- app.py             # Streamlit UI
\-- requirements.txt   # Dependencies
```

## Run locally

```bash
git clone https://github.com/Hitenshu/Research_Agent.git
cd Research_Agent
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with your keys:

```
TAVILY_API_KEY=your-tavily-key
GOOGLE_API_KEY=your-google-key
```

Start the app:

```bash
python -m streamlit run app.py
```

**Live demo:** [Open the app](https://researchagent-q36hftzzckp25thrbaf9u2.streamlit.app)
