from config import WORK_DIR

HOOKS = {
    "UserPromptSubmit": [],
    "PreToolUse": [],
    "PostToolUse": [],
    "Stop": []
}


def register_hook(hook_name, hook_func):
    HOOKS[hook_name].append(hook_func)


def trigger_hook(hook_name, *args, **kwargs):
    for hook in HOOKS[hook_name]:
        result = hook(*args, **kwargs)
        if result is not None:
            return result
    return None


def log_hook(block):
    args_preview = str(list(block.input.values())[:2])[:60]
    print(f"\033[90m[HOOK] {block.name}({args_preview})\033[0m")
    return None


def large_output_hook(block, output):
    if len(output) > 100_000:
        print(f"\033[33m[HOOK] ⚠ Large output from {block.name}: {len(str(output))} chars\033[0m")
    return None


def context_inject_hook(query):
    print(f"\033[90m[HOOK] UserPromptSubmit: working in {WORK_DIR} {query}\033[0m")


def summary_hook(messages: list):
    tool_count = 0

    for message in messages:
        if not isinstance(message, dict):
            continue

        content = message.get("content")
        if not isinstance(content, list):
            continue

        for block in content:
            if isinstance(block, dict):
                block_type = block.get("type")
            else:
                block_type = getattr(block, "type", None)

            if block_type == "tool_result":
                tool_count += 1

    print(f"\033[90m[HOOK] Stop: session used {tool_count} tool calls\033[0m")
    return None

register_hook("UserPromptSubmit", context_inject_hook)
register_hook("PreToolUse", log_hook)
register_hook("PostToolUse", large_output_hook)
register_hook("Stop", summary_hook)
