# 🪶 KeyToPost

Turn one keyword into a fully researched blog post, tweet thread, LinkedIn post, and SEO metadata — powered by LangChain, LangGraph agents, and Google Gemini.

## What it does

Give KeyToPost a single keyword and it runs a multi-step content pipeline:

1. **Research** — a LangGraph agent (`agents.py`) uses live web search (Tavily) to gather trending angles, key stats, common questions, and content gaps for the keyword.
2. **Parallel content generation** — `chains.py` fans out three LangChain chains in parallel from the research brief:
   - A ~1000-word blog post (H2 headings, examples, CTA)
   - A 3-tweet Twitter/X thread
   - A LinkedIn post (150–250 words, hashtags, engagement question)
3. **SEO pass** — a sequential chain improves headings, optimizes keyword placement/density, and writes a meta description (150–160 characters).
4. **Output** — content is available to preview, download (`.md` / `.txt`), and optionally save to the `output/` directory.

## Interfaces

- **`app.py`** — Streamlit web UI. Enter a keyword, watch pipeline progress, and browse results in tabs (Blog / Tweets / LinkedIn / SEO) with per-file download buttons.
- **`pipeline.py`** — CLI version. Runs the same pipeline end-to-end, prints a preview to the terminal, and asks for confirmation before saving files to `output/`.

## Project structure

| File          | Purpose                                                                                                                              |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `agents.py`   | Research agent (web search) and approval agent (file-saving), built with `langchain.agents.create_agent` on `ChatGoogleGenerativeAI` |
| `chains.py`   | Blog/tweet/LinkedIn generation chains (parallel) + SEO/heading/meta chains (sequential)                                              |
| `tools.py`    | `web_search` (Tavily) and `save_content_to_files` tools                                                                              |
| `app.py`      | Streamlit UI                                                                                                                         |
| `pipeline.py` | CLI entry point                                                                                                                      |
| `output/`     | Saved generated content (created at runtime)                                                                                         |

## Setup

1. Create a virtual environment and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the project root with your API keys:
   ```
   GOOGLE_API_KEY=your_google_api_key
   TAVILY_API_KEY=your_tavily_api_key
   ```

## Usage

**Web UI:**

```bash
streamlit run app.py
```

**CLI:**

```bash
python pipeline.py
```

## Tech stack

- [LangChain](https://python.langchain.com/) / [LangGraph](https://langchain-ai.github.io/langgraph/) — orchestration and agents
- [Google Gemini](https://ai.google.dev/) (`gemini-2.5-flash-lite`) via `langchain-google-genai` — LLM
- [Tavily](https://tavily.com/) — web search for research
- [Streamlit](https://streamlit.io/) — web UI
