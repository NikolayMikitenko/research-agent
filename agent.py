from langchain.agents import create_agent
from config import SYSTEM_PROMPT, Settings
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from tools import read_url, web_search, write_report, knowledge_search

settings = Settings()

llm = ChatOpenAI(
        model=settings.openai_lm_model,
        temperature=settings.temperature,
        base_url=settings.openai_api_base,
        api_key=settings.openai_api_key
    )

tools = [read_url, web_search, write_report, knowledge_search]

memory = MemorySaver()

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=memory
)