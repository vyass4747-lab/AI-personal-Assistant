# ALma — Personal AI Assistant

> A voice-enabled, multi-agent AI assistant designed to research, plan, remember, and assist with everyday tasks through intelligent tool usage.

## Overview

ALma is a personal AI assistant project focused on building a modular, tool-enabled and multi-agent AI system.

The goal is to create an assistant that can understand user requests, decide how to handle them, use external tools when necessary, maintain useful context, and perform tasks with appropriate user permissions.

Rather than building a simple chatbot, ALma aims to combine LLMs, specialized agents, tools, memory, and voice interaction into one extensible system.

## Vision

ALma is being designed around five core capabilities:

- **Intelligence:** Understand user requests and determine the appropriate course of action.
- **Research:** Search the web and extract information from online sources.
- **Planning:** Break complex requests into smaller, actionable steps.
- **Memory:** Store and retrieve useful user-specific information.
- **Interaction:** Support both text-based and voice-based communication.

## Core Architecture

ALma is planned around the following components:

### 1. Orchestration Layer

The central decision-making component of ALma.

Responsibilities:
- Understand incoming user requests.
- Decide whether a direct LLM response is sufficient.
- Select and invoke appropriate tools or specialized agents.
- Manage tool execution and results.
- Coordinate multi-step workflows.
- Handle errors and approval requirements.

**Status:** Planned

### 2. Specialized Agents

Agents will handle specific categories of tasks.

| Agent | Responsibility |
|---|---|
| Research Agent | Web research, information extraction and summarization |
| Planning Agent | Task breakdown, planning and organization |
| Coding Agent | Coding assistance, debugging and technical tasks |

**Status:** Planned

### 3. Tool Layer

Tools provide ALma with the ability to interact with external services and user data.

| Tool | Purpose | Status |
|---|---|---|
| Web Search | Search the internet using Tavily | Initial implementation |
| Web Page Reader | Fetch webpages and extract readable content | Initial implementation |
| File Reader | Read and process user-provided documents | Planned |
| Memory Store | Save useful information | Planned |
| Memory Retrieve | Retrieve stored information | Planned |
| Email Integration | Interact with email services | Planned |
| Calendar Integration | Manage calendar-related tasks | Planned |

Tools will be developed as reusable components and integrated into the orchestration layer.

### 4. Memory System

ALma will maintain different types of memory:

- **Short-term memory:** Context from the current conversation or workflow.
- **Long-term memory:** Useful user preferences, facts and previously stored information.

The planned memory system will use persistent storage and retrieval mechanisms.

### 5. Voice Interface

The planned voice interaction pipeline:

1. Capture user audio through a microphone.
2. Convert speech into text using Faster-Whisper.
3. Process the request through the AI system.
4. Generate a response using an LLM.
5. Convert the response into speech using Edge TTS.

Text interaction will also be supported.

## Technology Stack

| Area | Technology |
|---|---|
| Programming Language | Python |
| Package & Environment Management | uv |
| LLM Provider | Groq (initial provider) |
| LLM Integration | LangChain |
| Agent Orchestration | LangGraph |
| Web Search | Tavily |
| Web Scraping | Requests, BeautifulSoup |
| Speech-to-Text | Faster-Whisper |
| Text-to-Speech | Edge TTS |
| Backend API | FastAPI |
| Database | PostgreSQL |
| Future Persistence Layer | SQLAlchemy |
| Testing | pytest |

Some technologies are planned and have not yet been integrated.

## Project Structure

The project structure will evolve as development progresses.

```text
ALma/
│
├── src/
│   └── alma/
│       ├── agents/
│       │
│       ├── backend/
│       │
│       ├── memory/
│       │
│       ├── tools/
│       │   ├── web_search_tool.py
│       │   ├── web_reader_tool.py
│       │   ├── file_reader_tool.py
│       │   ├── memory/
│       │   └── integrations/
│       │
│       └── voice/
│
├── tests/
├── docs/
├── .env
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Development Roadmap

Development will follow an incremental approach:

### Phase 1 — Foundation & Tool Development
- [x] Set up Python development environment using uv.
- [x] Integrate Tavily Web Search.
- [x] Implement initial Web Page Reader.
- [ ] Add automated tests for existing tools.
- [ ] Implement File Reader.
- [ ] Implement Memory Store and Memory Retrieve.
- [ ] Explore Email and Calendar integrations.

### Phase 2 — Orchestration Layer
- [ ] Integrate LLM with available tools.
- [ ] Implement tool-calling execution loop.
- [ ] Handle tool results and errors.
- [ ] Implement request routing.
- [ ] Introduce LangGraph-based orchestration.

### Phase 3 — Specialized Agents
- [ ] Build Research Agent.
- [ ] Build Planning Agent.
- [ ] Explore Coding Agent.
- [ ] Integrate specialized agents with the orchestrator.

### Phase 4 — Memory & Persistence
- [ ] Design short-term and long-term memory.
- [ ] Integrate PostgreSQL.
- [ ] Implement persistent memory operations.
- [ ] Explore RAG for document-based knowledge retrieval.

### Phase 5 — Voice Interface
- [ ] Integrate Faster-Whisper.
- [ ] Implement microphone input.
- [ ] Integrate Edge TTS.
- [ ] Connect voice interaction with the orchestration layer.

### Phase 6 — Backend & Application
- [ ] Build FastAPI backend.
- [ ] Connect the assistant to a frontend.
- [ ] Add authentication and user-specific data isolation.
- [ ] Improve reliability, observability and performance.

## Engineering Principles

ALma will be developed with the following principles:

1. **Modularity:** Keep agents, tools, memory and backend components independently maintainable.
2. **Separation of Concerns:** Each component should have a clearly defined responsibility.
3. **Reliability:** Validate inputs, handle failures and test important functionality.
4. **Security:** Restrict sensitive operations and avoid unrestricted access to files, databases or system commands.
5. **Human Approval:** Require explicit approval before sensitive real-world actions.
6. **Incremental Development:** Build, test, stabilize and document components before integrating them.
7. **Maintainability:** Prefer understandable and maintainable code over unnecessary complexity.

## Security & Permissions

ALma is intended to interact with external services and potentially sensitive user data.

Security considerations include:

- Protect API keys using environment variables.
- Never commit `.env` files or credentials.
- Validate external URLs before fetching webpages.
- Restrict access to private resources.
- Apply appropriate authentication and authorization.
- Require user confirmation before sensitive actions such as sending emails or making external changes.

## Development Workflow

The development process follows:

**Understand → Design → Implement → Test → Review → Document**

Every major component should be tested independently before being integrated into the larger system.

## Project Status

ALma is currently in its early development stage.

The initial web research tools have been implemented, and development is progressing toward the reusable tool layer and orchestration system.

The project is actively evolving. Features listed under the roadmap are planned, not necessarily implemented.

## Long-Term Goal

The long-term goal is to build ALma into a reliable, extensible personal AI assistant that combines conversational intelligence, multi-agent coordination, external tools, persistent memory, and voice interaction.

**Built with Python, curiosity, and a focus on engineering fundamentals.**