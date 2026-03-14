# research-agent
# Research Agent

Autonomous **LLM-powered research agent** that searches the web, reads articles, analyzes information, and generates structured Markdown reports.

The agent performs **multi-step reasoning with tools** and saves the final research report automatically.

---

## Demo


<video src="research_agent_demo.mp4" controls width="800"></video>

If the video does not render in your viewer, download `research_agent_demo.mp4`.


![Research Agent Demo](research_agent_demo.png)

---

# Installation

This project uses **uv** and dependencies defined in `pyproject.toml`.

### 1. Create environment and install dependencies

```bash
uv sync
```

---

# Run the Agent

Start the CLI agent:

```bash
uv run python main.py
```

Example:

```
You: Compare naive RAG, sentence-window retrieval and parent-child retrieval

→ web_search("naive RAG pipeline approach")
→ web_search("sentence window retrieval RAG")
→ web_search("parent child retrieval RAG")
→ read_url("https://...")

→ write_report("research_report.md")
```

The final report will be saved into the `output/` directory.

---

# Environment Variables

Create `.env` file and configure the following variables.

| Name            | Description                          | Example     |
| --------------- | ------------------------------------ | ------------|
| OPENAI_API_KEY  | OpenAI API key used for model access | sk-***      |
| OPENAI_API_BASE | Base URL for OpenAI compatible API   | https://*** |
| OPENAI_LM_MODEL | Language model used by the agent     | gpt-5-mini  |

---

# Project Structure

Project structure example:


```
research-agent/
│
├── main.py
├── agent.py
├── tools.py
├── config.py
│
├── pyproject.toml
├── uv.lock
│
├── output/
│
├── research_agent_demo.mp4
├── research_agent_demo.png
│
└── README.md
```

---

# How the Agent Works

The research agent follows a multi-step reasoning workflow.

```
User Question
      │
      ▼
Research Agent (LLM)
      │
      ├── web_search()
      ├── read_url()
      └── write_report()
```

Typical workflow:

1. Understand the research task
2. Search for relevant sources
3. Read selected articles
4. Extract key findings
5. Generate structured Markdown report
6. Save the report to file

---

# Tools

### web_search(query)

Search the web using DuckDuckGo and return relevant results.

### read_url(url)

Fetch and extract the main content from a webpage.

### write_report(filename, content)

Save the final Markdown research report into the `output/` directory.

---

# Example Research Task

```
Compare three RAG approaches:
- Naive RAG
- Sentence-window retrieval
- Parent-child retrieval
```

The agent will:

```
web_search
read_url
analysis
write_report
```

and generate a structured Markdown report.

---

# Author

**ai_and_ml_guru**

---

# Usage Restrictions

Use, redistribution, or modification of this software **without explicit permission from the author is forbidden**.