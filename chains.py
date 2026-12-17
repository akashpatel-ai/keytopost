from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.runnables import RunnableParallel, RunnableLambda
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv

load_dotenv()

# model setup
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")


# SEO output model
class SEOOutput(BaseModel):
    blog_with_headings: str
    seo_optimized_blog: str
    meta_description: str
    focus_keyword: str
    secondary_keywords: List[str]


# ── Parallel content generation ──────────────────────────────────────────────

# Blog Chain ──────────────────────────────────────────────

blog_prompt = ChatPromptTemplate.from_template("""
You are a content writer. Write a compelling 1000-word blog post on: {keyword}

Use these research angles and facts:
{research}

Requirements:
- Start with a strong hook
- Use H2 headings for sections (## Heading)
- Include practical examples
- End with a clear CTA
- Do NOT add a meta description yet

Write the blog post now:
""")


# Tweet Chain ──────────────────────────────────────────────

tweets_prompt = ChatPromptTemplate.from_template("""
Write a Twitter/X thread of exactly 3 tweets about: {keyword}

Research context:
{research}

Rules:
- Each tweet under 280 characters
- Tweet 1: hook / surprising stat
- Tweet 2: key insight or tip
- Tweet 3: CTA or takeaway
- Separate tweets with "---"
- No hashtag spam (max 2 per tweet)

Thread:
""")

# Linkedin post Chain ──────────────────────────────────────────────

linkedin_prompt = ChatPromptTemplate.from_template("""
Write a LinkedIn post about: {keyword}

Research context:
{research}

Requirements:
- 150-250 words
- Professional but conversational tone
- Opens with a bold first line (no "I am excited to share")
- Uses line breaks for readability (short paragraphs)
- Ends with a question to drive comments
- 3-5 relevant hashtags at the end

LinkedIn post:
""")

# Add heading Chain ──────────────────────────────────────────────

add_headings_prompt = ChatPromptTemplate.from_template("""
Review this blog post and improve the H2 headings to be more SEO-friendly and descriptive.
Keep all content — only refine/replace headings where needed.

Keyword: {keyword}
Blog post:
{blog}

Return the full blog post with improved headings:
""")


# Seo Optimize Chain ──────────────────────────────────────────────

seo_optimize_prompt = ChatPromptTemplate.from_template("""
You are an SEO expert. Review this blog post and make targeted SEO improvements:
- Ensure the focus keyword "{keyword}" appears naturally in the first 100 words
- Add keyword variations where it sounds natural (don't keyword-stuff)
- Ensure internal linking anchors (use [link text] placeholder where relevant)
- Keep all existing content and headings

Blog post:
{blog_with_headings}

Return the SEO-optimized blog post:
""")

# Meta Chain ──────────────────────────────────────────────

meta_prompt = ChatPromptTemplate.from_template("""
Write an SEO meta description for a blog post about "{keyword}".
Rules: 150-160 characters, includes keyword, compelling, ends with a subtle CTA.
Return ONLY the meta description text, nothing else.

Blog excerpt:
{seo_optimized_blog}
""")


blog_chain = blog_prompt | llm | StrOutputParser()
tweets_chain = (
    tweets_prompt
    | llm
    | StrOutputParser()
    | RunnableLambda(lambda s: [t.strip() for t in s.split("---") if t.strip()])
)
linkedin_chain = linkedin_prompt | llm | StrOutputParser()
seo_optimize_chain = seo_optimize_prompt | llm | StrOutputParser()
meta_chain = meta_prompt | llm | StrOutputParser()
add_headings_chain = add_headings_prompt | llm | StrOutputParser()

parallel_content_chain = RunnableParallel(
    blog=blog_chain, tweet=tweets_chain, linkedin=linkedin_chain
)


def run_seo_chain(inputs: dict) -> dict:
    """Sequential SEO steps — each step feeds the next."""
    blog_with_headings = add_headings_chain.invoke(
        {
            "keyword": inputs["keyword"],
            "blog": inputs["blog"],
        }
    )
    seo_optimized_blog = seo_optimize_chain.invoke(
        {
            "keyword": inputs["keyword"],
            "blog_with_headings": blog_with_headings,
        }
    )
    meta_description = meta_chain.invoke(
        {
            "keyword": inputs["keyword"],
            "seo_optimized_blog": seo_optimized_blog[:500],
        }
    )
    return {
        **inputs,
        "blog_with_headings": blog_with_headings,
        "seo_optimized_blog": seo_optimized_blog,
        "meta_description": meta_description.strip(),
    }
