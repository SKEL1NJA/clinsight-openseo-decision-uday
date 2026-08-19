# Clinsight Content Engine × OpenSEO — Integration Decision

A buy-vs-build evaluation: should Clinsight's Content Engine integrate [OpenSEO](https://openseo.so) as its SEO data layer, and if so, how? This repo contains the decision document, the reasoning behind it, and hands-on validation of the proposed integration path.

## The Task

Clinsight's Content Engine is an in-house AI content and SEO operations platform for healthcare/clinic clients — it generates and publishes articles across a network of ~12 sites, tracks AI bot crawl activity, monitors AI-assistant visibility, and automates LinkedIn/Reddit distribution.

OpenSEO is an open-source, MIT-licensed SEO data platform (keyword research, domain overview, backlinks, rank tracking, site audits) built on DataForSEO, with a full MCP interface for AI agents.

The brief: decide whether to integrate OpenSEO into Content Engine, replace parts of Content Engine with it, or leave things as-is — and back that decision with more than architecture reasoning.

## Decision Summary

| | |
|---|---|
| **Integrate OpenSEO?** | Yes — as the SEO *data* layer only |
| **Scrap Content Engine?** | No — its content pipeline, site network, and automation have no equivalent in OpenSEO |
| **Hosting** | Self-host, not the hosted $10/mo tier |

Full reasoning, a feature-overlap comparison table, and effort estimates are in [`Integration Decision - Uday Khanna.docx`](./Integration Decision - Uday Khanna.docx).

**Why integrate, not replace:** OpenSEO and Content Engine barely compete. OpenSEO is a *data layer* (keyword/backlink/rank/audit numbers). Content Engine is an *operations layer* (generate → publish → distribute → monitor across a site network). Almost nothing needs to be replaced on the operations side — but OpenSEO fills real gaps Content Engine currently has no visibility into (backlinks, domain overview, rank tracking, site audits).

## What I Actually Built

Rather than stopping at a written recommendation, I validated the proposed integration mechanism end-to-end:

1. **Self-hosted OpenSEO locally via Docker**, configured with a real DataForSEO API key — confirming the self-hosting path works exactly as documented, at zero application cost.
2. **Live-tested OpenSEO's free Backlink Checker** against `heyclincy.com` (one of Content Engine's actual network sites) and surfaced a real finding: a backlink profile dominated by PBN-style link-selling domains — a risk signal Content Engine's current dashboard has no way to detect.
3. **Diagnosed a real account-provisioning gap** with DataForSEO: accounts without available phone verification are blocked from both the Live API and the normally-free Sandbox, with a $50 minimum top-up as the only offered path forward.
4. **Wrote a working MCP client from scratch** (`mcp_test.py`) using Anthropic's open-source `mcp` SDK, connected to the self-hosted OpenSEO instance, discovered all 32 tools it exposes, and executed a live tool call — the exact mechanism Content Engine's agentic pipeline would use to consume OpenSEO's data.

````python
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

async with streamable_http_client(MCP_URL) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = await session.list_tools()      # -> 32 tools
        result = await session.call_tool("whoami", {})
````

Full write-up of each step, including screenshots, is in the "What I Actually Built" section of the decision document.

## Repo Contents

````
├── Integration Decision - Uday Khanna.docx   # Full decision doc: comparison, recommendation, evidence
├── mcp_test.py                                 # MCP client — connects to OpenSEO, lists & calls tools
├── test_sandbox.py                             # Direct DataForSEO Sandbox API test (diagnostic script)
└── README.md
````

## Tech Used

* **Docker / Docker Compose** — self-hosting OpenSEO
* **Python** — `mcp` SDK (MCP client), `requests` (direct API testing)
* **DataForSEO API** — the data provider underneath OpenSEO
* **MCP (Model Context Protocol)** — the agent-tool interface OpenSEO exposes

## Assumptions & What I'd Verify With Direct Access

This evaluation was done without access to the live Content Engine system — based on a walkthrough recording and internal documentation only. Before committing engineering time, I'd want to:

* Confirm Content Engine's "Pipeline" writer engine is genuinely agentic/tool-calling (inferred from its use of Exa mid-pipeline)
* Run a side-by-side of Content Engine's existing AI Visibility feature against OpenSEO's equivalent, since they appear close to feature-parity
* Re-test live keyword research once DataForSEO account verification is resolved
