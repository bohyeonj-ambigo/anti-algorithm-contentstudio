#!/usr/bin/env python3
"""Suggest creative plans and check local near-text overlap without storing drafts."""
import argparse
import contextlib
import datetime
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import re
import sys
import time
import unicodedata
import uuid

AXES = {
    "opening_shape": ("question", "scene_entry", "result_first", "task_announcement", "dialogue_fragment", "concrete_detail"),
    "story_flow": ("chronological", "demonstration", "answer_then_evidence", "comparison", "question_to_resolution", "observation_to_takeaway"),
    "detail_focus": ("object", "action", "decision", "constraint", "sensory_detail", "consequence"),
    "voice": ("plainspoken", "reflective", "conversational", "understated"),
}
REQUIRED_AXES = ("opening_shape", "story_flow", "detail_focus")
MAX_RECORDS = 500
RECENT_PLANS = 20
MAX_SHINGLES = 512
MIN_NEAR_TOKENS = 8
NEAR_THRESHOLD = 0.65
POLICY = {
    "history_limit": MAX_RECORDS,
    "recent_plan_window": RECENT_PLANS,
    "near_text_threshold": NEAR_THRESHOLD,
    "minimum_near_text_tokens": MIN_NEAR_TOKENS,
    "fingerprint_method": "Jaccard of bottom-512 unique SHA256 four-word shingles",
}
HASH = re.compile(r"^[0-9a-f]{64}$")


class Failure(Exception):
    def __init__(self, code, status, message):
        self.code, self.status, self.message = code, status, message


class JsonParser(argparse.ArgumentParser):
    def error(self, message):
        raise Failure(2, "invalid_arguments", "Invalid command arguments; see --help.")


def validate_plan(plan):
    if not isinstance(plan, dict) or not set(REQUIRED_AXES).issubset(plan) or set(plan) - set(AXES):
        raise Failure(2, "invalid_plan", "A plan needs the three required axes and only known optional axes.")
    if any(not isinstance(value, str) or value not in AXES[key] for key, value in plan.items()):
        raise Failure(2, "invalid_plan", "Plan axis values must be known enums.")
    return {key: plan[key] for key in AXES if key in plan}


def state_directory(explicit=None):
    chosen = explicit or os.environ.get("CONTENT_STUDIO_STATE_DIR")
    if chosen:
        return Path(chosen).expanduser()
    base = os.environ.get("XDG_STATE_HOME")
    return (Path(base).expanduser() if base else Path.home() / ".local/state") / "anti-algorithm-content-studio"


def read_history(directory):
    path = directory / "history.json"
    try:
        if directory.exists() and not directory.is_dir():
            raise ValueError("state is not a directory")
        if not path.exists():
            return []
        if path.stat().st_size > 20 * 1024 * 1024:
            raise ValueError("oversized")
        document = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(document, dict) or set(document) != {"schema_version", "entries"} or document["schema_version"] != 1:
            raise ValueError("schema")
        entries = document["entries"]
        if not isinstance(entries, list) or len(entries) > MAX_RECORDS:
            raise ValueError("entries")
        ids = set()
        for entry in entries:
            if not isinstance(entry, dict) or set(entry) != {"id", "recorded_at", "plan", "content_sha256", "shingle_hashes"}:
                raise ValueError("fields")
            if not re.fullmatch(r"[0-9a-f]{32}", entry["id"]) or entry["id"] in ids:
                raise ValueError("id")
            ids.add(entry["id"])
            validate_plan(entry["plan"])
            if not isinstance(entry["recorded_at"], str) or len(entry["recorded_at"]) > 64:
                raise ValueError("timestamp")
            if datetime.datetime.fromisoformat(entry["recorded_at"]).tzinfo is None:
                raise ValueError("timezone")
            if not isinstance(entry["content_sha256"], str) or not HASH.fullmatch(entry["content_sha256"]):
                raise ValueError("digest")
            hashes = entry["shingle_hashes"]
            if not isinstance(hashes, list) or len(hashes) > MAX_SHINGLES or any(not isinstance(value, str) or not HASH.fullmatch(value) for value in hashes) or hashes != sorted(set(hashes)):
                raise ValueError("fingerprints")
        return entries
    except (OSError, ValueError, TypeError, KeyError, Failure):
        raise Failure(3, "history_invalid", "History is unreadable or invalid; it was not reset.") from None


