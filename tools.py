from langchain.tools import tool
from tavily import TavilyClient
import os
from dotenv import load_dotenv
load_dotenv()
from pathlib import Path
import json, re


tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

@tool
def web_search(query : str) -> str:
    """Search the web for recent and reliable information on a topic . Returns Titles , URLs and snippets."""
    results = tavily.search(query=query,max_results=5)

    out = []

    for r in results['results']:
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )
    
    return "\n----\n".join(out)

@tool
def save_content_to_files(content_json: str) -> str:
    """
    Save all generated content to files.
    Expects a JSON string with keys: blog, tweets, linkedin, meta_description, keyword.
    Returns a summary of files saved.
    """
    try:
        data = json.loads(content_json)
    except json.JSONDecodeError:
        return "ERROR: Invalid JSON passed to save tool."

    keyword_slug = re.sub(r"[^a-z0-9]+", "-", data.get("keyword", "content").lower())
    saved = []

    # Blog post as markdown
    blog_path = OUTPUT_DIR / f"{keyword_slug}-blog.md"
    blog_path.write_text(
        f"---\nmeta_description: {data.get('meta_description', '')}\n---\n\n"
        + data.get("blog", ""),
        encoding="utf-8"
    )
    saved.append(str(blog_path))

    # Tweets as numbered list
    tweets_path = OUTPUT_DIR / f"{keyword_slug}-tweets.txt"
    tweets = data.get("tweets", [])
    tweets_path.write_text(
        "\n\n".join([f"Tweet {i+1}:\n{t}" for i, t in enumerate(tweets)]),
        encoding="utf-8"
    )
    saved.append(str(tweets_path))

    # LinkedIn post
    li_path = OUTPUT_DIR / f"{keyword_slug}-linkedin.txt"
    li_path.write_text(data.get("linkedin", ""), encoding="utf-8")
    saved.append(str(li_path))

    return f"Saved {len(saved)} files:\n" + "\n".join(f"  - {f}" for f in saved)
