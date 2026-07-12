import os

from dotenv import load_dotenv

load_dotenv()

from agno.agent import Agent
from agno.db.sqlite import SqliteDb

from agno.models.openai import OpenAIChat

from agno.os import AgentOS
from agno.tools.workspace import Workspace


azure_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
azure_api_key = os.getenv("AZURE_OPENAI_API_KEY")

missing_azure_config = [
    name
    for name, value in {
        "AZURE_OPENAI_API_KEY": azure_api_key,
        "AZURE_OPENAI_ENDPOINT": azure_endpoint,
        "AZURE_OPENAI_DEPLOYMENT": azure_deployment,
    }.items()
    if not value
]

if missing_azure_config:
    raise RuntimeError(f"Missing required Azure OpenAI config: {', '.join(missing_azure_config)}")

workbench = Agent(
    name="Workbench",
    model=OpenAIChat(
        id=azure_deployment,
        name="AzureOpenAICompatible",
        provider="Azure",
        api_key=azure_api_key,
        base_url=azure_endpoint.rstrip("/") + "/",
    ),
    markdown=True,
    db=SqliteDb(db_file="workbench.db"),  # session storage
    tools=[Workspace(".")],               # operate in this directory
    enable_agentic_memory=True,           # remembers across sessions
    add_history_to_context=True,          # add past runs to context
    num_history_runs=3,                   # last 3 runs
)

# Serve via AgentOS, get streaming, auth, session isolation, API endpoints
agent_os = AgentOS(agents=[workbench], tracing=True)
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="workbench:app", reload=True)
