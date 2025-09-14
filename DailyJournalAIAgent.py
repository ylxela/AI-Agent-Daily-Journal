from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_tool_calling_agent, AgentExecutor
from Classes import DailyJournal
from Tools import save_journal, google_task_tool

load_dotenv()

llm = ChatOpenAI(model="gpt-5-nano")

parser = PydanticOutputParser(pydantic_object = DailyJournal)
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
            You are a journaling assistant. The user will give you a journal entry about their day and
            always call `save_journal_to_file` tool to document the key ideas.
            Wrap the output in this format and provide no other text: {format_instructions}

            When calling the `save_journal_to_file` tool, always wrap the input in this format: {format_instructions}
            If the entry contains reminders or tasks, use 'add_task_to_google'.
            """
        ),
        ("placeholder", "{chat_history}"),
        ("human", "{query}"),
        ("placeholder", "{agent_scratchpad}"),
    ]
).partial(format_instructions=parser.get_format_instructions())

tools = [save_journal, google_task_tool]
agent = create_tool_calling_agent(
    llm = llm,
    prompt = prompt,
    tools = tools
)
agent_executor = AgentExecutor(agent=agent, tools = tools, verbose = True)

query = input("How was your day \n")
raw_response = agent_executor.invoke({"query": query})
print(raw_response)