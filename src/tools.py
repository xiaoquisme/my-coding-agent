import string
import subprocess

from src.config import WOEK_DIR


def run_bash(command: str):
    dangerous = ["rm -rf /", "sudo", "shutdown", "reboot", "> /dev/"]
    if any(d in command for d in dangerous):
        return "Error: dangerous command"
    try:
        r = subprocess.run(command,
                           shell=True,
                           capture_output=True,
                           timeout=120,
                           text=True)
        out = (r.stdout + r.stderr).strip()
        return out[:5000] if out else "Error: command timeout"
    except Exception as e:
        return f"Error: {e}"


def safe_path(path: str):
    path = (WOEK_DIR / path).resolve()
    if not path.is_relative_to(WOEK_DIR):
        raise ValueError("Path is outside of working directory")
    return path


def run_read(path: str, start: int | None = 0, limit: int | None = None):
    try:
        lines = safe_path(path).read_text().splitlines()
        if start:
            lines = lines[start:]
        if limit and limit < len(lines):
            lines = lines[:limit] + [f"...({len(lines) - limit} lines more)"]
        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"


def run_write(path: str, content: str):
    try:
        file_path = safe_path(path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content)
        return f"File written to {file_path}";
    except Exception as e:
        return f"Error: {e}"


def run_edit(path: str, old_text: str, new_text: str):
    try:
        file_path = safe_path(path)
        file_content = file_path.read_text()
        if old_text not in file_content:
            return f"Error: {old_text} not found in file"
        file_path.write_text(file_content.replace(old_text, new_text))
        return f"File edited successfully"
    except Exception as e:
        return f"Error: {e}"


def run_glob(pattern: str):
    import glob as g
    try:
        results = []
        for match in g.glob(pattern, root_dir=WOEK_DIR, recursive=True):
            if (WOEK_DIR / match).resolve().is_relative_to(WOEK_DIR):
                results.append(match)
        return "\n".join(results) if results else "(no matches)"
    except Exception as e:
        return f"Error: {e}"


def tool_handlers():
    return {
        "bash": run_bash,
        "read_file": run_read,
        "write_file": run_write,
        "edit_file": run_edit,
        "glob": run_glob,

    }


def get_tools():
    return [
        {
            "name": "bash",
            "description": "Run a bash command",
            "input_schema":
                {
                    "type": "object",
                    "properties": {"command": {"type": "string"}},
                    "required": ["command"]
                }
        },
        {
            "name": "read_file",
            "description": "Read a file",
            "input_schema":
                {
                    "type": "object",
                    "properties": {"path": {"type": "string"}, "start": {"type": "integer"},
                                   "limit": {"type": "integer"}},
                    "required": ["path"]
                }
        },
        {
            "name": "write_file",
            "description": "Write to a file",
            "input_schema":
                {
                    "type": "object",
                    "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                    "required": ["path", "content"]
                }
        },
        {
            "name": "edit_file",
            "description": "Edit a file",
            "input_schema":
                {
                    "type": "object",
                    "properties": {"path": {"type": "string"}, "old_text": {"type": "string"},
                                   "new_text": {"type": "string"}},
                    "required": ["path", "old_text", "new_text"]
                }
        },
        {
            "name": "glob",
            "description": "Glob files",
            "input_schema":
                {
                    "type": "object",
                    "properties": {"pattern": {"type": "string"}},
                    "required": ["pattern"]
                }
        }
    ]