def read_input(path, limit, kind):
    try:
        with Path(path).open("rb") as stream:
            raw = stream.read(limit + 1)
        if len(raw) > limit:
            raise ValueError("limit")
        return raw.decode("utf-8")
    except (OSError, UnicodeError, ValueError):
        raise Failure(2, "invalid_input", f"The {kind} file must be readable UTF-8 within its size limit.") from None


def fingerprint(text):
    normalized = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    words = re.findall(r"[^\W_]+(?:'[^\W_]+)*", normalized, re.UNICODE)
    if not words:
        raise Failure(2, "invalid_input", "Draft text must contain words or numbers.")
    digest = hashlib.sha256(" ".join(words).encode()).hexdigest()
    shingles = set()
    if len(words) >= MIN_NEAR_TOKENS:
        for index in range(len(words) - 3):
            shingles.add(hashlib.sha256(" ".join(words[index:index + 4]).encode()).hexdigest())
    return digest, sorted(shingles)[:MAX_SHINGLES]


def check_fingerprint(digest, shingles, entries):
    closest_id, highest = None, 0.0
    current = set(shingles)
    for entry in entries:
        if entry["content_sha256"] == digest:
            return {"status": "duplicate", "match_id": entry["id"], "evidence": "normalized_content_sha256_match", "policy": POLICY}
        previous = set(entry["shingle_hashes"])
        if current and previous:
            similarity = len(current & previous) / len(current | previous)
            if similarity > highest:
                closest_id, highest = entry["id"], similarity
    return {
        "status": "near_duplicate" if highest >= NEAR_THRESHOLD else "distinct",
        "match_id": closest_id,
        "shingle_jaccard": round(highest, 6),
        "policy": POLICY,
    }


def propose(entries, keeps, include_voice=False, seed=None):
    held = {}
    for item in keeps:
        key, separator, value = item.partition("=")
        if not separator or key not in AXES or value not in AXES[key] or key in held and held[key] != value:
            raise Failure(2, "invalid_keep", "Each keep must specify a known axis=value without conflicts.")
        held[key] = value
    axes = list(REQUIRED_AXES) + (["voice"] if include_voice or "voice" in held else [])
    recent = entries[-RECENT_PLANS:]
    choices = [held.get(key, None) for key in axes]
    candidates = [dict(zip(axes, values)) for values in itertools.product(*(AXES[key] if value is None else (value,) for key, value in zip(axes, choices)))]
    candidates = [candidate for candidate in candidates if not any(candidate == previous["plan"] for previous in recent)]
    if not candidates:
        raise Failure(5, "plan_exhausted", "No plan satisfies the keeps without repeating a recent exact plan. Change the keeps or deliberately author a plan; nothing was recorded.")
    previous = entries[-1]["plan"] if entries else {}
    immediate_axes = [key for key in ("opening_shape", "story_flow") if key not in held and key in previous]
    penalty = lambda candidate: sum(candidate[key] == previous[key] for key in immediate_axes)
    best = min(map(penalty, candidates))
    eligible = [candidate for candidate in candidates if penalty(candidate) == best]
    generator = random.Random(seed) if seed is not None else random.SystemRandom()
    selected = generator.choice(eligible)
    unchanged = [key for key in ("opening_shape", "story_flow") if key in previous and selected[key] == previous[key]]
    return {"status": "planned", "plan": selected, "kept": held, "limited_variation": bool(unchanged), "unchanged_immediate_axes": unchanged, "policy": POLICY, "recorded": False}


@contextlib.contextmanager
def writer_lock(directory):
    try:
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    except OSError:
        raise Failure(3, "state_unavailable", "State directory cannot be created.") from None
    lock = directory / ".record.lock"
    deadline = time.monotonic() + 5
    while True:
        try:
            lock.mkdir(mode=0o700)
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise Failure(4, "state_busy", "Record lock is busy; stale locks are not removed automatically.") from None
            time.sleep(0.025)
        except OSError:
            raise Failure(3, "state_unavailable", "Record lock cannot be created.") from None
    try:
        yield
    finally:
        try:
            lock.rmdir()
        except OSError:
            pass


