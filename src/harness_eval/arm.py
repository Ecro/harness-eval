"""A harness under test is an arm: files installed into the work tree plus prompt text."""

from __future__ import annotations

import contextlib
import hashlib
import os
import shlex
import shutil
import stat
import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ARMS_DIR = Path(__file__).resolve().parents[2] / "arms"
# operator HOME entries an own-home run links to; the harness's own state (~/.omc) stays out
HOME_LINKS = (".config", ".cache", ".local", ".npm", ".bun", ".cargo", ".rustup", ".nix-profile")


@dataclass(frozen=True)
class Arm:
    name: str
    prompt_suffix: str = ""  # appended to each session's first prompt (never to a bare resume)
    files: dict[str, Path] = field(default_factory=dict)  # work-tree path -> source file
    executable: frozenset[str] = frozenset()
    source: str = ""  # where the files came from: a dir or "<git url>@<ref>"
    worktree: bool = False  # each session runs under `claude --worktree <session id>`
    prompt_prefix: str = ""  # put before each session's first prompt, e.g. a slash command
    # sent in order once the owner stops replying and the session has written a SPEC, e.g.
    # "/hm:execute {slug}"; each is one typed command, not an owner reply
    stages: tuple[str, ...] = ()
    # `git config` the harness's installer sets in the work repo, e.g. an alias it adds
    git_config: tuple[tuple[str, str], ...] = ()
    # commands the harness's own installer runs in the work tree (e.g. hm's `make`), after the
    # files; one string per command, split like a shell would but never run through one
    setup: tuple[str, ...] = ()
    # a Claude Code plugin checkout loaded with --plugin-dir (e.g. oh-my-claudecode)
    plugin_dir: Path | None = None
    # each run gets a HOME of its own, for a harness that keeps global state under ~ (OMC's ~/.omc)
    own_home: bool = False

    def prompt(self, task_prompt: str, *, resume: bool = False) -> str:
        if resume:
            return task_prompt
        task_prompt = self.prompt_prefix + task_prompt
        if not self.prompt_suffix:
            return task_prompt
        # one sentence per line in arm.toml (so a line can be ablated), one paragraph in the prompt
        paragraph = " ".join(
            line.strip() for line in self.prompt_suffix.splitlines() if line.strip()
        )
        return f"{task_prompt}\n\n{paragraph}"

    def install(self, work: Path) -> None:
        for rel, src in self.files.items():
            dest = work / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists() and rel in ("CLAUDE.md", "AGENTS.md"):
                # a harness block goes after the project's own instructions
                dest.write_text(
                    dest.read_text("utf-8").rstrip() + "\n\n" + src.read_text("utf-8"),
                    encoding="utf-8",
                )
            else:
                shutil.copyfile(src, dest)
            if rel in self.executable or rel.startswith(".git/hooks/"):
                dest.chmod(dest.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        for key, value in self.git_config:
            subprocess.run(["git", "config", key, value], cwd=work, check=True, timeout=30)
        for command in self.setup:
            proc = subprocess.run(
                shlex.split(command),
                cwd=work,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                check=False,
                timeout=600,
            )
            if proc.returncode != 0:
                raise RuntimeError(
                    f"arm {self.name} setup failed ({proc.returncode}): {command}\n"
                    f"{proc.stdout[-2000:]}{proc.stderr[-2000:]}"
                )

    def agent_args(self) -> list[str]:
        return ["--plugin-dir", str(self.plugin_dir)] if self.plugin_dir else []

    def agent_env(self, run_dir: Path) -> dict[str, str]:
        """HOME of the run's own when the arm asks; the config dir stays the operator's, where
        auth lives and transcripts are read. Tool caches and .gitconfig are linked in, so the
        agent finds the same tools as every other arm."""
        if not self.own_home:
            return {}
        operator = Path.home()
        home = run_dir / "home"
        home.mkdir(parents=True, exist_ok=True)
        config = os.environ.get("CLAUDE_CONFIG_DIR")
        # without a config dir of the operator's, Claude Code reads ~/.claude and ~/.claude.json
        own = () if config else (".claude", ".claude.json")
        for name in (".gitconfig", *HOME_LINKS, *own):
            link = home / name
            if (operator / name).exists() and not (link.exists() or link.is_symlink()):
                with contextlib.suppress(FileExistsError):  # parallel sessions share the home
                    link.symlink_to(operator / name)
        return {"HOME": str(home), **({"CLAUDE_CONFIG_DIR": config} if config else {})}

    def fingerprint(self) -> str:
        digest = hashlib.sha256(self.prompt_suffix.encode() + (b"\0wt" if self.worktree else b""))
        if self.prompt_prefix:
            digest.update(b"\0prefix" + self.prompt_prefix.encode())
        for stage in self.stages:
            digest.update(b"\0stage" + stage.encode())
        for key, value in self.git_config:
            digest.update(b"\0config" + key.encode() + b"=" + value.encode())
        for command in self.setup:
            digest.update(b"\0setup" + command.encode())
        if self.plugin_dir is not None:
            digest.update(b"\0plugin" + _head(self.plugin_dir).encode())
        if self.own_home:
            digest.update(b"\0home")
        for rel in sorted(self.files):
            digest.update(rel.encode() + b"\0" + self.files[rel].read_bytes() + b"\0")
        return digest.hexdigest()[:12]


def load(name: str, arms_dir: Path = ARMS_DIR, *, cache: Path | None = None) -> Arm:
    """arms/<name>/arm.toml. A `git = "<url>@<ref>"` arm reads arm.toml from that checkout,
    so a released harness is measured exactly as shipped."""
    root = arms_dir / name
    data = tomllib.loads((root / "arm.toml").read_text("utf-8"))
    source = str(root)
    if data.get("git"):
        url, _, ref = str(data["git"]).rpartition("@")
        root = _checkout(url, ref, (cache or Path("/var/tmp/harness-eval-arms")) / name)
        data = {
            **tomllib.loads((root / "arm.toml").read_text("utf-8")),
            **{k: v for k, v in data.items() if k not in ("git",)},
        }
        source = f"{url}@{ref}"
    plugin_dir = None
    if data.get("plugin"):
        url, _, ref = str(data["plugin"]).rpartition("@")
        plugin_dir = _checkout(
            url, ref, (cache or Path("/var/tmp/harness-eval-arms")) / f"{name}-plugin"
        )
    files = {str(rel): root / str(src) for rel, src in (data.get("files") or {}).items()}
    missing = [str(p) for p in files.values() if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"arm {name}: missing files {missing}")
    return Arm(
        name=name,
        prompt_suffix=str(data.get("prompt_suffix", "")).strip(),
        files=files,
        executable=frozenset(data.get("executable", [])),
        source=source,
        worktree=bool(data.get("worktree", False)),
        prompt_prefix=str(data.get("prompt_prefix", "")),
        stages=tuple(str(x) for x in data.get("stages", [])),
        git_config=tuple((str(k), str(v)) for k, v in (data.get("git_config") or {}).items()),
        setup=tuple(str(x) for x in data.get("setup", [])),
        plugin_dir=plugin_dir,
        own_home=bool(data.get("own_home", False)),
    )


def ablate(arm: Arm, *, drop_line: int | None = None, drop_file: str | None = None) -> Arm:
    """The arm with one prompt sentence-line or one installed file removed: a prune candidate."""
    suffix = arm.prompt_suffix
    if drop_line is not None:
        lines = suffix.splitlines()
        suffix = "\n".join(line for i, line in enumerate(lines) if i != drop_line)
    files = {k: v for k, v in arm.files.items() if k != drop_file}
    tag = f"-line{drop_line}" if drop_line is not None else f"-no-{Path(drop_file or '').name}"
    return Arm(
        name=arm.name + tag,
        prompt_suffix=suffix,
        files=files,
        executable=arm.executable,
        source=arm.source,
        worktree=arm.worktree,
        prompt_prefix=arm.prompt_prefix,
        stages=arm.stages,
        git_config=arm.git_config,
        setup=arm.setup,
        plugin_dir=arm.plugin_dir,
        own_home=arm.own_home,
    )


def _head(repo: Path) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    ).stdout.strip()


def _checkout(url: str, ref: str, dest: Path) -> Path:
    if not (dest / ".git").is_dir():
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", url, str(dest)], check=True, timeout=600)
    subprocess.run(["git", "-C", str(dest), "fetch", "-q", "origin", ref], check=True, timeout=600)
    subprocess.run(
        ["git", "-C", str(dest), "checkout", "-q", "--detach", "FETCH_HEAD"], check=True, timeout=60
    )
    return dest
