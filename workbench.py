import os

from dotenv import load_dotenv

load_dotenv()

from agno.agent import Agent
from agno.db.surrealdb import SurrealDb

from agno.models.openai import OpenAIChat

from agno.os import AgentOS
from agno.skills import LocalSkills, Skills
from agno.tools.mcp import MCPTools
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

surrealdb_url = os.getenv("SURREALDB_URL")
surrealdb_user = os.getenv("SURREALDB_USER")
surrealdb_password = os.getenv("SURREALDB_PASSWORD")
surrealdb_namespace = os.getenv("SURREALDB_NAMESPACE")
surrealdb_database = os.getenv("SURREALDB_DATABASE")
surrealdb_mcp_url = os.getenv("SURREALDB_MCP_URL", "http://127.0.0.1:8080/mcp")

missing_surrealdb_config = [
    name
    for name, value in {
        "SURREALDB_URL": surrealdb_url,
        "SURREALDB_USER": surrealdb_user,
        "SURREALDB_PASSWORD": surrealdb_password,
        "SURREALDB_NAMESPACE": surrealdb_namespace,
        "SURREALDB_DATABASE": surrealdb_database,
    }.items()
    if not value
]

if missing_surrealdb_config:
    raise RuntimeError(f"Missing required SurrealDB config: {', '.join(missing_surrealdb_config)}")


def normalize_surrealdb_url(url: str) -> str:
    return url.removesuffix("/version").rstrip("/")


db = SurrealDb(
    client=None,
    db_url=normalize_surrealdb_url(surrealdb_url),
    db_creds={"username": surrealdb_user, "password": surrealdb_password},
    db_ns=surrealdb_namespace,
    db_db=surrealdb_database,
)
store_skills = Skills(loaders=[LocalSkills("skills")])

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
    db=db,                              # SurrealDB sessions + user memories
    tools=[
        Workspace("."),                 # operate in this directory
        MCPTools(
            url=surrealdb_mcp_url,
            transport="streamable-http",
            tool_name_prefix="surrealdb",
            timeout_seconds=20,
        ),
    ],
    skills=store_skills,
    instructions=[
        "You are a store support agent for the Surreal Deal store.",
        "For store, product, order, customer, cart, wishlist, review, seller, inventory, or sales questions, load the store-support skill and query SurrealDB through the surrealdb MCP tools before answering.",
        "Do not invent store facts. If the database does not return enough information, say what you checked and ask for the missing identifier.",
        "Use minimal personal data and never expose full payment details.",
    ],
    enable_agentic_memory=True,           # remembers across sessions
    add_memories_to_context=True,         # include user memories in responses
    add_history_to_context=True,          # add past runs to context
    enable_user_memories=True,            # user memories are stored in SurrealDB
    num_history_runs=3,                   # last 3 runs
)

# Serve via AgentOS, get streaming, auth, session isolation, API endpoints
agent_os = AgentOS(agents=[workbench], tracing=True)
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="workbench:app", reload=True)
