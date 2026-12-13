"""Inspect shell command text without executing it. Exit 2 for blocked operations.

Git rules always apply. A third argument turns on the non-Git rules (rm, redirects,
chmod, curl-to-shell, SQL, pkill) that hooks/block-dangerous-git.sh uses.
"""

import json
import os
import re
import subprocess
import sys


def nodes(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from nodes(child)


def literal(word, quoted=False):
    # Quote removal only; variables, substitutions and dollar-quotes stay unknown.
    values = []
    for part in word.get("Parts", []):
        kind = part["Type"]
        if part.get("Dollar") is True:
            return None
        if kind == "Lit":
            value = part["Value"].replace("\\\n", "")
            value = re.sub(r'\\([$`"\\])' if quoted else r"\\(.)", r"\1", value)
        elif kind == "SglQuoted":
            value = part.get("Value", "")
        elif kind == "DblQuoted":
            value = literal(part, quoted=True)
        else:
            return None
        if value is None:
            return None
        values.append(value)
    return "".join(values)


SYSTEM = False
CRITICAL = {"CLAUDE.md", "AGENTS.md", "settings.json", ".env", "package.json", "composer.json"}
SHELLS = {"sh", "bash", "zsh", "dash"}
STDIN_INTERPRETERS = {"python", "python3", "ruby", "node", "perl"}
SQL_CLIENTS = {"mysql", "mariadb", "psql", "sqlite3"}
WIPE_TARGETS = {"/", "/*", "~", "~/", "~/*", ".", "./", "*"}
LAUNCHERS = {"xargs", "find", "timeout", "nohup", "nice", "watch", "docker", "docker-compose", "kubectl", "ssh", "su"}
RISKY = {"rm", "sudo", "chmod", "pkill", "killall", "tee"} | SHELLS
GIT_DESTRUCTIVE = {"reset", "clean", "checkout", "restore", "rebase", "branch", "filter-branch", "filter-repo"}


def critical(path):
    name = os.path.basename(path)
    if path.startswith(("/tmp/", "/private/tmp/", "/var/folders/")) or name.endswith((".example", ".sample")):
        return False  # scratch copies and committed templates hold nothing to lose
    return name in CRITICAL or name.startswith(".env")


def parse(text):
    # ponytail: inspect syntax, not execution; aliases and external script bodies
    # still require execution-level controls. shfmt parses without running code.
    try:
        parsed = subprocess.run(["shfmt", "-ln=bash", "-to-json"], input=text,
                                encoding="utf-8", capture_output=True, timeout=5)
    except FileNotFoundError:
        raise ValueError("shfmt is required; install shfmt 3 (macOS: brew install shfmt)") from None
    if parsed.returncode:
        raise ValueError(parsed.stderr.strip() or "shfmt could not parse the command")
    tree = json.loads(parsed.stdout)
    if tree.get("Type") != "File":
        raise ValueError("unexpected shfmt syntax tree")
    return tree


def commands(tree):
    for node in nodes(tree):
        if node.get("Type") == "CallExpr" and node.get("Args"):
            yield [literal(word) for word in node["Args"]]


def check(text, protected_branches):
    tree = parse(text)
    calls = list(commands(tree))
    for words in calls:
        reason = check_words(list(words), protected_branches)
        if reason:
            return reason
    return check_tree(tree, calls, text) if SYSTEM else None


def unwrapped(words):
    # Literal words with sudo/env-style prefixes and their options dropped.
    words = [word for word in words if word is not None]
    while words and (os.path.basename(words[0]) in {"sudo", "env", "command", "exec"}
                     or words[0].startswith("-") or "=" in words[0]):
        words.pop(0)
    return [os.path.basename(words[0]), *words[1:]] if words else [""]


def check_tree(tree, calls, text):
    # Rules that need redirects, pipelines or the whole command, not one argv.
    for node in nodes(tree):
        for redirect in node.get("Redirs") or []:
            target = literal(redirect.get("Word") or {})
            if redirect.get("Op") in {">", ">>", ">|", "&>", "&>>", "<>", ">&"} and target and critical(target):
                return "Redirecting output to a critical config file could destroy it. Use Edit tool instead."
        if node.get("Type") == "BinaryCmd" and node.get("Op") in {"|", "|&"}:
            fetches = any(unwrapped(words)[0] in {"curl", "wget"} for words in commands(node["X"]))
            executable, *args = unwrapped(next(commands(node["Y"]), []))
            runs = executable in SHELLS or (executable in STDIN_INTERPRETERS and (not args or "-" in args or "/dev/stdin" in args))
            if fetches and runs:
                return "Piping remote content directly to a shell is a code injection risk."
    if any(os.path.basename(word) in SQL_CLIENTS for words in calls for word in words if word) and re.search(
            r"DROP\s+(DATABASE|TABLE|SCHEMA)|TRUNCATE\s+TABLE", text, re.IGNORECASE):
        return "Destructive SQL (DROP/TRUNCATE) blocked. Run manually if intentional."
    return None


def check_system(executable, words):
    args = [word for word in words if word is not None]
    if executable == "rm":
        recursive = any(arg == "--recursive" or re.fullmatch(r"-[A-Za-z]*[rR][A-Za-z]*", arg) for arg in args)
        if recursive and WIPE_TARGETS & set(args):
            return "rm -r on root, home or the current directory."
    if executable == "tee" and any(critical(arg) for arg in args):
        return "Redirecting output to a critical config file could destroy it. Use Edit tool instead."
    if executable == "chmod" and any(re.fullmatch(r"0?777", arg) for arg in args):
        return "chmod 777 makes files world-writable. Too permissive to run autonomously."
    if executable in {"pkill", "killall"} and words and not {"-0", "-l"} & set(args):  # probe/list only
        return "Broad process kill (pkill/killall) blocked. Run manually if intentional."
    return None


def check_words(words, protected_branches):
    if not words:
        return None
    if words[0] is None:
        # "$ROOT/scripts/x.sh" is routine; only a variable that could be git matters.
        if {"commit", "push"} & set(words):
            raise ValueError("dynamic executable with commit/push; use a literal command")
        rest = words[1:]
        reason = check_words(list(rest), protected_branches)
        if not reason and GIT_DESTRUCTIVE & set(rest):
            reason = check_words(["git", *rest], protected_branches)
        return reason
    executable = os.path.basename(words.pop(0))
    if executable in {"command", "builtin", "exec", "env", "sudo"}:
        while words and words[0] is not None and (words[0].startswith("-") or "=" in words[0]):
            option = words.pop(0)
            if executable == "command" and option in {"-v", "-V"}:
                return None
            if option in {"-u", "-g", "-h", "-p", "-C", "-a", "--unset", "--chdir", "--user", "--group", "--host", "--prompt"} and executable != "command" and words:
                words.pop(0)
        if SYSTEM and executable == "sudo" and words and words[0] and os.path.basename(words[0]) == "rm":
            return "sudo rm is too dangerous to run autonomously. Run manually if intentional."
        return check_words(words, protected_branches)
    if executable in SHELLS:
        skip = False
        for index, option in enumerate(words):
            if skip:
                skip = False
                continue
            # A variable here is a script path (bash "$file"); script bodies are out of scope.
            if option is None or not option.startswith("-") or option == "--":
                break
            skip = not option.startswith("--") and option.endswith(("o", "O"))
            if not option.startswith("--") and "c" in option and index + 1 < len(words):
                script = words[index + 1]
                if script is None:
                    raise ValueError("dynamic shell script; use a literal command")
                return check(script, protected_branches)
        return None
    if SYSTEM and executable in LAUNCHERS:
        for index, word in enumerate(words):
            reason = None
            if word and os.path.basename(word) in RISKY:
                reason = check_words(words[index:], protected_branches)
            elif word and " " in word:
                try:
                    reason = check(word, protected_branches)
                except ValueError:
                    pass
            if reason:
                return reason
        return None
    if executable != "git":
        return check_system(executable, words) if SYSTEM else None
    while words and words[0] is not None and words[0].startswith("-"):
        option = words.pop(0)
        if option in {"--help", "--version", "-h"}:
            return None
        if option in {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env"}:
            if not words:
                raise ValueError(f"missing value for git {option}")
            words.pop(0)
    if not words:
        return None
    operation, *args = words
    if operation is None:
        raise ValueError("dynamic Git operation; use a literal command")
    options = args[:args.index("--")] if "--" in args else args
    if operation in {"commit", "push"}:
        return f"git {operation} is reserved for the user; run it manually."
    if operation in {"filter-branch", "filter-repo"}:
        return "Git history rewriting is blocked."
    if operation in {"rebase", "reset", "clean", "checkout", "restore", "branch"} and None in args:
        raise ValueError("dynamic arguments to a destructive Git operation; use literal arguments")
    if operation == "rebase" and any(arg.rsplit("/", 1)[-1] in {"main", "master"} for arg in args):
        return "Rebasing onto main/master is blocked."
    if operation == "reset" and "--hard" in options:
        return "git reset --hard discards uncommitted work."
    if operation == "clean" and any(arg == "--force" or re.fullmatch(r"-[A-Za-z]*f[A-Za-z]*", arg) for arg in options):
        return "Forced git clean removes untracked files."
    if operation in {"checkout", "restore"} and "." in args:
        return "git checkout/restore . discards uncommitted changes."
    force_delete = "-D" in options or ("--delete" in options and "--force" in options)
    if operation == "branch" and force_delete and (protected_branches == "*" or set(args) & {"main", "master"}):
        return "Force-deleting a protected branch is blocked."
    return None


if __name__ == "__main__":
    try:
        SYSTEM = len(sys.argv) > 3
        reason = check(sys.argv[1], sys.argv[2])
    except (ValueError, OSError, RecursionError, subprocess.TimeoutExpired) as error:
        reason = f"Cannot safely inspect shell command: {error}"
    if reason:
        print(f"BLOCKED: {reason}", file=sys.stderr)
        sys.exit(2)
