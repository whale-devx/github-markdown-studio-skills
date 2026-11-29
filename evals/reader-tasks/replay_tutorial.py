"""Replay the two frozen Git tutorials in fresh repositories using reviewed commands."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

OUTPUTS = Path(__file__).with_name("tutorial-outputs.json")
COMMANDS = {
    "git diff --cached -- hours.txt",
    "git diff --staged -- hours.txt",
    "git diff -- hours.txt",
    "git status --short",
    "git diff --staged --name-only",
    'git commit -m "Update hours"',
}


def replay(markdown, root):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True, env=env)

    git("init", "-q", "--template=")
    git("config", "user.name", "Tutorial reader")
    git("config", "user.email", "reader@example.invalid")
    git("config", "commit.gpgsign", "false")
    git("config", "core.hooksPath", str(root / "unused-hooks"))
    path = root / "hours.txt"
    for hour in (9, 10, 11):
        path.write_bytes(f"opens at {hour}\n".encode())
        if hour != 11:
            git("add", "--", "hours.txt")
        if hour == 9:
            git("commit", "-qm", "Initial hours")
    parent = git("rev-parse", "HEAD").strip()
    blocks = re.findall(r"^ *```sh\n(.*?)^ *``` *$", markdown, re.M | re.S)
    seen = []
    for block in blocks:
        for line in block.strip().splitlines():
            command = line.strip()
            if command not in COMMANDS:
                raise ValueError(f"Unreviewed tutorial command: {command}")
            output = git(*shlex.split(command)[1:])
            if "-opens at 9\n+opens at 10\n" in output:
                seen.append("staged patch")
            if "-opens at 10\n+opens at 11\n" in output:
                seen.append("later patch")
            if command.startswith("git commit "):
                seen.append("commit")
    if seen != ["staged patch", "later patch", "commit", "later patch"]:
        raise ValueError(f"Unexpected patch sequence: {seen}")
    if (git("rev-parse", "HEAD^").strip() != parent or git("show", "HEAD:hours.txt") != "opens at 10\n"
            or path.read_bytes() != b"opens at 11\n" or git("diff", "--cached")):
        raise ValueError("Commit, index, or working tree differs from the approved state")


if __name__ == "__main__":
    for run in json.loads(OUTPUTS.read_bytes())["runs"]:
        with tempfile.TemporaryDirectory() as directory:
            replay(run["markdown"], Path(directory))
            print(f"{run['condition']}: both patches and final repository state verified")
