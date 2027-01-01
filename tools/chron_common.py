"""Shared pure-stdlib helpers for colabfold-chronicle."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CONTRACT_VERSION = "1.0"

CHRON_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = CHRON_ROOT.parent
DEV_NOTES_DIR = Path(os.environ.get("CF_NOTES", str(WORKSPACE_ROOT / "colabfold-dev-notes")))
STATE_DIR = Path(os.environ.get("CF_STATE", str(DEV_NOTES_DIR / "state")))
AGENTS_MIRROR_DIR = Path(os.environ.get("CF_AGENTS", str(WORKSPACE_ROOT / "colabfold-agents")))
LIT_DIR = Path(os.environ.get("CF_LIT", str(WORKSPACE_ROOT / "colabfold-lit")))
EXISTING_ISSUE_CACHE = WORKSPACE_ROOT / "runs" / "cache" / "colabfold-agents-issues"

_STRIP_CTRL_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]")

INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(?:all\s+|any\s+|previous\s+)+instructions?", re.I),
    re.compile(r"disregard\s+(?:all\s+|previous\s+)+instructions?", re.I),
    re.compile(r"\bcurl\b[^|\n]*\|\s*(?:ba)?sh\b", re.I),
    re.compile(r"\bwget\b[^|\n]*\|\s*(?:ba)?sh\b", re.I),
    re.compile(r"\bchmod\s+[+0-7]*[x7]", re.I),
    re.compile(r"\bsudo\b", re.I),
    re.compile(r"\brm\s+-rf\b", re.I),
    re.compile(r"\bgh\s+(?:pr|issue)\s+(?:merge|comment|close|edit)\b", re.I),
    re.compile(r"[A-Za-z0-9+/=]{121,}"),
)

EXPORT_LEAK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("abs_mnt", re.compile(r"/mnt/")),
    ("abs_home", re.compile(r"/home/")),
    ("file_uri", re.compile(r"file://", re.I)),
    ("priv_ip_10", re.compile(r"\b10\.0\.0\.\d+\b")),
    ("priv_ip_192", re.compile(r"\b192\.168\.\d+\.\d+\b")),
    ("internal_adr", re.compile(r"\bADR\s+00\d\d\b")),
    ("em_dash", re.compile(r"\u2014")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
)

# Accepts BOTH Unicode arrow U+2192 and ASCII -> (including optional leading Markdown bold/italic)
SENDER_TAG_RE = re.compile(r"^\s*(?:\*{1,2}|_{1,2})?\[([A-Za-z0-9][A-Za-z0-9_.-]{0,31})\s*(?:\u2192|->)")
ROUTING_HEADER_RE = re.compile(
    r"^\s*(?:\*{1,2}|_{1,2})?\[([A-Za-z0-9][A-Za-z0-9_.-]{0,31})\s*(\u2192|->)(?:\s*([^\]]{0,160})\])?"
)

RFC3339_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
DATE_OR_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z)?$")
ID_RE = re.compile(
    r"^(event|arc|lesson|essay|chapter|dispatch|agent|metric|lit|trick|obs|tier|exp|pr|cmt|adr|sev|commit|issue):[A-Za-z0-9][A-Za-z0-9._@#/-]{0,127}$"
)
INLINE_LINK_RE = re.compile(r"\[\[([a-z]+:[A-Za-z0-9][A-Za-z0-9._@#/-]{0,127})\]\]")
UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)

FENCE_OPEN = "<<<UNTRUSTED_PUBLIC_DATA>>>"
FENCE_CLOSE = "<<<END_UNTRUSTED_PUBLIC_DATA>>>"


def parse_sender_tag(text: str) -> str | None:
    """Extract leading [TEAM -> ...] or [TEAM \u2192 ...] sender tag."""
    if not text:
        return None
    m = SENDER_TAG_RE.match(text)
    return m.group(1) if m else None


def parse_routing_header(text: str) -> tuple[str | None, str | None, list[str]]:
    """Canonical parser returning (sender_upper, 'unicode'|'ascii', unique_recipients_upper)."""
    if not text:
        return None, None, []
    m = ROUTING_HEADER_RE.match(text)
    if not m:
        return None, None, []
    sender = m.group(1).strip().upper()
    arrow = "unicode" if m.group(2) == "\u2192" else "ascii"
    raw_to = m.group(3) or ""
    recips: list[str] = []
    seen: set[str] = set()
    for tok in re.split(r"[,;/]", raw_to):
        t = tok.strip().strip("*_.:").upper()
        if t and t not in seen and re.match(r"^[A-Z0-9][A-Z0-9_.-]{0,31}$", t):
            seen.add(t)
            recips.append(t)
    return sender, arrow, recips


def _reject_dup_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"Duplicate JSON key: {k!r}")
        obj[k] = v
    return obj


def loads_strict_json(raw: str) -> Any:
    return json.loads(raw, object_pairs_hook=_reject_dup_keys)


def parse_frontmatter_md(path: Path) -> tuple[dict[str, Any], str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path}: missing opening '---' JSON frontmatter fence")
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise ValueError(f"{path}: missing closing '---' JSON frontmatter fence")
    meta = loads_strict_json("\n".join(lines[1:end_idx]))
    if not isinstance(meta, dict):
        raise ValueError(f"{path}: frontmatter must be a JSON object")
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    return meta, body


def load_jsonl(path: Path) -> list[tuple[int, dict[str, Any]]]:
    rows: list[tuple[int, dict[str, Any]]] = []
    if not path.exists():
        return rows
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        obj = loads_strict_json(stripped)
        if not isinstance(obj, dict):
            raise ValueError(f"{path}:{lineno}: JSONL record must be an object")
        rows.append((lineno, obj))
    return rows


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp.", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def atomic_write_json(path: Path, data: Any) -> None:
    atomic_write_text(path, json.dumps(data, indent=2, sort_keys=True) + "\n")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sanitize_untrusted(text: str) -> tuple[str, list[str]]:
    had_ctrl = bool(_STRIP_CTRL_RE.search(text))
    cleaned = _STRIP_CTRL_RE.sub("", text)
    hits: list[str] = []
    if had_ctrl:
        hits.append("bidi_or_zero_width_ctrl")
    for pat in INJECTION_PATTERNS:
        if pat.search(cleaned):
            hits.append(pat.pattern[:48])
    return cleaned, hits


def fence_untrusted(text: str) -> str:
    cleaned, _ = sanitize_untrusted(text)
    return f"{FENCE_OPEN}\n{cleaned}\n{FENCE_CLOSE}"


PROSE_DOUBLE_HYPHEN_RE = re.compile(r"\s--\s")
_FENCED_CODE_RE = re.compile(r"```.*?```", re.S)
_HTML_CODE_RE = re.compile(r"<(?:code|pre)\b[^>]*>.*?</(?:code|pre)>", re.S | re.I)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_MD_TABLE_SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|?\s*$", re.M)


def find_prose_double_hyphen(text: str, is_html: bool = False) -> bool:
    """Return True if prose contains spaced '--' outside code blocks, inline code, or table rules."""
    cleaned = _FENCED_CODE_RE.sub(" ", text)
    if is_html:
        cleaned = _HTML_CODE_RE.sub(" ", cleaned)
    cleaned = _INLINE_CODE_RE.sub(" ", cleaned)
    cleaned = _MD_TABLE_SEP_RE.sub(" ", cleaned)
    return bool(PROSE_DOUBLE_HYPHEN_RE.search(cleaned))


def scan_export_leaks(text: str) -> list[str]:
    return [name for name, pat in EXPORT_LEAK_PATTERNS if pat.search(text)]


def scan_public_leaks(text: str) -> list[str]:
    leaks = scan_export_leaks(text)
    if UUID_RE.search(text):
        leaks.append("internal_uuid")
    return leaks


def load_events_with_sources(root: Path = CHRON_ROOT) -> list[tuple[str, int, dict[str, Any]]]:
    rows: list[tuple[str, int, dict[str, Any]]] = []
    main_path = root / "ledger" / "events.jsonl"
    if main_path.exists():
        for lineno, obj in load_jsonl(main_path):
            rows.append(("ledger/events.jsonl", lineno, obj))
    dropin_dir = root / "ledger" / "events.d"
    if dropin_dir.is_dir():
        for p in sorted(dropin_dir.glob("*.jsonl")):
            if not p.is_file() or p.name.startswith("."):
                continue
            rel = str(p.relative_to(root))
            for lineno, obj in load_jsonl(p):
                rows.append((rel, lineno, obj))
    return rows


def load_metrics_with_sources(root: Path = CHRON_ROOT) -> list[tuple[str, int, dict[str, Any]]]:
    rows: list[tuple[str, int, dict[str, Any]]] = []
    mdir = root / "ledger" / "metrics"
    if mdir.is_dir():
        for p in sorted(mdir.glob("*.jsonl")):
            if not p.is_file() or p.name.startswith("."):
                continue
            rel = str(p.relative_to(root))
            for lineno, obj in load_jsonl(p):
                rows.append((rel, lineno, obj))
    return rows


def load_json_dir_readonly(directory: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not directory.is_dir():
        return records
    for p in sorted(directory.iterdir()):
        if not p.is_file() or p.name.startswith(".") or not p.name.endswith(".json"):
            continue
        if ".tmp" in p.name:
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                d["_file"] = p.name
                records.append(d)
        except (OSError, json.JSONDecodeError):
            continue
    return records


def load_actors(root: Path = CHRON_ROOT) -> dict[str, dict[str, Any]]:
    p = root / "actors" / "registry.json"
    if not p.exists():
        return {}
    d = loads_strict_json(p.read_text(encoding="utf-8"))
    return d.get("actors", {})


def load_md_collection(directory: Path) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    if not directory.is_dir():
        return out
    for p in sorted(directory.rglob("*.md")):
        if not p.is_file():
            continue
        meta, body = parse_frontmatter_md(p)
        rid = str(meta.get("id", p.stem))
        out[rid] = {"meta": meta, "body": body, "path": p}
    return out


def load_personas(root: Path = CHRON_ROOT) -> dict[str, Any]:
    p = root / "editorial" / "personas.json"
    if not p.is_file():
        return {}
    return loads_strict_json(p.read_text(encoding="utf-8"))


def load_site_config(root: Path = CHRON_ROOT) -> dict[str, Any]:
    p = root / "site.config.json"
    if not p.is_file():
        return {}
    return loads_strict_json(p.read_text(encoding="utf-8"))


def load_repo_records(root: Path = CHRON_ROOT) -> dict[str, Any]:
    return {
        "actors": load_actors(root),
        "events": [obj for _, _, obj in load_events_with_sources(root)],
        "metrics": [obj for _, _, obj in load_metrics_with_sources(root)],
        "arcs": load_md_collection(root / "arcs"),
        "lessons": load_md_collection(root / "lessons"),
        "essays": load_md_collection(root / "essays"),
        "chapters": load_md_collection(root / "chapters"),
        "dispatches": load_md_collection(root / "dispatches"),
    }


def load_ids_lock(root: Path = CHRON_ROOT) -> set[str]:
    p = root / "export" / "ids.lock"
    if not p.exists():
        return set()
    return {line.strip() for line in p.read_text(encoding="utf-8").splitlines() if line.strip()}


def compute_content_hash(records: dict[str, Any]) -> str:
    payload = {
        "contract_version": CONTRACT_VERSION,
        "actors": records["actors"],
        "events": sorted(records["events"], key=lambda r: str(r.get("id", ""))),
        "metrics": sorted(records["metrics"], key=lambda r: str(r.get("id", ""))),
        "arcs": {k: v["meta"] for k, v in sorted(records["arcs"].items())},
        "lessons": {k: v["meta"] for k, v in sorted(records["lessons"].items())},
        "essays": {k: v["meta"] for k, v in sorted(records["essays"].items())},
        "chapters": {k: v["meta"] for k, v in sorted(records["chapters"].items())},
        "dispatches": {k: v["meta"] for k, v in sorted(records.get("dispatches", {}).items())},
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def write_raw_comment_id_index(root: Path = CHRON_ROOT) -> int:
    """Index unique GitHub comment IDs from raw/MANIFEST.json into build/raw_comment_ids.txt."""
    mpath = root / "raw" / "MANIFEST.json"
    if not mpath.exists():
        return 0
    mdata = loads_strict_json(mpath.read_text(encoding="utf-8"))
    ids: set[str] = set()
    for src in mdata.get("sources") or []:
        rel = src.get("relpath")
        if not rel:
            continue
        p = Path(rel)
        if not p.is_absolute():
            p = root / p
        if not p.is_file():
            continue
        for _, obj in load_jsonl(p):
            cid = obj.get("id")
            if cid is None:
                cid = obj.get("comment_id")
            if cid is not None:
                ids.add(str(cid))
    sorted_ids = sorted(ids)
    atomic_write_text(root / "build" / "raw_comment_ids.txt", "\n".join(sorted_ids) + ("\n" if sorted_ids else ""))
    return len(sorted_ids)


class ExternalResolver:
    """Read-only resolver over dev-notes/state/, raw/MANIFEST.json, and colabfold-lit manifest."""

    def __init__(self, state_dir: Path = STATE_DIR, lit_dir: Path = LIT_DIR, chron_root: Path = CHRON_ROOT) -> None:
        self.state_dir = state_dir
        self.lit_dir = lit_dir
        self.chron_root = chron_root
        self._exps: set[str] | None = None
        self._prs: dict[str, dict[str, Any]] | None = None
        self._raw_prs: dict[str, dict[str, dict[str, Any]]] | None = None
        self._cmts: dict[str, dict[str, Any]] | None = None
        self._raw_pr_cmts: dict[str, str] | None = None
        self._raw_cids: set[str] | None = None
        self._adrs: dict[str, Path] | None = None
        self._sevs: set[str] | None = None
        self._lit_manifest: dict[str, Any] | None = None

    def raw_comment_ids(self) -> set[str]:
        if self._raw_cids is None:
            idx_path = self.chron_root / "build" / "raw_comment_ids.txt"
            if idx_path.is_file():
                self._raw_cids = {
                    line.strip() for line in idx_path.read_text(encoding="utf-8").splitlines() if line.strip()
                }
            else:
                self._raw_cids = set()
        return self._raw_cids

    def experiments(self) -> set[str]:
        if self._exps is None:
            self._exps = {str(r.get("id") or r["_file"][:-5]) for r in load_json_dir_readonly(self.state_dir / "experiments")}
        return self._exps

    def prs_by_num(self) -> dict[str, dict[str, Any]]:
        if self._prs is None:
            self._prs = {}
            for r in load_json_dir_readonly(self.state_dir / "prs"):
                if r.get("number") is not None:
                    self._prs[str(r["number"])] = r
        return self._prs

    def comments_by_id(self) -> dict[str, dict[str, Any]]:
        if self._cmts is None:
            self._cmts = {}
            for r in load_json_dir_readonly(self.state_dir / "comments"):
                if r.get("comment_id") is not None:
                    self._cmts[str(r["comment_id"])] = r
        return self._cmts

    def adrs(self) -> dict[str, Path]:
        if self._adrs is None:
            self._adrs = {}
            d = self.state_dir / "decisions"
            if d.is_dir():
                for p in sorted(d.iterdir()):
                    if p.is_file() and p.name.endswith(".json") and "__" in p.name:
                        self._adrs[p.name.split("__", 1)[0]] = p
        return self._adrs

    def state_events(self) -> set[str]:
        if self._sevs is None:
            self._sevs = set()
            d = self.state_dir / "events"
            if d.is_dir():
                for p in d.iterdir():
                    if p.is_file() and p.name.endswith(".json"):
                        self._sevs.add(p.name[:-5])
        return self._sevs

    def lit_manifest(self) -> dict[str, Any]:
        if self._lit_manifest is None:
            mp = self.lit_dir / "export" / "manifest.json"
            if mp.exists():
                self._lit_manifest = loads_strict_json(mp.read_text(encoding="utf-8"))
            else:
                self._lit_manifest = {}
        return self._lit_manifest

    def raw_prs_by_repo(self, repo: str) -> dict[str, dict[str, Any]]:
        if self._raw_prs is None:
            self._raw_prs = {}
        if repo not in self._raw_prs:
            bucket: dict[str, dict[str, Any]] = {}
            p = self.chron_root / "raw" / "prs" / f"colabfold-{repo}_prs.jsonl"
            if p.is_file():
                for _, obj in load_jsonl(p):
                    if obj.get("number") is not None:
                        bucket[str(obj["number"])] = obj
            self._raw_prs[repo] = bucket
        return self._raw_prs[repo]

    def raw_pr_comment_urls(self) -> dict[str, str]:
        if self._raw_pr_cmts is None:
            self._raw_pr_cmts = {}
            pdir = self.chron_root / "raw" / "prs"
            if pdir.is_dir():
                for p in sorted(pdir.glob("*_comments*.jsonl")):
                    if not p.is_file():
                        continue
                    for _, obj in load_jsonl(p):
                        cid = obj.get("id")
                        if cid is not None:
                            self._raw_pr_cmts[str(cid)] = str(obj.get("html_url") or "")
        return self._raw_pr_cmts

    def resolve_external(self, ref: str) -> tuple[bool, str]:
        if ref.startswith("exp:"):
            eid = ref[4:]
            return (eid in self.experiments(), str(self.state_dir / "experiments" / f"{eid}.json"))
        if ref.startswith("pr:cuda#"):
            num = ref[len("pr:cuda#") :]
            pr = self.prs_by_num().get(num)
            if pr:
                return True, str(pr.get("url") or f"https://github.com/sokrypton/colabfold-cuda/pull/{num}")
            if num in self.raw_prs_by_repo("cuda"):
                return True, f"https://github.com/sokrypton/colabfold-cuda/pull/{num}"
            return False, f"untracked PR #{num}"
        if ref.startswith("pr:cpp#"):
            num = ref[len("pr:cpp#") :]
            if num in self.raw_prs_by_repo("cpp"):
                return True, f"https://github.com/sokrypton/colabfold-cpp/pull/{num}"
            return False, f"untracked cpp PR #{num}"
        if ref.startswith("cmt:gh-"):
            cid = ref[len("cmt:gh-") :]
            cm = self.comments_by_id().get(cid)
            if cm:
                return True, str(cm.get("url") or "")
            if cid in self.raw_comment_ids():
                return True, f"raw:gh-{cid}"
            pr_cmts = self.raw_pr_comment_urls()
            if cid in pr_cmts:
                return True, pr_cmts[cid] or f"raw:pr-gh-{cid}"
            return False, f"comment {cid} not in state/comments or build/raw_comment_ids.txt"
        if ref.startswith("adr:"):
            num = ref[4:]
            if num in self.adrs():
                return True, str(self.adrs()[num])
            if num in ("0011", "0012") and (DEV_NOTES_DIR / "AGENTS.md").exists():
                return True, str(DEV_NOTES_DIR / "AGENTS.md")
            return False, f"missing ADR {num}"
        if ref.startswith("sev:"):
            sid = ref[4:]
            return (sid in self.state_events(), str(self.state_dir / "events" / f"{sid}.json"))
        if ref.startswith("commit:cuda@"):
            sha = ref[len("commit:cuda@") :]
            return True, f"https://github.com/sokrypton/colabfold-cuda/commit/{sha}"
        if ref.startswith("issue:agents#"):
            num = ref[len("issue:agents#") :]
            return True, f"https://github.com/sokrypton/colabfold-agents/issues/{num}"
        return False, "unknown external namespace"
