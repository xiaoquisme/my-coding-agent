# AGENT.md

Instructions for AI coding agents working on this repository.

## Project Overview

`my-coding-agent` is a minimal, interactive CLI coding agent powered by Anthropic's Claude API. It provides an agent loop with tool calling (bash, read_file, write_file, edit_file, glob), a hook system for lifecycle events, and a permission gate for safety.

## Build & Run

```bash
# Install dependencies
uv sync

# Run the agent
uv run python -m src.entry
```

## Testing

```bash
uv run pytest src/tests/
```

## Architecture

```
src/
├── entry.py       # Entry point: CLI loop + agent_loop() core
├── config.py      # Env config (API key, URL, model, WORK_DIR)
├── tools.py       # Tool implementations + tool schemas for Claude
├── hooks/
│   └── hooks.py   # Lifecycle hook system (register/trigger hooks)
├── gate/
│   └── permission_check.py  # Safety gate: deny list + permission rules
└── tests/
    └── test_entry.py
```

### Key Patterns

1. **Agent Loop** (`entry.py`): The `agent_loop()` function runs the core conversation loop — it sends messages to Claude, processes tool_use blocks (with hooks and permission checks), and returns the final text response.

2. **Hook System** (`hooks/hooks.py`): Four hook points (`UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`). Hooks can intercept/modify behavior. Register hooks via `register_hook(name, callback)`. A hook returning a non-None value at `PreToolUse` short-circuits the tool call.

3. **Permission Gate** (`gate/permission_check.py`): Two-layer safety:
   - Deny list for dangerous bash patterns (`rm -rf /`, `sudo`, etc.)
   - Rule-based checks (out-of-workspace writes, dangerous commands)
   - When a rule matches, the user is prompted to allow/deny.

4. **Tool Handlers** (`tools.py`): Each tool has a handler function and a JSON schema definition. All file operations are sandboxed to `WORK_DIR` using `safe_path()`.

## Code Style

- Python 3.14+, type hints encouraged.
- Keep the code minimal — this is a small, focused project.
- Hook callbacks receive specific arguments per hook point (see existing hooks for reference).
