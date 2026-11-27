#!/usr/bin/env python3
"""HorX ownership guard.

Reads the rules from ``HEAD:docs/ownership.json`` so a staged edit cannot grant
itself access. Classifies staged, unstaged, untracked and merge changes.
Standard library only.

Exit codes: 0 allowed, 1 denied, 2 usage or rule error.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import posixpath
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

RULES_PATH = "docs/ownership.json"
MEMBER_CONFIG = "horx.member"
MEMBER_ENV = "HORX_MEMBER"
OVERRIDE_ENV = "HORX_OWNERSHIP_OVERRIDE"
INSTRUCTION_FILENAMES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md"}
REQUIRED_MEMBERS = {"youssef", "ahmed", "yahya", "noureldin"}

EXIT_OK = 0
EXIT_DENIED = 1
EXIT_USAGE = 2


class GuardError(Exception):
    """Base class for expected, reportable failures."""


class GitError(GuardError):
    pass


class RulesError(GuardError):
    pass


class UsageError(GuardError):
    pass


@dataclass(frozen=True)
class Rules:
    members: Dict[str, str]
    paths: Dict[str, Tuple[str, ...]]
    protected: Tuple[str, ...]
    protected_exceptions: Tuple[str, ...]
    blocked: Tuple[str, ...]
    blocked_exceptions: Tuple[str, ...]


@dataclass
class Change:
    path: str
    status: str
    old_path: Optional[str] = None
    source: str = "worktree"


@dataclass
class Decision:
    path: str
    kind: str
    owners: Tuple[str, ...] = ()
    detail: str = ""
    status: str = ""
    source: str = ""
    note: str = ""
    overridable: bool = False
    sensitive: bool = False
    overridden: bool = False


@dataclass
class Override:
    members: Set[str]
    reason: str


def run_git(root: Path, *args: str, check: bool = True) -> Tuple[int, bytes, str]:
    result = subprocess.run(
        ["git", *args],
        cwd=str(root),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    stderr = result.stderr.decode("utf-8", "replace").strip()
    if check and result.returncode != 0:
        raise GitError(
            "git %s failed: %s" % (" ".join(args), stderr or "no output")
        )
    return result.returncode, result.stdout, stderr


def git_text(root: Path, *args: str, check: bool = True) -> str:
    _, output, _ = run_git(root, *args, check=check)
    return output.decode("utf-8", "surrogateescape").strip()


def find_root(cwd: Path) -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise UsageError("not inside a Git repository")
    return Path(result.stdout.decode("utf-8", "surrogateescape").strip()).resolve()


def has_head(root: Path) -> bool:
    code, _, _ = run_git(root, "rev-parse", "--verify", "--quiet", "HEAD", check=False)
    return code == 0


def normalize_path(path: str) -> str:
    value = path.replace("\\", "/").strip()
    while value.startswith("./"):
        value = value[2:]
    is_dir = value.endswith("/")
    value = posixpath.normpath(value.rstrip("/"))
    if value in ("", "."):
        raise RulesError("empty path in ownership rules")
    if value.startswith("/") or value == ".." or value.startswith("../"):
        raise RulesError("path must be repository-relative: %s" % path)
    if is_dir:
        value += "/"
    return value


def normalize_pattern(pattern: str) -> str:
    value = pattern.replace("\\", "/").strip()
    while value.startswith("./"):
        value = value[2:]
    if not value:
        raise RulesError("empty pattern in ownership rules")
    if value.startswith("/") or value == ".." or value.startswith("../"):
        raise RulesError("pattern must be repository-relative: %s" % pattern)
    return value


def _case(value: str) -> str:
    return value.lower() if os.name == "nt" else value


def matches(path: str, pattern: str) -> bool:
    """Match a path against a prefix, glob, or basename pattern."""
    path_c = _case(path)
    pattern_c = _case(pattern)
    if pattern_c.endswith("/"):
        base = pattern_c[:-1]
        return path_c == base or path_c.startswith(pattern_c)
    if fnmatch.fnmatchcase(path_c, pattern_c):
        return True
    if "/" in pattern_c:
        return False
    basename = path_c.rsplit("/", 1)[-1]
    return fnmatch.fnmatchcase(basename, pattern_c)


def matches_any(path: str, patterns: Sequence[str]) -> bool:
    return any(matches(path, pattern) for pattern in patterns)


def load_rules_file(path: Path) -> Rules:
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RulesError("cannot read %s: %s" % (path, exc)) from exc
    return parse_rules(raw, str(path))


def load_rules_from_head(root: Path) -> Rules:
    code, output, _ = run_git(
        root, "show", "%s:%s" % ("HEAD", RULES_PATH), check=False
    )
    if code != 0:
        raise RulesError(
            "cannot read %s from HEAD. Commit the ownership rules first; "
            "the initial guardrails adoption commit is the only bootstrap "
            "exception." % RULES_PATH
        )
    return parse_rules(output.decode("utf-8", "surrogateescape"), "HEAD:" + RULES_PATH)


def parse_rules(raw: str, source: str) -> Rules:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RulesError("%s is not valid JSON: %s" % (source, exc)) from exc

    errors: List[str] = []
    if not isinstance(data, dict):
        raise RulesError("%s must contain a JSON object" % source)
    if data.get("version") != 1:
        errors.append("version must be 1")

    members_raw = data.get("members")
    members: Dict[str, str] = {}
    if not isinstance(members_raw, dict) or not members_raw:
        errors.append("members must be a non-empty object of id -> display name")
    else:
        for member_id, name in members_raw.items():
            if not isinstance(member_id, str) or not re.match(
                r"^[a-z][a-z0-9_-]*$", member_id
            ):
                errors.append("invalid member id: %r" % (member_id,))
                continue
            if not isinstance(name, str) or not name.strip():
                errors.append("member %s needs a display name" % member_id)
                continue
            members[member_id] = name.strip()
        missing = sorted(REQUIRED_MEMBERS - set(members))
        if missing:
            errors.append("missing required members: %s" % ", ".join(missing))

    paths_raw = data.get("paths")
    paths: Dict[str, Tuple[str, ...]] = {}
    if not isinstance(paths_raw, dict) or not paths_raw:
        errors.append("paths must be a non-empty object of path -> owners")
    else:
        for raw_path, raw_owners in paths_raw.items():
            if not isinstance(raw_path, str):
                errors.append("path keys must be strings")
                continue
            try:
                rule_path = normalize_path(raw_path)
            except RulesError as exc:
                errors.append(str(exc))
                continue
            if rule_path in paths:
                errors.append("duplicate ownership rule: %s" % rule_path)
                continue
            if not isinstance(raw_owners, list) or not raw_owners:
                errors.append("owners for %s must be a non-empty list" % rule_path)
                continue
            owners: List[str] = []
            for owner in raw_owners:
                if not isinstance(owner, str) or owner not in members:
                    errors.append("unknown owner %r for %s" % (owner, rule_path))
                    continue
                if owner in owners:
                    errors.append("duplicate owner %s for %s" % (owner, rule_path))
                    continue
                owners.append(owner)
            if owners:
                paths[rule_path] = tuple(owners)

    def string_list(key: str) -> Tuple[str, ...]:
        value = data.get(key, [])
        if value is None:
            return ()
        if not isinstance(value, list) or any(
            not isinstance(item, str) for item in value
        ):
            errors.append("%s must be a list of strings" % key)
            return ()
        result: List[str] = []
        for item in value:
            try:
                result.append(normalize_pattern(item))
            except RulesError as exc:
                errors.append(str(exc))
        return tuple(result)

    protected = string_list("protected")
    protected_exceptions = string_list("protected_exceptions")
    blocked = string_list("blocked")
    blocked_exceptions = string_list("blocked_exceptions")

    for exception in protected_exceptions:
        if exception not in paths:
            errors.append(
                "protected exception %s needs an explicit ownership rule"
                % exception
            )
    for exception in blocked_exceptions:
        if not matches_any(exception, blocked):
            errors.append(
                "blocked exception %s does not match any blocked pattern"
                % exception
            )

    if errors:
        raise RulesError("%s is invalid:\n- %s" % (source, "\n- ".join(errors)))

    return Rules(
        members=members,
        paths=paths,
        protected=protected,
        protected_exceptions=protected_exceptions,
        blocked=blocked,
        blocked_exceptions=blocked_exceptions,
    )


def parse_name_status(output: bytes, source: str) -> List[Change]:
    parts = output.split(b"\0")
    changes: List[Change] = []
    index = 0
    while index < len(parts):
        token = parts[index].decode("utf-8", "surrogateescape")
        index += 1
        if not token:
            continue
        status = token[0]
        if index >= len(parts):
            raise GitError("truncated git name-status output")
        if status in ("R", "C"):
            if index + 1 >= len(parts):
                raise GitError("truncated git rename output")
            old_path = parts[index].decode("utf-8", "surrogateescape")
            new_path = parts[index + 1].decode("utf-8", "surrogateescape")
            index += 2
            changes.append(
                Change(path=new_path, status=token, old_path=old_path, source=source)
            )
        else:
            path = parts[index].decode("utf-8", "surrogateescape")
            index += 1
            changes.append(Change(path=path, status=token, source=source))
    return changes


def collect_changes(root: Path) -> List[Change]:
    changes: List[Change] = []
    if has_head(root):
        _, output, _ = run_git(
            root, "diff", "--cached", "--name-status", "-z", "-M", "HEAD"
        )
        changes.extend(parse_name_status(output, "staged"))
    else:
        _, output, _ = run_git(root, "diff", "--cached", "--name-status", "-z", "-M")
        changes.extend(parse_name_status(output, "staged"))

    _, output, _ = run_git(root, "diff", "--name-status", "-z", "-M")
    changes.extend(parse_name_status(output, "unstaged"))

    _, output, _ = run_git(root, "ls-files", "-z", "--others", "--exclude-standard")
    for raw_path in output.split(b"\0"):
        if raw_path:
            changes.append(
                Change(
                    path=raw_path.decode("utf-8", "surrogateescape"),
                    status="??",
                    source="untracked",
                )
            )

    merged: Dict[Tuple[str, str], Change] = {}
    for change in changes:
        key = (change.old_path or "", change.path)
        if key in merged:
            previous = merged[key]
            if change.source not in previous.source.split("+"):
                previous.source = previous.source + "+" + change.source
        else:
            merged[key] = change
    return list(merged.values())


def blocked_sensitive(path: str, rules: Rules) -> bool:
    if matches_any(path, rules.blocked_exceptions):
        return False
    return matches_any(path, rules.blocked)


def is_protected(path: str, rules: Rules) -> bool:
    if matches_any(path, rules.protected_exceptions):
        return False
    if "/" not in path:
        return True
    if path.rsplit("/", 1)[-1] in INSTRUCTION_FILENAMES:
        return True
    return matches_any(path, rules.protected)


def find_owners(path: str, rules: Rules) -> Optional[Tuple[str, ...]]:
    best_length = -1
    best_owners: Optional[Tuple[str, ...]] = None
    for rule_path, owners in rules.paths.items():
        if rule_path.endswith("/"):
            base = rule_path[:-1]
            if path == base or path.startswith(rule_path):
                length = len(base)
            else:
                continue
        else:
            if path != rule_path:
                continue
            length = len(rule_path)
        if length > best_length:
            best_length = length
            best_owners = owners
        elif length == best_length and best_owners != owners:
            raise RulesError("conflicting ownership rules match %s" % path)
    return best_owners


def classify(path: str, rules: Rules, member: str) -> Decision:
    if blocked_sensitive(path, rules):
        return Decision(
            path=path,
            kind="blocked",
            detail="sensitive or retired path; override not permitted",
            sensitive=True,
        )
    if is_protected(path, rules):
        return Decision(
            path=path,
            kind="protected",
            owners=tuple(sorted(rules.members)),
            detail="protected guardrail path; all affected members must agree",
            overridable=True,
        )
    owners = find_owners(path, rules)
    if owners is None:
        return Decision(
            path=path,
            kind="protected",
            owners=tuple(sorted(rules.members)),
            detail="unlisted path; protected by default",
            overridable=True,
        )
    if member in owners:
        kind = "own" if len(owners) == 1 else "shared"
        return Decision(path=path, kind=kind, owners=owners)
    return Decision(
        path=path,
        kind="blocked",
        owners=owners,
        detail="owned by another member; request the owner",
        overridable=True,
    )


def merge_base_and_head(root: Path) -> Optional[Tuple[str, str]]:
    code, output, _ = run_git(
        root, "rev-parse", "--verify", "--quiet", "MERGE_HEAD", check=False
    )
    if code != 0:
        return None
    heads = [line.strip() for line in output.decode().splitlines() if line.strip()]
    if len(heads) != 1:
        raise UsageError(
            "octopus merges are not supported by this check; resolve with the "
            "affected owners and rerun"
        )
    incoming = heads[0]
    code, output, _ = run_git(
        root, "merge-base", "HEAD", incoming, check=False
    )
    if code != 0:
        raise UsageError("cannot find a merge base for MERGE_HEAD")
    base = output.decode().strip()
    return base, incoming


def blob(root: Path, ref: str, path: str) -> Optional[str]:
    code, output, _ = run_git(
        root, "rev-parse", "--verify", "--quiet", "%s:%s" % (ref, path), check=False
    )
    if code != 0:
        return None
    return output.decode().strip() or None


def merge_decisions(
    root: Path, rules: Rules, member: str
) -> Tuple[List[Decision], Set[str]]:
    state = merge_base_and_head(root)
    if state is None:
        return [], set()
    base, incoming = state

    code, output, _ = run_git(
        root, "diff", "--name-only", "--diff-filter=U", "-z", check=False
    )
    if code == 0 and output.strip(b"\0"):
        names = [
            item.decode("utf-8", "surrogateescape")
            for item in output.split(b"\0")
            if item
        ]
        raise UsageError(
            "unresolved conflicts: %s. Resolve them with the affected owners."
            % ", ".join(names)
        )

    _, output, _ = run_git(
        root, "diff", "--name-status", "-z", "-M", base, incoming
    )
    incoming_changes = parse_name_status(output, "merge")
    decisions: List[Decision] = []
    handled: Set[str] = set()

    for change in incoming_changes:
        sides: List[Tuple[str, str]] = []
        if change.old_path:
            sides.append((change.old_path, "renamed-from"))
        sides.append(
            (change.path, "renamed-to" if change.old_path else change.status)
        )
        for path, label in sides:
            handled.add(path)
            base_blob = blob(root, base, path)
            head_blob = blob(root, "HEAD", path)
            incoming_blob = blob(root, incoming, path)
            index_blob = blob(root, ":0", path)

            if head_blob == incoming_blob == index_blob:
                continue

            if index_blob == incoming_blob:
                if blocked_sensitive(path, rules):
                    decision = Decision(
                        path=path,
                        kind="blocked",
                        detail="sensitive incoming path; override not permitted",
                        sensitive=True,
                    )
                else:
                    decision = Decision(
                        path=path,
                        kind="incoming-clean",
                        detail="clean incoming merge change",
                    )
                decision.status = label
                decision.source = "merge"
                decisions.append(decision)
                continue

            if index_blob == head_blob and incoming_blob != base_blob:
                decision = Decision(
                    path=path,
                    kind="discarded-incoming",
                    detail=(
                        "incoming change discarded; restore it or obtain the "
                        "affected owner's agreement"
                    ),
                    overridable=False,
                )
                decision.status = label
                decision.source = "merge"
                decisions.append(decision)
                continue

            decision = classify(path, rules, member)
            decision.status = label
            decision.source = "merge"
            decision.note = "manual merge resolution; owner review required"
            decisions.append(decision)

    return decisions, handled


def resolve_member(root: Path, explicit: Optional[str]) -> str:
    value = explicit or os.environ.get(MEMBER_ENV)
    if value is None:
        code, output, _ = run_git(
            root, "config", "--get", MEMBER_CONFIG, check=False
        )
        if code == 0:
            value = output.decode().strip()
    if not value:
        raise UsageError(
            "member is not configured. Run: git config --local horx.member <id>"
        )
    value = value.strip()
    return value


def parse_override(raw: Optional[str], rules: Rules) -> Optional[Override]:
    if not raw:
        return None
    if ":" not in raw:
        raise UsageError(
            "override must be '<member>,<member>:<reason>' "
            "(for example youssef,yahya:agreed contract change)"
        )
    ids_raw, reason = raw.split(":", 1)
    ids = [item.strip() for item in ids_raw.split(",") if item.strip()]
    if not ids:
        raise UsageError("override needs at least one member id")
    if not reason.strip():
        raise UsageError("override needs a non-empty reason")
    unknown = sorted(set(ids) - set(rules.members))
    if unknown:
        raise UsageError(
            "override names unknown members: %s" % ", ".join(unknown)
        )
    return Override(members=set(ids), reason=reason.strip())


def apply_override(
    decisions: Iterable[Decision], override: Optional[Override], member: str
) -> None:
    if override is None:
        return
    for decision in decisions:
        if decision.kind not in ("protected", "blocked"):
            continue
        if not decision.overridable or decision.sensitive:
            continue
        affected = set(decision.owners) | {member}
        if affected.issubset(override.members):
            decision.overridden = True


def is_denied(decision: Decision) -> bool:
    if decision.overridden:
        return False
    return decision.kind in ("protected", "blocked", "discarded-incoming")


def decision_label(decision: Decision) -> str:
    if decision.overridden:
        return "OVERRIDDEN (was %s)" % decision.kind
    if decision.kind == "own":
        return "own"
    if decision.kind == "shared":
        return "shared"
    if decision.kind == "incoming-clean":
        return "incoming-clean"
    if decision.kind == "discarded-incoming":
        return "DISCARDED INCOMING"
    if decision.kind == "protected":
        return "PROTECTED"
    if decision.kind == "blocked":
        return "BLOCKED"
    return decision.kind.upper()


def render_text(
    decisions: Sequence[Decision],
    rules: Rules,
    member: str,
    override: Optional[Override],
    merge: bool,
) -> str:
    lines = [
        "HorX ownership check",
        "Member: %s (%s)" % (member, rules.members[member]),
        "Rules: HEAD:%s" % RULES_PATH,
        "Merge: %s" % ("yes" if merge else "no"),
    ]
    if override:
        lines.append(
            "Override: %s (reason: %s)"
            % (", ".join(sorted(override.members)), override.reason)
        )
    if not decisions:
        lines.append("Changes: none")
        lines.append("Result: ALLOWED (no changes)")
        return "\n".join(lines)

    lines.append("Changes:")
    for decision in sorted(decisions, key=lambda item: (item.path, item.status)):
        owners = ""
        if decision.owners:
            owners = " [%s]" % ", ".join(
                "%s (%s)" % (owner, rules.members[owner])
                for owner in decision.owners
            )
        note = " (%s)" % decision.note if decision.note else ""
        detail = " - %s" % decision.detail if decision.detail else ""
        lines.append(
            "  %-10s %-6s %-11s %s%s%s%s"
            % (
                decision_label(decision),
                decision.status or "-",
                decision.source or "-",
                decision.path,
                owners,
                detail,
                note,
            )
        )

    denied = [decision for decision in decisions if is_denied(decision)]
    if denied:
        lines.append(
            "Result: DENIED (%d blocked/protected change%s)"
            % (len(denied), "" if len(denied) == 1 else "s")
        )
        lines.append(
            "Next: stop and request the affected owner, or use an agreed "
            "HORX_OWNERSHIP_OVERRIDE for that commit only."
        )
    else:
        lines.append("Result: ALLOWED")
    return "\n".join(lines)


def render_json(
    decisions: Sequence[Decision],
    rules: Rules,
    member: str,
    override: Optional[Override],
    merge: bool,
) -> str:
    denied = [decision for decision in decisions if is_denied(decision)]
    payload = {
        "member": member,
        "member_name": rules.members[member],
        "rules": "HEAD:" + RULES_PATH,
        "merge": merge,
        "override": (
            {"members": sorted(override.members), "reason": override.reason}
            if override
            else None
        ),
        "result": "denied" if denied else "allowed",
        "changes": [
            {
                "path": decision.path,
                "status": decision.status,
                "source": decision.source,
                "kind": decision.kind,
                "label": decision_label(decision),
                "owners": list(decision.owners),
                "detail": decision.detail,
                "note": decision.note,
                "sensitive": decision.sensitive,
                "overridden": decision.overridden,
            }
            for decision in decisions
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check HorX lane ownership before committing."
    )
    parser.add_argument("--member", help="Member id; defaults to env or git config")
    parser.add_argument("--repo", help="Repository root; defaults to git top level")
    parser.add_argument("--json", action="store_true", help="Machine-readable output")
    parser.add_argument(
        "--validate-rules",
        action="store_true",
        help="Validate the rules file and exit without checking changes",
    )
    parser.add_argument(
        "--rules-file",
        help="Rules file for --validate-rules (default: HEAD:%s)" % RULES_PATH,
    )
    args = parser.parse_args(argv)

    try:
        root = Path(args.repo).resolve() if args.repo else find_root(Path.cwd())

        if args.validate_rules:
            rules = (
                load_rules_file(Path(args.rules_file).resolve())
                if args.rules_file
                else load_rules_from_head(root)
            )
            print(
                "Ownership rules OK: %d members, %d lane rules, %d protected "
                "patterns, %d blocked patterns."
                % (
                    len(rules.members),
                    len(rules.paths),
                    len(rules.protected),
                    len(rules.blocked),
                )
            )
            return EXIT_OK

        rules = load_rules_from_head(root)
        member = resolve_member(root, args.member)
        if member not in rules.members:
            raise UsageError(
                "member %r is not in %s. Valid ids: %s"
                % (member, RULES_PATH, ", ".join(sorted(rules.members)))
            )

        merge_items, handled = merge_decisions(root, rules, member)
        decisions: List[Decision] = list(merge_items)

        for change in collect_changes(root):
            sides: List[Tuple[str, str]] = []
            if change.old_path:
                sides.append((change.old_path, "renamed-from"))
            sides.append(
                (change.path, "renamed-to" if change.old_path else change.status)
            )
            for path, label in sides:
                if path in handled and change.source != "unstaged":
                    continue
                decision = classify(path, rules, member)
                decision.status = label
                decision.source = change.source
                decisions.append(decision)

        override = parse_override(os.environ.get(OVERRIDE_ENV), rules)
        apply_override(decisions, override, member)
        denied = [decision for decision in decisions if is_denied(decision)]

        if args.json:
            print(render_json(decisions, rules, member, override, bool(merge_items)))
        else:
            print(render_text(decisions, rules, member, override, bool(merge_items)))

        if override and not any(
            decision.overridden for decision in decisions
        ):
            print(
                "Warning: override was provided but no change used it.",
                file=sys.stderr,
            )
        return EXIT_DENIED if denied else EXIT_OK
    except GuardError as exc:
        print("HorX ownership: %s" % exc, file=sys.stderr)
        return EXIT_USAGE
    except KeyboardInterrupt:
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
