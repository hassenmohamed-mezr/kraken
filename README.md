# Kraken

A conversational layer on top of an ERP system. The user states what they want in Egyptian Arabic or English. Kraken runs a permitted, deterministic tool, and shows a preview before it changes anything.

**Status:** foundation. The structure, the permission rules and the first Odoo connection exist. The chat, the agent and the tools are not built yet.

New to the team? Start with [the GitHub guide (Arabic)](docs/github-guide-ar.md).

## Documents

| Document | Answers |
| --- | --- |
| [Requirements (SRS)](docs/1-requirements-srs.pdf) | What the system must do |
| [Design (SDS)](docs/2-design-sds.pdf) | How it is built |
| [Test and evaluation plan](docs/3-test-and-evaluation-plan.pdf) | How we prove that it works |
| [GitHub guide (Arabic)](docs/github-guide-ar.md) | How the team works on this repository |

## Structure

| Folder | Contents | Team |
| --- | --- | --- |
| `apps/head` | Session gate, router, agent, LLM gateway | AI |
| `apps/tools` | MCP tools, write coordinator, audit | AI |
| `apps/web` | Chat interface | To be decided |
| `packages/adapters` | Odoo and mock adapters | AI |
| `packages/contracts` | Shared permissions and error codes | Both, changed only with the leader |
| `odoo/addons/kraken_bridge` | Odoo module used by Kraken | ERP |
| `eval` | Request set and experiment | Both |
| `infra` | Docker files | Leader |

## Run the tests

Install [uv](https://docs.astral.sh/uv/), then:

```bash
uv sync
uv run pytest
uv run ruff check .
```

## Run the services

Install Docker Desktop, then:

```bash
cp .env.example .env        # then change the passwords
docker compose --env-file .env -f infra/compose.yaml up --build
```

Odoo opens at http://localhost:8069 and Kraken Head at http://localhost:8000/health.

## Check the connection to Odoo

1. Open Odoo and create a database named `kraken`.
2. Install the **Kraken Bridge** app. Turn on developer mode, choose *Update Apps List*, and clear the *Apps* filter if it does not appear.
3. Create a user with a sales role. Sign in as that user and create an API key in the account security settings.
4. Run `python scripts/check_odoo.py --db kraken --key THE_KEY`.

It should print the name of that user, not the administrator.
