#!/usr/bin/env python3
"""Deterministic data manager for the english-speaking-coach skill.

Stores learner profile, session logs, and spaced-repetition phrase bank under
~/.workbuddy/english-speaking-coach/ (override with ENGLISH_COACH_DATA_DIR).
Pure standard library; all text files are UTF-8.
"""

import argparse
import json
import os
import re
import sys
import uuid
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

# 7-round spaced repetition inspired by Echo Loop: 6h, 18h, 1d, 2d, 3d, 7d, 14d
INTERVALS_DAYS = [0.25, 0.75, 1, 2, 3, 7, 14]


def data_dir():
    override = os.environ.get("ENGLISH_COACH_DATA_DIR")
    base = Path(override) if override else Path.home() / ".workbuddy" / "english-speaking-coach"
    base.mkdir(parents=True, exist_ok=True)
    return base


def profile_path():
    return data_dir() / "profile.json"


def sessions_path():
    return data_dir() / "sessions.jsonl"


def phrases_path():
    return data_dir() / "phrases.json"


def custom_backgrounds_path():
    return data_dir() / "backgrounds.json"


def builtin_backgrounds_path():
    return Path(__file__).resolve().parent.parent / "assets" / "backgrounds.json"


def branches_path():
    return data_dir() / "branches.json"


def default_branch_state():
    return {
        "active": "",
        "default": "",
        "items": [],
        "settings": {"live_correction": True, "mode": "classic"},
    }


def read_branches():
    state = read_json(branches_path(), None)
    if not isinstance(state, dict):
        return default_branch_state()
    state.setdefault("items", [])
    state.setdefault("settings", {"live_correction": True, "mode": "classic"})
    state["settings"].setdefault("live_correction", True)
    state["settings"].setdefault("mode", "classic")
    return state


def write_branches(state):
    write_json(branches_path(), state)


def active_branch(state):
    items = state.get("items", [])
    for item in items:
        if item.get("id") == state.get("active"):
            return item
    return items[0] if items else None


def all_backgrounds():
    builtin = read_json(builtin_backgrounds_path(), {})
    custom = read_json(custom_backgrounds_path(), [])
    return builtin.get("categories", {}), builtin.get("backgrounds", []) + custom


def find_background(key):
    if not key:
        return None
    _, items = all_backgrounds()
    k = key.strip().lower()
    for item in items:
        if item.get("id", "").lower() == k or item.get("name", "").lower() == k:
            return item
    return None


def reviews_dir():
    d = data_dir() / "reviews"
    d.mkdir(parents=True, exist_ok=True)
    return d


def read_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return default


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_sessions():
    p = sessions_path()
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def append_event(event):
    with sessions_path().open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def due_stamp(value):
    """Normalize a stored due_at (date or datetime) to a comparable datetime string."""
    if not value:
        return "9999-12-31T23:59:59"
    if len(value) == 10:
        return value + "T00:00:00"
    return value


def next_due(step):
    idx = min(max(int(step), 0), len(INTERVALS_DAYS) - 1)
    return (datetime.now() + timedelta(days=INTERVALS_DAYS[idx])).isoformat(timespec="seconds")


def parse_scores(raw):
    if not raw:
        return {}
    scores = {}
    for part in raw.split(","):
        if ":" not in part:
            continue
        k, v = part.split(":", 1)
        try:
            scores[k.strip()] = int(v.strip())
        except ValueError:
            continue
    return scores


def parse_tags(raw):
    return [t.strip() for t in (raw or "").split(",") if t.strip()]


def cmd_init_profile(args):
    now = datetime.now().isoformat(timespec="seconds")
    profile = {
        "level": args.level,
        "goal": args.goal,
        "topics": parse_tags(args.topics),
        "focus": parse_tags(args.focus),
        "accent": args.accent or "US",
        "created_at": now,
        "updated_at": now,
        "session_count": 0,
        "last_recommendation": "",
    }
    write_json(profile_path(), profile)
    emit({"ok": True, "profile": profile})


def cmd_show_profile(args):
    profile = read_json(profile_path(), None)
    if profile is None:
        print("NO_PROFILE")
    else:
        emit(profile)


