# app.py — KeyToPost UI

import json
import re
import streamlit as st

from agents import run_research
from chains import parallel_content_chain, run_seo_chain
from tools import save_content_to_files

st.set_page_config(page_title="KeyToPost — AI Content Pipeline", page_icon="🪶", layout="wide")

st.markdown("""
<style>
.block-container { max-width: 960px; padding-top: 2.5rem; }
.qm-hero {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    padding: 2rem 2.25rem;
    border-radius: 16px;
    color: white;
    margin-bottom: 1.75rem;
}
.qm-hero h1 { margin: 0; font-size: 1.9rem; }
.qm-hero p { margin: 0.4rem 0 0; opacity: 0.9; font-size: 0.95rem; }
.qm-card {
    border: 1px solid rgba(128,128,128,0.2);
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
}
.qm-tweet {
    border: 1px solid rgba(128,128,128,0.25);
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.75rem;
    font-size: 0.95rem;
}
.qm-meta {
    font-style: italic;
    opacity: 0.85;
    border-left: 3px solid #8b5cf6;
    padding-left: 0.75rem;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="qm-hero">
  <h1>🪶 KeyToPost</h1>
  <p>Turn one keyword into a researched blog post, tweet thread, LinkedIn post, and SEO metadata.</p>
</div>
""", unsafe_allow_html=True)

if "result" not in st.session_state:
    st.session_state.result = None
if "saved_message" not in st.session_state:
    st.session_state.saved_message = None

with st.form("pipeline_form"):
    col1, col2 = st.columns([4, 1])
    with col1:
        keyword = st.text_input("Keyword", placeholder="e.g. remote team productivity", label_visibility="collapsed")
    with col2:
        submitted = st.form_submit_button("✨ Generate", use_container_width=True)

if submitted:
    if not keyword.strip():
        st.warning("Enter a keyword first.")
    else:
        st.session_state.saved_message = None
        progress = st.progress(0, text="Starting pipeline...")

        progress.progress(10, text="Research")
        research = run_research(keyword)

        progress.progress(40, text="Content Generation")
        content = parallel_content_chain.invoke({"keyword": keyword, "research": research})

        progress.progress(75, text="SEO Optimization")
        seo_result = run_seo_chain({"keyword": keyword, "blog": content["blog"]})

        progress.progress(100, text="Finalizing")
        st.session_state.result = {
            "keyword": keyword,
            "research": research,
            "tweets": content["tweet"],
            "linkedin": content["linkedin"],
            "blog": seo_result["seo_optimized_blog"],
            "meta_description": seo_result["meta_description"],
        }
        progress.empty()

result = st.session_state.result

if result:
    st.success(f"Content ready for **{result['keyword']}**")

    with st.expander("🔍 Research brief"):
        st.markdown(result["research"])

    tab_blog, tab_tweets, tab_linkedin, tab_seo = st.tabs(["📝 Blog", "🐦 Tweets", "💼 LinkedIn", "🔎 SEO"])

    with tab_blog:
        st.markdown(f'<div class="qm-card">{result["blog"]}</div>', unsafe_allow_html=True)

    with tab_tweets:
        for i, t in enumerate(result["tweets"], 1):
            st.markdown(f'<div class="qm-tweet"><b>Tweet {i}</b><br>{t}</div>', unsafe_allow_html=True)

    with tab_linkedin:
        st.markdown(f'<div class="qm-card">{result["linkedin"]}</div>', unsafe_allow_html=True)

    with tab_seo:
        st.markdown("**Meta description**")
        st.markdown(f'<p class="qm-meta">{result["meta_description"]}</p>', unsafe_allow_html=True)

    st.divider()
    st.markdown("**⬇️ Download files**")

    slug = re.sub(r"[^a-z0-9]+", "-", result["keyword"].lower()).strip("-") or "content"
    blog_md = f"---\nmeta_description: {result['meta_description']}\n---\n\n{result['blog']}"
    tweets_txt = "\n\n".join(f"Tweet {i+1}:\n{t}" for i, t in enumerate(result["tweets"]))

    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button("📝 Blog (.md)", blog_md, file_name=f"{slug}-blog.md", use_container_width=True)
    with d2:
        st.download_button("🐦 Tweets (.txt)", tweets_txt, file_name=f"{slug}-tweets.txt", use_container_width=True)
    with d3:
        st.download_button("💼 LinkedIn (.txt)", result["linkedin"], file_name=f"{slug}-linkedin.txt", use_container_width=True)

