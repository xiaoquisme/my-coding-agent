# My Coding Agent

A minimal, interactive CLI coding agent powered by Anthropic's Claude API. It can read, write, edit, and glob files — and run bash commands — all within your project directory.

## Prerequisites

- Python **3.14+**
- An Anthropic API key (or a compatible proxy)

## Setup

```bash
cd my-coding-agent
uv sync
cp .env.example .env  # then edit .env with your API key
```

Your `.env` file should contain:

```env
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_API_URL=https://api.anthropic.com
ANTHROPIC_MODEL=claude-sonnet-4-20250514
```

| Variable | Required | Default |
|---|---|---|
| ANTHROPIC_API_KEY | **Yes** | – |
| ANTHROPIC_API_URL | No | https://api.anthropic.com |
| ANTHROPIC_MODEL | No | claude-sonnet-4-20250514 |

## Usage

```bash
uv run python -m src.entry
```

- Type your question and press **Enter** to send.
- Type **q**, **exit**, or press **Ctrl+C** to quit.
- Type `/clear context` to reset conversation history.

## Available Tools

| Tool | Description |
|---|---|
| bash | Execute a shell command (dangerous commands blocked) |
| read_file | Read a file with optional start/limit |
| write_file | Create or overwrite a file |
| edit_file | Find-and-replace inside a file |
| glob | Find files by pattern (supports `**`) |

All file operations are sandboxed to the current working directory.

## Features

- **Permission gate** — dangerous bash commands are blocked before execution via `src/gate/permission_check.py`
- **Thinking display** — Claude's chain-of-thought reasoning is shown inline as `🧠(Thinking): ...`
- **Context clearing** — type `/clear context` to reset conversation history

## Project Structure

```
my-coding-agent/
├── pyproject.toml
├── uv.lock
├── .env.example
├── .env
└── src/
    ├── __init__.py
    ├── entry.py
    ├── config.py
    ├── tools.py
    └── gate/
        └── permission_check.py
```

## License

MIT