def cmd_start_session(args):
    now = datetime.now()
    sid = now.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]
    bstate = read_branches()
    branch = None
    if args.branch:
        branch = next((b for b in bstate["items"] if b["id"] == args.branch), None)
        if branch is None:
            emit({"ok": False, "error": "unknown branch: " + args.branch})
            return 2
        bstate["active"] = branch["id"]
        write_branches(bstate)
    elif not args.background:
        branch = active_branch(bstate)

    bg = find_background(args.background) if args.background else None
    if bg is None and branch:
        bg = find_background(branch.get("background", ""))
    if bg is None and not args.background:
        profile = read_json(profile_path(), {})
        bg = find_background(profile.get("background", {}).get("id", ""))
    scenario = args.scenario or (bg.get("id") if bg else "free_talk")
    mode = args.mode if args.mode != "roleplay" else (
        branch.get("mode", "roleplay") if branch else
        (bstate["settings"].get("mode", "classic") and "roleplay"))
    style = branch.get("style", bstate["settings"].get("mode", "classic")) if branch else bstate["settings"].get("mode", "classic")
    event = {
        "event": "start",
        "id": sid,
        "ts": now.isoformat(timespec="seconds"),
        "mode": mode,
        "scenario": scenario,
        "background": bg.get("id") if bg else "",
        "branch": branch.get("id") if branch else "",
        "style": style,
        "live_correction": bool(bstate["settings"].get("live_correction", True)),
    }
    append_event(event)
    emit({"ok": True, "session_id": sid, "mode": mode,
          "scenario": scenario, "background": bg,
          "branch": branch, "style": style,
          "live_correction": bool(bstate["settings"].get("live_correction", True))})


def cmd_list_backgrounds(args):
    categories, items = all_backgrounds()
    if args.category:
        items = [b for b in items if b.get("category") == args.category]
    if args.json:
        emit({"categories": categories, "backgrounds": items})
    else:
        lines = ["可用对话背景（id | 名称 | 分类 | 难度）"]
        for b in items:
            lines.append("{} | {} | {} | {}".format(
                b.get("id", ""), b.get("name", ""),
                categories.get(b.get("category", ""), b.get("category", "")),
                b.get("level", "")))
        print("\n".join(lines))


def apply_background_to_profile(bg):
    profile = read_json(profile_path(), None)
    if profile is None:
        profile = {
            "level": bg.get("level", "B1-B2"),
            "goal": "口语练习",
            "topics": [],
            "focus": [],
            "accent": "US",
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "updated_at": datetime.now().isoformat(timespec="seconds"),
            "session_count": 0,
            "last_recommendation": "",
        }
    profile["background"] = bg
    profile["updated_at"] = datetime.now().isoformat(timespec="seconds")
    write_json(profile_path(), profile)


def cmd_set_background(args):
    key = args.id or args.name
    if not key:
        emit({"ok": False, "error": "provide --id or --name"})
        return 2
    bg = find_background(key)
    if bg is None:
        if not args.name or args.id:
            emit({"ok": False, "error": "unknown background: " + key})
            return 2
        # Auto-create a custom background from the description provided.
        bg = {
            "id": "custom_" + uuid.uuid4().hex[:6],
            "name": args.name.strip(),
            "category": args.category or "custom",
            "role": args.role or "对话搭档",
            "setting": args.setting or args.name.strip(),
            "level": args.level or "B1-B2",
            "opening": args.opening or "",
            "chunks": parse_tags(args.chunks),
        }
        customs = read_json(custom_backgrounds_path(), [])
        customs.append(bg)
        write_json(custom_backgrounds_path(), customs)
    apply_background_to_profile(bg)
    emit({"ok": True, "background": bg})
    return 0


def cmd_branch_options(args):
    """Generate the opening choice cards: learner picks one branch as the default background."""
    categories, items = all_backgrounds()
    preferred = ["on_plane_seatmate", "campus_coffee", "team_standup"]
    chosen = [b for key in preferred for b in items if b.get("id") == key]
    daily = next((b for b in items if b.get("category") == "daily" and b.get("id") not in preferred), None)
    if daily:
        chosen.append(daily)
    for b in items:
        if len(chosen) >= 4:
            break
        if b not in chosen:
            chosen.append(b)
    roles = ["乘客 / 邻座旅客", "顾客 / 咖啡师", "实习生 / 团队成员", "路人 / 对话搭档"]
    options = []
    for idx, b in enumerate(chosen[:4]):
        two_roles = roles[idx % len(roles)]
        your_role, ai_role = [x.strip() for x in two_roles.split(" / ")]
        options.append({
            "option": idx + 1,
            "background_id": b.get("id", ""),
            "name": b.get("name", ""),
            "category": categories.get(b.get("category", ""), b.get("category", "")),
            "setting": b.get("setting", ""),
            "your_role": your_role,
            "ai_role": ai_role,
            "style": "classic" if idx % 2 == 0 else "partner",
            "style_label": "经典模式" if idx % 2 == 0 else "伙伴模式",
            "opening": b.get("opening", ""),
            "chunks": b.get("chunks", [])[:3],
        })
    emit({"ok": True, "count": len(options), "options": options})


