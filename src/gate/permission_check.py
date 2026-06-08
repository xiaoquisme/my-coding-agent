from src.config import WORK_DIR

DENY_LIST = [
    "rm -rf /",
    "sudo",
    "shutdown",
    "reboot",
    "mkfs",
    "dd if=",
    "> /dev/sda"
]


def check_deny_list(command: str) -> str | None:
    for pattern in DENY_LIST:
        if pattern in command:
            return f"🚫Command denied:{command}"
    return None


PERMISSION_RULES = [
    {
        "tools": ["write_file", "edit_file"],
        "check": lambda args: not (WORK_DIR / args.get("path")).resolve().is_relative_to(WORK_DIR),
        "message": "Writing outside workspace"
    },
    {
        "tools": ["bash"],
        "check": lambda args: any(kw in args.get("command", "") for kw in ["rm", "> /etc/", "chmod 777"]),
        "message": "Dangerous command"
    }
]


def check_rules(tool_name: str, args: str) -> str | None:
    for rule in PERMISSION_RULES:
        if tool_name in rule["tools"] and rule["check"](args):
            return rule["message"]
    return None

def ask_user(tool_name:str, args:dict, reason:str) ->str :
    print(f"\n {reason}")
    choice = input("Allow? (y/n): ").strip().lower()
    return "allow" if choice == "y" else "deny"


def check_permission(block) -> bool:
    if block.name == 'bash':
        reason = check_deny_list(block.input.get("command", ""))
        if reason:
            print(reason)
            return False
    reason = check_rules(block.name, block.input)
    if reason:
        decision = ask_user(block.name, block.input, reason)
        if decision == "deny":
            return False
    return True