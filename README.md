# Agno SurrealDB POC

A proof-of-concept implementation integrating [Agno](https://github.com/agno-agi/agno) agents with [SurrealDB](https://surrealdb.com/) as a backend database, using the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) for seamless agent-database communication.

## Project Overview

This project demonstrates how to build an AI agent system that:
- Uses Azure OpenAI models for intelligent reasoning
- Connects to SurrealDB for persistent data storage and retrieval
- Exposes SurrealDB operations through MCP tools
- Implements domain-specific skills (e.g., ecommerce store support)
- Manages complex workflows with multi-step queries and business logic

## Project Structure

```
agno-surrealdb-poc/
├── README.md                      # This file
├── mcp.json                        # MCP server configuration
├── start-surrealdb-mcp.sh         # Docker startup script for SurrealDB MCP server
├── workbench.py                   # Main agent workbench application
└── skills/
    └── store-support/
        ├── SKILL.md               # Ecommerce store support skill definition
        └── references/
            └── store-schema-and-queries.md  # Database schema and query examples
```

## Prerequisites

- Python 3.12+
- Docker (for running SurrealDB MCP server)
- uv (Python package installer)
- Azure OpenAI API credentials
- SurrealDB instance (local or cloud)

## Environment Setup

Create a `.env` file in the project root with the following variables:

### Azure OpenAI Configuration
```env
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=your-deployment-name
```

### SurrealDB Configuration
```env
SURREALDB_URL=http://localhost:8000
SURREALDB_USER=root
SURREALDB_PASSWORD=root
SURREALDB_NAMESPACE=demo
SURREALDB_DATABASE=surreal_deal_store
SURREALDB_MCP_URL=http://127.0.0.1:8080/mcp
SURREALDB_MCP_PORT=8080
```

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Abhid14/agno-surrealdb-poc.git
   cd agno-surrealdb-poc
   ```

2. **Set up Python environment and install dependencies**
   
   Using uv (recommended):
   ```bash
   uv venv --python 3.14
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```
   
   Install dependencies with one-liner:
   ```bash
   uv pip install -U 'agno[os]' python-dotenv
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

## Usage

### Start SurrealDB MCP Server

Run the startup script to launch the SurrealDB MCP server in Docker:

```bash
./start-surrealdb-mcp.sh
```

This script:
- Loads environment variables from `.env`
- Validates required SurrealDB configuration
- Starts the SurrealDB MCP server Docker container
- Exposes the MCP endpoint at `http://127.0.0.1:8080/mcp`

### Run the Agent Workbench

#### As a Service (AgentOS)

The workbench is configured to run as a service with AgentOS, providing:
- Session storage and conversation history
- Persistent memory across sessions
- Tracing and monitoring
- REST API endpoints
- JWT-based authentication

Start the service:

```bash
python workbench.py
```

The AgentOS server will start at `http://localhost:7777`.

#### Connect via AgentOS UI

1. Open [os.agno.com](https://os.agno.com) in your browser
2. Sign in with your account
3. Click **"Connect OS"**
4. Select **"Local"** and enter your endpoint: `http://localhost:7777`
5. Name it "Local AgentOS" and click **"Connect"**
6. Navigate to **Chat** and start querying your store agent

You can also:
- View **Sessions** to inspect past conversations
- Check **Traces** for detailed execution logs
- Monitor agent performance and memory

#### View API Documentation

Access the OpenAPI documentation at: `http://localhost:7777/docs`

The workbench initializes:
- Azure OpenAI chat model
- Agno Agent with SurrealDB skills
- MCP tools for database access
- LocalSkills and Workspace tools

## Key Components

### MCP Configuration (`mcp.json`)

Defines the SurrealDB MCP server that agents can connect to:
- Runs via `start-surrealdb-mcp.sh`
- Provides database query tools
- Integrates with the Agno framework

### Store Support Skill (`skills/store-support/SKILL.md`)

Specialized skill for ecommerce operations including:
- Product discovery and recommendations
- Order status and history
- Customer context and profiles
- Shopping carts and wishlists
- Reviews and seller information
- Inventory and sales analytics

**Database Context:**
- Namespace: `demo`
- Database: `surreal_deal_store`

### Available Tools

Through the store-support skill, agents can access:
- `surrealdb_query` - Execute SurrealQL queries
- `surrealdb_select` - Retrieve records by ID or criteria
- `surrealdb_create` - Create new records
- `surrealdb_update` - Update existing records
- `surrealdb_delete` - Delete records
- `surrealdb_upsert` - Insert or update records
- `surrealdb_insert` - Insert batch records
- `surrealdb_relate` - Create relationships between records
- Database management tools (namespaces, databases)

## SurrealQL Schema

The store database uses relation tables to model ecommerce workflows:

- **`order`** - Links person → product with status, quantity, price, variants, timestamps
- **`cart`** - Links person → product with selected variants
- **`wishlist`** - Links person → product with optional deletion time
- **`review`** - Links person → product with rating and text
- **`product_sku`** - Links product → product variants with size, colour, quantity

See `skills/store-support/references/store-schema-and-queries.md` for detailed schema and example queries.

## Development

### Adding New Skills

1. Create a new directory under `skills/`
2. Add a `SKILL.md` file with:
   - Metadata (name, description, allowed tools)
   - Usage guidelines
   - Operating rules
   - Required workflows
3. Create reference documentation in `references/`

### Extending Agent Capabilities

Edit `workbench.py` to:
- Add new skills via `LocalSkills`
- Register additional tools
- Configure agent parameters
- Modify model settings

## Troubleshooting

### Missing SurrealDB Configuration

If queries fail with namespace/database errors:
1. Verify `.env` variables are set correctly
2. The skill automatically calls `surrealdb_use_namespace` and `surrealdb_use_database`
3. Check SurrealDB MCP server is running on the configured endpoint

### Azure OpenAI Errors

- Verify `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, and `AZURE_OPENAI_DEPLOYMENT` are correct
- Confirm your Azure OpenAI resource is accessible
- Check API quota and rate limits

### Docker Issues

- Ensure Docker daemon is running
- Check Docker image `surrealdb/surrealmcp:latest` is pulled
- Verify port `8080` is not in use

## Resources

- [Agno Documentation](https://github.com/agno-agi/agno)
- [SurrealDB Documentation](https://docs.surrealdb.com/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [SurrealDB MCP](https://github.com/surrealdb/surrealmcp)