def cmd_create_branch(args):
    bg = find_background(args.background)
    if bg is None:
        emit({"ok": False, "error": "unknown background: " + (args.background or "")})
        return 2
    bstate = read_branches()
    now = datetime.now().isoformat(timespec="seconds")
    bid = "br_" + uuid.uuid4().hex[:6]
    item = {
        "id": bid,
        "parent": args.parent or "",
        "name": args.name or bg.get("name", "新分支"),
        "background": bg.get("id", ""),
        "style": args.style,
        "created_at": now,
        "turns": 0,
    }
    bstate["items"].append(item)
    bstate["active"] = bid
    if args.set_default or not bstate.get("default"):
        bstate["default"] = bid
    bstate["settings"]["mode"] = args.style
    write_branches(bstate)
    apply_background_to_profile(bg)
    emit({"ok": True, "branch": item, "background": bg,
          "default": bstate["default"], "settings": bstate["settings"]})
    return 0


def cmd_list_branches(args):
    bstate = read_branches()
    emit(bstate)


def cmd_switch_branch(args):
    bstate = read_branches()
    item = next((b for b in bstate["items"] if b["id"] == args.id), None)
    if item is None:
        emit({"ok": False, "error": "unknown branch: " + args.id})
        return 2
    bstate["active"] = item["id"]
    if args.set_default:
        bstate["default"] = item["id"]
    bstate["settings"]["mode"] = item.get("style", bstate["settings"]["mode"])
    write_branches(bstate)
    bg = find_background(item.get("background", ""))
    if bg:
        apply_background_to_profile(bg)
    emit({"ok": True, "branch": item, "background": bg, "default": bstate["default"]})
    return 0


def cmd_set_mode(args):
    bstate = read_branches()
    bstate["settings"]["mode"] = args.mode
    branch = active_branch(bstate)
    if branch:
        branch["style"] = args.mode
    write_branches(bstate)
    emit({"ok": True, "mode": args.mode, "settings": bstate["settings"]})
    return 0


def cmd_set_correction(args):
    bstate = read_branches()
    bstate["settings"]["live_correction"] = args.on
    write_branches(bstate)
    emit({"ok": True, "live_correction": args.on, "settings": bstate["settings"]})
    return 0


def cmd_log_turn(args):
    events = read_sessions()
    matching = [e for e in events if e.get("id") == args.session]
    if not matching:
        emit({"ok": False, "error": "session not found: " + args.session})
        return 2
    turns = sum(1 for e in matching if e.get("event") == "turn") + 1
    event = {
        "event": "turn",
        "id": args.session,
        "ts": datetime.now().isoformat(timespec="seconds"),
        "turn": turns,
        "user": args.user,
        "tags": parse_tags(args.tags),
        "upgrade": args.upgrade or "",
        "voice": bool(args.voice),
    }
    append_event(event)
    emit({"ok": True, "session_id": args.session, "turn": turns})
    return 0


