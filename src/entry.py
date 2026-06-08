import os

from anthropic import Anthropic
from anthropic.types import Message

from config import WORK_DIR
from hooks.hooks import trigger_hook
from src.config import API_KEY, BASE_URL, MODEL
from src.gate.permission_check import check_permission
from src.tools import get_tools, tool_handlers

client = Anthropic(
    api_key=API_KEY,
    base_url=BASE_URL,
)

def get_default_system_prompt()->str:
    return f"You are a coding agent at {os.getcwd()}. Use bash to solve tasks. Act, don't explain."

def get_system_prompt()->str:
    if (WORK_DIR/"AGENT.md").exists():
        return (WORK_DIR/"AGENT.md").read_text()
    return get_default_system_prompt()


def agent_loop(message:list):
    while True:
        response: Message = client.messages.create(
            model=MODEL,
            max_tokens=1000,
            messages=message,
            system=get_system_prompt(),
            tools=get_tools(),
        )
        message.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            force = trigger_hook("Stop", message)
            if force:
                message.append({"role": "user", "content": "stop"})
            return
        result = []
        for block in response.content:
            if block.type == "thinking":
                print(f"🧠(Thinking): {block.thinking}")
                continue
            if block.type != "tool_use":
                continue
            blocked = trigger_hook("PreToolUse", block)
            if blocked:
                result.append({"type": "tool_result", "content": blocked, "tool_use_id": block.id})
                continue
            print(f"🔨(Invoking tool): {block.name}, args:{block.input}")
            if not check_permission(block):
                result.append({
                    'tool_use_id':block.id,
                    'type':"tool_result",
                    'content': "Permission denied"
                })
                continue
            output = tool_handlers()[block.name](**block.input)
            trigger_hook("PostToolUse", block, output)
            result.append({
                'tool_use_id':block.id,
                'type':"tool_result",
                'content':output
            })
        message.append({"role": "user", "content": result})

def read_multiline_input(input_func=input):
    """Read multiple lines from input, ending with a blank line (empty Enter)."""
    lines = []
    while True:
        line = input_func()
        if line == "":
            break
        lines.append(line)
    return "\n".join(lines)


if __name__ == '__main__':
    print("输入问题，空行发送。输入 q 推出。\n")
    history = []
    while True:
        try:
            print("\033[36mmy-cc >> \033[0m", end="")
            query = read_multiline_input()
        except (EOFError, KeyboardInterrupt):
            break
        if query.strip().lower() in ("q", "exit"):
            break
        if query.strip() == "/clear context":
            history = []
            print("Context cleared.")
            continue
        trigger_hook("UserPromptSubmit", query)
        history.append({"role": "user", "content": query})
        agent_loop(history)
        # Print the model's final text response
        response_content = history[-1]["content"]
        if isinstance(response_content, list):
            for block in response_content:
                if getattr(block, "type", None) == "text":
                    print(f"\n{block.text}")
        print()