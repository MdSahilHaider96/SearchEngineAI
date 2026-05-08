import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise RuntimeError("GEMINI_API_KEY is required for Gemini-only mode")

MODEL_NAME = "gemini-2.5-flash"

# Model Setup
def get_llm():
    """Initialize LLM only when needed"""
    return ChatGoogleGenerativeAI(
        model=MODEL_NAME,
        temperature=0,
        api_key=gemini_api_key,
    )

# 1. Search Agent Setup

search_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert web researcher. Use your tools to find accurate information."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

class SimpleToolAgent:
    def __init__(self, tool):
        self.tool = tool

    def invoke(self, inputs):
        if hasattr(self.tool, 'run'):
            return {"output": self.tool.run(inputs["input"])}
        return {"output": self.tool.invoke({"input": inputs["input"]})}


def build_search_agent():
    return SimpleToolAgent(web_search)

# 2. Reader Agent Setup
reader_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert data extractor. Use your tools to read specific URLs."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

def build_reader_agent():
    return SimpleToolAgent(scrape_url)

# 3. Writer Chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert assistant that helps users understand the reasons behind events..."),
    ("human", """Write a detailed explanation for the following query: {query}. 
    
Topic: {topic}
Research Gathered: 
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs used for research)

Be Detailed and Analytical in your response. Always cite sources when making claims.""")
])

def get_writer_chain():
    """Get writer chain with lazy-loaded LLM"""
    llm = get_llm()
    return writer_prompt | llm | StrOutputParser()

# 4. Critic Chain

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a critical analyst that evaluates the quality and relevance of research..."),
    ("human", """Evaluate the following research gathered for the query: {query}.

Report to Evaluate: 
{report}

Respond in the following format:
Score: (0-10)
Strengths: 
(List the most reliable and relevant points found)
Weaknesses: 
(Identify gaps, outdated info, or lack of depth)
Areas to Improve: 
(Specify what is missing to make this a perfect report)
Recommendations: 
(Suggest specific search terms or URLs to explore next)
One-line Verdict: 
(A single, high-level summary of the research quality)""")
])

def get_critic_chain():
    """Get critic chain with lazy-loaded LLM"""
    llm = get_llm()
    return critic_prompt | llm | StrOutputParser()