def cmd_end_session(args):
    events = read_sessions()
    matching = [e for e in events if e.get("id") == args.session]
    if not matching:
        emit({"ok": False, "error": "session not found: " + args.session})
        return 2
    start = next((e for e in matching if e.get("event") == "start"), {})
    turns = [e for e in matching if e.get("event") == "turn"]
    if not any(e.get("event") == "end" for e in matching):
        append_event({
            "event": "end",
            "id": args.session,
            "ts": datetime.now().isoformat(timespec="seconds"),
            "scores": parse_scores(args.scores),
            "note": args.note or "",
        })
    profile = read_json(profile_path(), None)
    if profile is not None:
        profile["session_count"] = int(profile.get("session_count", 0)) + 1
        if args.note:
            profile["last_recommendation"] = args.note
        profile["updated_at"] = datetime.now().isoformat(timespec="seconds")
        write_json(profile_path(), profile)

    # Write a starter review file from the template with collected facts filled in.
    template = (Path(__file__).resolve().parent.parent / "assets" / "session-review-template.md")
    text = template.read_text(encoding="utf-8") if template.exists() else ""
    top_tags = Counter(t for e in turns for t in e.get("tags", [])).most_common(3)
    upgrades = [e["upgrade"] for e in turns if e.get("upgrade")][:3]
    replacements = {
        "{{date}}": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "{{mode}}": start.get("mode", "-"),
        "{{scenario}}": start.get("scenario", "-"),
        "{{turns}}": str(len(turns)),
        "{{session_id}}": args.session,
        "{{chunk_1}}": upgrades[0] if len(upgrades) > 0 else "（待补充）",
        "{{chunk_2}}": upgrades[1] if len(upgrades) > 1 else "（待补充）",
        "{{chunk_3}}": upgrades[2] if len(upgrades) > 2 else "（待补充）",
        "{{meaning_1}}": "",
        "{{meaning_2}}": "",
        "{{meaning_3}}": "",
        "{{error_1}}": ", ".join(t for t, _ in top_tags[:1]) or "（本场未见集中错误）",
        "{{error_2}}": ", ".join(t for t, _ in top_tags[1:2]) or "（待复盘补充）",
        "{{fluency}}": "-", "{{fluency_note}}": "",
        "{{accuracy}}": "-", "{{accuracy_note}}": "",
        "{{lexical}}": "-", "{{lexical_note}}": "",
        "{{pronunciation}}": "-", "{{pronunciation_note}}": "",
        "{{next_step}}": args.note or "（待复盘补充）",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    review_file = reviews_dir() / (args.session + "-review.md")
    review_file.write_text(text, encoding="utf-8")
    tag_counts = dict(Counter(t for e in turns for t in e.get("tags", [])))
    emit({"ok": True, "turns": len(turns), "tag_counts": tag_counts,
          "scores": parse_scores(args.scores), "review_file": str(review_file)})
    return 0


def cmd_add_phrase(args):
    phrases = read_json(phrases_path(), [])
    now = datetime.now().isoformat(timespec="seconds")
    phrases.append({
        "id": uuid.uuid4().hex[:8],
        "text": args.text,
        "meaning": args.meaning or "",
        "context": args.context or "",
        "tag": args.tag or "",
        "created_at": now,
        "step": 0,
        "due_at": next_due(0),
    })
    write_json(phrases_path(), phrases)
    emit({"ok": True, "total": len(phrases), "due_at": phrases[-1]["due_at"]})


def cmd_review_phrase(args):
    phrases = read_json(phrases_path(), [])
    found = next((p for p in phrases if p["id"] == args.id), None)
    if found is None:
        emit({"ok": False, "error": "phrase not found: " + args.id})
        return 2
    found["step"] = min(int(found.get("step", 0)) + 1, len(INTERVALS_DAYS) - 1) if args.ok else 0
    found["due_at"] = next_due(found["step"])
    write_json(phrases_path(), phrases)
    emit({"ok": True, "phrase": found})
    return 0


def cmd_phrases(args):
    phrases = read_json(phrases_path(), [])
    now = datetime.now().isoformat(timespec="seconds")
    due = [p for p in phrases if args.all or due_stamp(p.get("due_at")) <= now]
    emit({"due_count": len(due), "total": len(phrases), "phrases": due[:args.limit]})


def cmd_stats(args):
    events = read_sessions()
    starts = [e for e in events if e.get("event") == "start"]
    turns = [e for e in events if e.get("event") == "turn"]
    ends = [e for e in events if e.get("event") == "end"]
    days = sorted({e.get("ts", "")[:10] for e in events if e.get("ts")})
    today = date.today()
    streak = 0
    cursor = today
    day_set = set(days)
    if cursor.isoformat() not in day_set:
        cursor -= timedelta(days=1)
    while cursor.isoformat() in day_set:
        streak += 1
        cursor -= timedelta(days=1)
    phrases = read_json(phrases_path(), [])
    now = datetime.now().isoformat(timespec="seconds")
    due_count = sum(1 for p in phrases if due_stamp(p.get("due_at")) <= now)
    tags = Counter(t for e in turns for t in e.get("tags", []))
    words = [w.lower() for e in turns for w in re.findall(r"[A-Za-z']+", e.get("user", ""))]
    emit({
        "sessions": len(starts),
        "completed_sessions": len(ends),
        "total_turns": len(turns),
        "voice_turns": sum(1 for e in turns if e.get("voice")),
        "avg_turn_words": round(len(words) / len(turns), 1) if turns else 0,
        "unique_words": len(set(words)),
        "active_days": len(days),
        "streak_days": streak,
        "phrases_total": len(phrases),
        "phrases_due": due_count,
        "top_error_tags": tags.most_common(8),
        "last_active": days[-1] if days else "",
    })


def main():
    parser = argparse.ArgumentParser(description="English Speaking Coach data manager")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init-profile")
    p.add_argument("--level", default="B1")
    p.add_argument("--goal", default="日常交流")
    p.add_argument("--topics", default="")
    p.add_argument("--focus", default="")
    p.add_argument("--accent", choices=["US", "UK"], default="US")
    p.set_defaults(func=cmd_init_profile)

    p = sub.add_parser("show-profile")
    p.set_defaults(func=cmd_show_profile)

    p = sub.add_parser("list-backgrounds")
    p.add_argument("--category", default="")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_list_backgrounds)

    p = sub.add_parser("set-background")
    p.add_argument("--id", default="")
    p.add_argument("--name", default="")
    p.add_argument("--category", default="")
    p.add_argument("--role", default="")
    p.add_argument("--setting", default="")
    p.add_argument("--level", default="")
    p.add_argument("--opening", default="")
    p.add_argument("--chunks", default="")
    p.set_defaults(func=cmd_set_background)

    p = sub.add_parser("start-session")
    p.add_argument("--mode", default="roleplay")
    p.add_argument("--scenario", default="")
    p.add_argument("--background", default="")
    p.add_argument("--branch", default="")
    p.set_defaults(func=cmd_start_session)

    p = sub.add_parser("branch-options")
    p.set_defaults(func=cmd_branch_options)

    p = sub.add_parser("create-branch")
    p.add_argument("--name", default="")
    p.add_argument("--background", required=True)
    p.add_argument("--style", choices=["classic", "partner"], default="classic")
    p.add_argument("--parent", default="")
    p.add_argument("--set-default", action="store_true")
    p.set_defaults(func=cmd_create_branch)

    p = sub.add_parser("list-branches")
    p.set_defaults(func=cmd_list_branches)

    p = sub.add_parser("switch-branch")
    p.add_argument("--id", required=True)
    p.add_argument("--set-default", action="store_true")
    p.set_defaults(func=cmd_switch_branch)

    p = sub.add_parser("set-mode")
    p.add_argument("--mode", choices=["classic", "partner"], required=True)
    p.set_defaults(func=cmd_set_mode)

    p = sub.add_parser("set-correction")
    p.add_argument("--on", action="store_true")
    p.add_argument("--off", action="store_true")
    def _set_correction(a):
        return cmd_set_correction(type("A", (), {"on": not a.off})())
    p.set_defaults(func=_set_correction)

    p = sub.add_parser("log-turn")
    p.add_argument("--session", required=True)
    p.add_argument("--user", default="")
    p.add_argument("--tags", default="")
    p.add_argument("--upgrade", default="")
    p.add_argument("--voice", action="store_true", help="user replied via voice input")
    p.set_defaults(func=cmd_log_turn)

    p = sub.add_parser("end-session")
    p.add_argument("--session", required=True)
    p.add_argument("--scores", default="")
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_end_session)

    p = sub.add_parser("add-phrase")
    p.add_argument("--text", required=True)
    p.add_argument("--meaning", default="")
    p.add_argument("--context", default="", help="original sentence for contextual review")
    p.add_argument("--tag", default="")
    p.set_defaults(func=cmd_add_phrase)

    p = sub.add_parser("review-phrase")
    p.add_argument("--id", required=True)
    p.add_argument("--ok", action="store_true")
    p.set_defaults(func=cmd_review_phrase)

    p = sub.add_parser("phrases")
    p.add_argument("--due", action="store_true")
    p.add_argument("--all", action="store_true")
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=cmd_phrases)

    p = sub.add_parser("stats")
    p.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    rc = args.func(args)
    return rc if isinstance(rc, int) else 0


if __name__ == "__main__":
    sys.exit(main())
