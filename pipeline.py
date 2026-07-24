# pipeline.py

from agents import run_research, approval_agent
from chains import parallel_content_chain, run_seo_chain
from tools import save_content_to_files          # ← import tool directly
import json

def run_pipeline(keyword: str):
    print(f"\n{'='*60}")
    print(f"  Content Pipeline: '{keyword}'")
    print(f"{'='*60}\n")

    # ── Step 1: Research ──────────────────────────────────────
    print("Step 1/4  Researching trending angles...")
    research = run_research(keyword)
    print(f"\nResearch brief:\n{research[:400]}...\n")

    # ── Step 2: Parallel content generation ──────────────────
    print("Step 2/4  Generating content (parallel)...")
    content = parallel_content_chain.invoke({
        "keyword": keyword,
        "research": research,
    })
    print(f"  ✓ Blog: {len(content['blog'])} chars")
    print(f"  ✓ Tweets: {len(content['tweet'])} tweets")
    print(f"  ✓ LinkedIn: {len(content['linkedin'])} chars\n")

    # ── Step 3: SEO chain ─────────────────────────────────────
    print("Step 3/4  Running SEO chain...")
    seo_result = run_seo_chain({
        "keyword": keyword,
        "blog": content["blog"],
    })
    print(f"  ✓ Meta: {seo_result['meta_description']}\n")

    # ── Step 4: Preview ───────────────────────────────────────
    print("Step 4/4  Preview\n")
    print("=" * 60)
    print(f"\nBLOG POST (first 400 chars):\n{seo_result['seo_optimized_blog'][:400]}...\n")
    print(f"TWEETS:")
    for i, t in enumerate(content["tweet"], 1):
        print(f"  [{i}] {t}\n")
    print(f"LINKEDIN (first 200 chars):\n{content['linkedin'][:200]}...\n")
    print(f"META DESCRIPTION:\n{seo_result['meta_description']}\n")
    print("=" * 60)

    # ── Step 5: Approval — plain Python, no agent ─────────────
    user_input = input("\nSave all files? (yes / no): ").strip().lower()

    if user_input in ("yes", "y"):
        payload = json.dumps({
            "keyword": keyword,
            "blog": seo_result["seo_optimized_blog"],
            "tweets": content["tweet"],
            "linkedin": content["linkedin"],
            "meta_description": seo_result["meta_description"],
        })
        result = save_content_to_files.invoke(payload)   # ← call tool directly
        print(f"\n✓ {result}")
    else:
        print("\n✗ Content discarded. Nothing saved.")

    print("\nPipeline complete.")

if __name__ == "__main__":
    keyword = input("Enter your keyword: ").strip()
    run_pipeline(keyword)