def atomic_write(directory, entries):
    temporary = directory / ("history-" + uuid.uuid4().hex + ".tmp")
    try:
        descriptor = os.open(str(temporary), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump({"schema_version": 1, "entries": entries[-MAX_RECORDS:]}, stream, ensure_ascii=True, separators=(",", ":"))
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(str(temporary), str(directory / "history.json"))
    except OSError:
        raise Failure(3, "state_write_failed", "History could not be atomically saved.") from None
    finally:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass


def parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--state-dir", default=argparse.SUPPRESS, help="Override state directory. Otherwise CONTENT_STUDIO_STATE_DIR, XDG_STATE_HOME, then ~/.local/state.")
    root = JsonParser(description=__doc__, parents=[common], epilog="Near-text overlap is not semantic or global plagiarism detection. Fingerprints are not encryption. Only record creates state. Return codes: 0 success/distinct, 1 duplicate/near duplicate, 2 invalid input, 3 invalid/unavailable state, 4 busy lock, 5 exhausted plan.")
    commands = root.add_subparsers(dest="command", required=True, parser_class=JsonParser)
    plan = commands.add_parser("plan", parents=[common], help="Read-only creative plan; no facts, roles or footage are randomized.")
    plan.add_argument("--keep", action="append", default=[], help="Preserve axis=value; repeat for multiple axes. Known enums: " + json.dumps(AXES, separators=(",", ":")))
    plan.add_argument("--include-voice", action="store_true", help="Select optional voice; default omits voice unless --keep voice=... is supplied.")
    plan.add_argument("--seed", type=int, help="Deterministic test choice; normal planning uses SystemRandom.")
    for name in ("check", "record"):
        command = commands.add_parser(name, parents=[common], help="Check near-text overlap" if name == "check" else "Record actual used plan and final draft after duplicate checks")
        command.add_argument("--text-file", required=True, help="UTF-8 draft, maximum 1 MiB; raw text is never persisted.")
        if name == "record":
            command.add_argument("--plan-file", required=True, help="JSON plan or saved plan-command output, maximum 16 KiB.")
        command.description = "Exact normalization: NFKC, casefold, normalized apostrophes and word tokens. Near-text overlap rejects Jaccard >=0.65 of bottom-512 hashed four-word shingles, only for drafts with at least eight tokens. History retains 500 records; planning avoids recent20 exact plans."
    return root


def main(argv=None):
    try:
        args = parser().parse_args(argv)
        directory = state_directory(getattr(args, "state_dir", None))
        if args.command == "plan":
            result = propose(read_history(directory), args.keep, args.include_voice, args.seed)
        else:
            digest, shingles = fingerprint(read_input(args.text_file, 1024 * 1024, "draft"))
            if args.command == "check":
                result = check_fingerprint(digest, shingles, read_history(directory))
            else:
                try:
                    document = json.loads(read_input(args.plan_file, 16 * 1024, "plan"))
                    plan = validate_plan(document.get("plan", document) if isinstance(document, dict) else document)
                except (ValueError, TypeError):
                    raise Failure(2, "invalid_plan", "The plan file must contain valid JSON and known axis values.") from None
                with writer_lock(directory):
                    entries = read_history(directory)
                    result = check_fingerprint(digest, shingles, entries)
                    if result["status"] == "distinct":
                        entry = {"id": uuid.uuid4().hex, "recorded_at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "plan": plan, "content_sha256": digest, "shingle_hashes": shingles}
                        atomic_write(directory, entries + [entry])
                        result = {"status": "recorded", "id": entry["id"], "plan": plan, "history_size": min(MAX_RECORDS, len(entries) + 1), "policy": POLICY}
        print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
        return 1 if result["status"] in ("duplicate", "near_duplicate") else 0
    except Failure as error:
        print(json.dumps({"status": error.status, "message": error.message}, ensure_ascii=True))
        return error.code


if __name__ == "__main__":
    sys.exit(main())
