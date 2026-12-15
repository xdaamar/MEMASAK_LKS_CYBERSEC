"""Logika progress, scoring, hint, surrender, timer, catatan, refleksi, dashboard."""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from typing import Any

from . import config, db, flags, registry
from .db import parse_iso, utcnow

STATUSES = ("not_started", "in_progress", "solved", "walkthrough_open")
RUNTIME_LABELS = {
    "artifact": "Artefak offline",
    "service": "Layanan lokal 127.0.0.1",
    "binary": "Binary + target TCP lokal",
    "guided": "Simulasi offline + panduan VM",
}


def _progress_row(conn, challenge_id: str) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT * FROM progress WHERE challenge_id = ?", (challenge_id,)
    ).fetchone()
    return dict(row) if row else None


def _blank_progress(challenge_id: str) -> dict[str, Any]:
    return {
        "challenge_id": challenge_id,
        "status": "not_started",
        "started_at": None,
        "last_active_at": None,
        "solved_at": None,
        "surrendered_at": None,
        "walkthrough_unlocked_at": None,
        "timer_accumulated_sec": 0,
        "timer_started_at": None,
        "hints_unlocked": 0,
        "hints_cost": 0,
        "score": 0,
        "wrong_attempts": 0,
        "total_attempts": 0,
        "reflection_completed_at": None,
        "needs_review": 0,
        "reviewed_at": None,
    }


def get_or_create_progress(conn, challenge_id: str) -> dict[str, Any]:
    row = _progress_row(conn, challenge_id)
    if row is None:
        now = utcnow()
        conn.execute(
            "INSERT OR IGNORE INTO progress (challenge_id, status, started_at, last_active_at) VALUES (?, 'in_progress', ?, ?)",
            (challenge_id, now, now),
        )
        row = _progress_row(conn, challenge_id) or _blank_progress(challenge_id)
    return row


def get_progress(conn, challenge_id: str) -> dict[str, Any]:
    return _progress_row(conn, challenge_id) or _blank_progress(challenge_id)


def touch(conn, challenge_id: str) -> None:
    now = utcnow()
    row = _progress_row(conn, challenge_id)
    if row is None:
        conn.execute(
            "INSERT INTO progress (challenge_id, status, started_at, last_active_at) VALUES (?, 'in_progress', ?, ?)",
            (challenge_id, now, now),
        )
    else:
        if row["status"] == "not_started":
            conn.execute(
                "UPDATE progress SET status = 'in_progress', started_at = COALESCE(started_at, ?), last_active_at = ? WHERE challenge_id = ?",
                (now, now, challenge_id),
            )
        else:
            conn.execute(
                "UPDATE progress SET last_active_at = ? WHERE challenge_id = ?",
                (now, challenge_id),
            )


def timer_state(progress: dict[str, Any], now: datetime | None = None) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    running = progress.get("timer_started_at") is not None
    total = int(progress.get("timer_accumulated_sec") or 0)
    if running:
        started = parse_iso(progress["timer_started_at"])
        if started:
            total += max(0, int((now - started).total_seconds()))
    return {
        "running": running,
        "started_at": progress.get("timer_started_at"),
        "accumulated_seconds": int(progress.get("timer_accumulated_sec") or 0),
        "total_seconds": max(0, total),
    }


def progress_public(challenge: dict[str, Any], progress: dict[str, Any]) -> dict[str, Any]:
    debrief_unlocked = progress["status"] == "solved" or progress["surrendered_at"] is not None
    return {
        "status": progress["status"],
        "started_at": progress["started_at"],
        "last_active_at": progress["last_active_at"],
        "solved_at": progress["solved_at"],
        "surrendered_at": progress["surrendered_at"],
        "walkthrough_unlocked": progress["walkthrough_unlocked_at"] is not None,
        "walkthrough_unlocked_at": progress["walkthrough_unlocked_at"],
        "debrief_unlocked": debrief_unlocked,
        "score": int(progress["score"] or 0),
        "base_points": challenge["base_points"],
        "max_possible_score": max(0, challenge["base_points"] - int(progress["hints_cost"] or 0))
        if progress["surrendered_at"] is None
        else 0,
        "hints_unlocked": int(progress["hints_unlocked"] or 0),
        "hints_total": challenge["hint_count"],
        "hints_cost": int(progress["hints_cost"] or 0),
        "total_attempts": int(progress["total_attempts"] or 0),
        "wrong_attempts": int(progress["wrong_attempts"] or 0),
        "reflection_completed": progress["reflection_completed_at"] is not None,
        "reflection_completed_at": progress["reflection_completed_at"],
        "needs_review": bool(progress["needs_review"]),
        "reviewed_at": progress["reviewed_at"],
        "timer": timer_state(progress),
    }


def summary(challenge: dict[str, Any], progress: dict[str, Any]) -> dict[str, Any]:
    runtime = challenge["runtime"]
    return {
        "id": challenge["id"],
        "day": challenge["day"],
        "slug": challenge["slug"],
        "title": challenge["title"],
        "subtitle": challenge["subtitle"],
        "category": challenge["category"],
        "domain": challenge["domain"],
        "difficulty": challenge["difficulty"],
        "estimated_minutes": challenge["estimated_minutes"],
        "base_points": challenge["base_points"],
        "skills": challenge["skills"],
        "tags": challenge["tags"],
        "enrichment": challenge.get("enrichment", ""),
        "runtime": {
            "type": runtime["type"],
            "label": RUNTIME_LABELS.get(runtime["type"], runtime["type"]),
            "exposure": runtime["exposure"],
            "needs_docker": runtime["needs_docker"],
            "vm_required": runtime["vm_required"],
            "vm_optional": runtime["vm_optional"],
            "isolation": runtime["isolation"],
        },
        "flag_format": challenge["flag"]["format"],
        "hint_count": challenge["hint_count"],
        "hint_costs": challenge["hint_costs"],
        "progress": progress_public(challenge, progress),
    }


def detail(
    challenge: dict[str, Any],
    progress: dict[str, Any],
    unlocked_hints: list[dict[str, Any]],
    note: str,
    reflection: dict[str, Any] | None,
    lab_status: dict[str, Any] | None = None,
) -> dict[str, Any]:
    public = summary(challenge, progress)
    debrief_unlocked = progress["status"] == "solved" or progress["surrendered_at"] is not None
    next_level = int(progress["hints_unlocked"] or 0) + 1
    next_hint = None
    if next_level <= challenge["hint_count"]:
        next_hint = {
            "level": next_level,
            "cost": challenge["hints"][next_level - 1]["cost"],
        }
    public.update(
        {
            "brief_md": challenge["brief_md"],
            "objectives": challenge["objectives"],
            "success_criteria": challenge["success_criteria"],
            "deliverables": challenge["deliverables"],
            "prerequisites": challenge["prerequisites"],
            "safe_scope": challenge["safe_scope"],
            "flag": challenge["flag"],
            "lab": challenge["lab"],
            "runtime_full": challenge["runtime"],
            "hints": unlocked_hints,
            "next_hint": next_hint,
            "hint_costs": challenge["hint_costs"],
            "debrief_unlocked": debrief_unlocked,
            "mitigations": challenge["mitigations"] if debrief_unlocked else [],
            "reflection_questions": challenge["reflection_questions"] if debrief_unlocked else [],
            "debrief_md": challenge["debrief_md"] if debrief_unlocked else None,
            "note": note,
            "reflection": reflection,
            "lab_status": lab_status,
        }
    )
    return public


def get_unlocked_hints(conn, challenge: dict[str, Any]) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT level, unlocked_at FROM hint_unlocks WHERE challenge_id = ? ORDER BY level",
        (challenge["id"],),
    ).fetchall()
    result = []
    for row in rows:
        level = int(row["level"])
        if 1 <= level <= len(challenge["hints"]):
            hint = challenge["hints"][level - 1]
            result.append(
                {
                    "level": level,
                    "title": hint["title"],
                    "body": hint["body"],
                    "cost": hint["cost"],
                    "unlocked_at": row["unlocked_at"],
                }
            )
    return result


def max_possible_score(challenge: dict[str, Any], progress: dict[str, Any]) -> int:
    if progress["surrendered_at"] is not None:
        return 0
    return max(0, challenge["base_points"] - int(progress["hints_cost"] or 0))


def submit_flag(conn, challenge: dict[str, Any], submitted: str) -> dict[str, Any]:
    cid = challenge["id"]
    secret = config.get_flag_secret()
    vault = flags.load_vault()
    progress = get_or_create_progress(conn, cid)
    correct = flags.verify_flag(cid, submitted if isinstance(submitted, str) else "", secret, vault)
    now = utcnow()
    conn.execute("BEGIN")
    try:
        conn.execute(
            "INSERT INTO attempt_log (challenge_id, submitted_at, correct) VALUES (?, ?, ?)",
            (cid, now, 1 if correct else 0),
        )
        already_solved = progress["status"] == "solved"
        if correct:
            if already_solved:
                conn.execute(
                    "UPDATE progress SET total_attempts = total_attempts + 1, last_active_at = ? WHERE challenge_id = ?",
                    (now, cid),
                )
                earned = int(progress["score"] or 0)
                status = "solved"
            else:
                earned = max_possible_score(challenge, progress)
                conn.execute(
                    """
                    UPDATE progress
                    SET status = 'solved', solved_at = ?, last_active_at = ?,
                        total_attempts = total_attempts + 1, score = ?,
                        started_at = COALESCE(started_at, ?)
                    WHERE challenge_id = ?
                    """,
                    (now, now, earned, now, cid),
                )
                status = "solved"
        else:
            status = progress["status"]
            if status == "not_started":
                status = "in_progress"
            conn.execute(
                """
                UPDATE progress
                SET status = ?, started_at = COALESCE(started_at, ?), last_active_at = ?,
                    total_attempts = total_attempts + 1, wrong_attempts = wrong_attempts + 1
                WHERE challenge_id = ?
                """,
                (status, now, now, cid),
            )
            earned = int(progress["score"] or 0)
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    updated = get_or_create_progress(conn, cid)
    return {
        "correct": correct,
        "already_solved": already_solved if correct else False,
        "status": status,
        "score": earned,
        "progress": progress_public(challenge, updated),
        "message": "Flag benar! Refleksi singkat menunggumu di bagian debrief."
        if correct
        else "Flag belum cocok. Coba tinjau bukti dan hipotesismu.",
    }


def unlock_hint(conn, challenge: dict[str, Any], level: int) -> dict[str, Any]:
    cid = challenge["id"]
    if level < 1 or level > len(challenge["hints"]):
        raise KeyError("hint_level")
    progress = get_or_create_progress(conn, cid)
    existing = conn.execute(
        "SELECT unlocked_at FROM hint_unlocks WHERE challenge_id = ? AND level = ?", (cid, level)
    ).fetchone()
    hint = challenge["hints"][level - 1]
    if existing:
        return {
            "level": level,
            "title": hint["title"],
            "body": hint["body"],
            "cost": hint["cost"],
            "unlocked_at": existing["unlocked_at"],
            "already_unlocked": True,
            "progress": progress_public(challenge, progress),
        }
    if level != int(progress["hints_unlocked"] or 0) + 1:
        raise PermissionError("Hint harus dibuka berurutan.")
    now = utcnow()
    conn.execute("BEGIN")
    try:
        conn.execute(
            "INSERT INTO hint_unlocks (challenge_id, level, unlocked_at) VALUES (?, ?, ?)",
            (cid, level, now),
        )
        conn.execute(
            """
            UPDATE progress
            SET hints_unlocked = ?, hints_cost = hints_cost + ?,
                status = CASE WHEN status = 'not_started' THEN 'in_progress' ELSE status END,
                started_at = COALESCE(started_at, ?), last_active_at = ?
            WHERE challenge_id = ?
            """,
            (level, int(hint["cost"]), now, now, cid),
        )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    updated = get_or_create_progress(conn, cid)
    return {
        "level": level,
        "title": hint["title"],
        "body": hint["body"],
        "cost": hint["cost"],
        "unlocked_at": now,
        "already_unlocked": False,
        "progress": progress_public(challenge, updated),
    }


def surrender(conn, challenge: dict[str, Any]) -> dict[str, Any]:
    cid = challenge["id"]
    progress = get_or_create_progress(conn, cid)
    now = utcnow()
    if progress["surrendered_at"] is None:
        conn.execute("BEGIN")
        try:
            new_status = "solved" if progress["status"] == "solved" else "walkthrough_open"
            conn.execute(
                """
                UPDATE progress
                SET surrendered_at = ?, walkthrough_unlocked_at = ?, status = ?,
                    started_at = COALESCE(started_at, ?), last_active_at = ?
                WHERE challenge_id = ?
                """,
                (now, now, new_status, now, now, cid),
            )
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
    updated = get_or_create_progress(conn, cid)
    return {
        "progress": progress_public(challenge, updated),
        "walkthrough_md": challenge["walkthrough_md"],
        "debrief_md": challenge["debrief_md"],
        "mitigations": challenge["mitigations"],
        "reflection_questions": challenge["reflection_questions"],
    }


def walkthrough(conn, challenge: dict[str, Any]) -> dict[str, Any]:
    progress = get_progress(conn, challenge["id"])
    if progress["walkthrough_unlocked_at"] is None:
        raise PermissionError("Walkthrough terkunci. Gunakan aksi menyerah yang eksplisit.")
    return {
        "walkthrough_md": challenge["walkthrough_md"],
        "debrief_md": challenge["debrief_md"],
        "unlocked_at": progress["walkthrough_unlocked_at"],
        "progress": progress_public(challenge, progress),
    }


def timer_action(conn, challenge: dict[str, Any], action: str) -> dict[str, Any]:
    cid = challenge["id"]
    progress = get_or_create_progress(conn, cid)
    now_dt = datetime.now(timezone.utc)
    now = now_dt.isoformat(timespec="seconds")
    if action == "start":
        if progress["timer_started_at"] is None:
            conn.execute(
                "UPDATE progress SET timer_started_at = ?, status = CASE WHEN status = 'not_started' THEN 'in_progress' ELSE status END, started_at = COALESCE(started_at, ?), last_active_at = ? WHERE challenge_id = ?",
                (now, now, now, cid),
            )
    elif action == "pause":
        if progress["timer_started_at"] is not None:
            started = parse_iso(progress["timer_started_at"])
            elapsed = max(0, int((now_dt - started).total_seconds())) if started else 0
            conn.execute(
                "UPDATE progress SET timer_accumulated_sec = timer_accumulated_sec + ?, timer_started_at = NULL, last_active_at = ? WHERE challenge_id = ?",
                (elapsed, now, cid),
            )
    elif action == "reset":
        conn.execute(
            "UPDATE progress SET timer_accumulated_sec = 0, timer_started_at = NULL, last_active_at = ? WHERE challenge_id = ?",
            (now, cid),
        )
    else:
        raise ValueError("action")
    updated = get_or_create_progress(conn, cid)
    return timer_state(updated, now_dt)


def save_note(conn, challenge_id: str, content: str) -> dict[str, Any]:
    now = utcnow()
    conn.execute(
        """
        INSERT INTO notes (challenge_id, content, updated_at) VALUES (?, ?, ?)
        ON CONFLICT(challenge_id) DO UPDATE SET content = excluded.content, updated_at = excluded.updated_at
        """,
        (challenge_id, content, now),
    )
    return {"challenge_id": challenge_id, "content": content, "updated_at": now}


def get_note(conn, challenge_id: str) -> str:
    row = conn.execute("SELECT content FROM notes WHERE challenge_id = ?", (challenge_id,)).fetchone()
    return row["content"] if row else ""


def get_reflection(conn, challenge_id: str) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM reflections WHERE challenge_id = ?", (challenge_id,)).fetchone()
    if not row:
        return {"answers": [], "completed_at": None, "needs_review": False, "updated_at": None}
    try:
        answers = json.loads(row["answers_json"])
    except json.JSONDecodeError:
        answers = []
    return {
        "answers": answers,
        "completed_at": row["completed_at"],
        "needs_review": bool(row["needs_review"]),
        "updated_at": row["updated_at"],
    }


def save_reflection(
    conn,
    challenge: dict[str, Any],
    answers: list[str] | None,
    needs_review: bool | None,
    mark_reviewed: bool,
) -> dict[str, Any]:
    cid = challenge["id"]
    progress = get_progress(conn, cid)
    if progress["status"] not in ("solved", "walkthrough_open") and progress["surrendered_at"] is None:
        raise PermissionError("Debrief terbuka setelah challenge selesai atau walkthrough dibuka.")
    existing = get_reflection(conn, cid)
    now = utcnow()
    if answers is None:
        answers = existing["answers"]
    answers = [str(a) for a in answers][:10]
    completed_at = existing["completed_at"]
    if answers and any(a.strip() for a in answers):
        completed_at = completed_at or now
    final_needs_review = existing["needs_review"] if needs_review is None else bool(needs_review)
    reviewed_at = progress["reviewed_at"]
    if mark_reviewed:
        reviewed_at = now
    conn.execute(
        """
        INSERT INTO reflections (challenge_id, answers_json, completed_at, needs_review, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(challenge_id) DO UPDATE SET
            answers_json = excluded.answers_json,
            completed_at = excluded.completed_at,
            needs_review = excluded.needs_review,
            updated_at = excluded.updated_at
        """,
        (cid, json.dumps(answers), completed_at, 1 if final_needs_review else 0, now),
    )
    conn.execute(
        "UPDATE progress SET reflection_completed_at = ?, needs_review = ?, reviewed_at = ? WHERE challenge_id = ?",
        (completed_at, 1 if final_needs_review else 0, reviewed_at, cid),
    )
    updated = get_or_create_progress(conn, cid)
    return {
        "reflection": get_reflection(conn, cid),
        "progress": progress_public(challenge, updated),
    }


def _all_progress(conn) -> dict[str, dict[str, Any]]:
    rows = conn.execute("SELECT * FROM progress").fetchall()
    return {row["challenge_id"]: dict(row) for row in rows}


def _summaries(conn) -> list[dict[str, Any]]:
    progress_map = _all_progress(conn)
    result = []
    for ch in registry.ordered_challenges():
        prog = progress_map.get(ch["id"]) or _blank_progress(ch["id"])
        result.append(summary(ch, prog))
    return result


def review_items(conn) -> list[dict[str, Any]]:
    progress_map = _all_progress(conn)
    items = []
    for ch in registry.ordered_challenges():
        prog = progress_map.get(ch["id"])
        if not prog:
            continue
        reasons: list[str] = []
        if prog["status"] in ("solved", "walkthrough_open"):
            if prog["reflection_completed_at"] is None:
                reasons.append("reflection_pending")
            if prog["needs_review"]:
                reasons.append("flagged_for_review")
            if (prog["hints_cost"] or 0) > 0 or prog["surrendered_at"] is not None:
                if prog["reviewed_at"] is None:
                    reasons.append("retry_recommended")
        if reasons:
            items.append(
                {
                    "challenge": summary(ch, prog),
                    "reasons": reasons,
                    "reflection": get_reflection(conn, ch["id"]),
                }
            )
    return items


def dashboard(conn) -> dict[str, Any]:
    items = _summaries(conn)
    counts = {s: 0 for s in STATUSES}
    total_score = 0
    max_score = 0
    total_hints = 0
    for item in items:
        status = item["progress"]["status"]
        counts[status] += 1
        total_score += item["progress"]["score"]
        max_score += item["base_points"]
        total_hints += item["progress"]["hints_unlocked"]

    current_day = 30
    for item in items:
        if item["progress"]["status"] not in ("solved", "walkthrough_open"):
            current_day = item["day"]
            break
    today = next((i for i in items if i["day"] == current_day), items[-1])

    progress_map = _all_progress(conn)
    active = [p for p in progress_map.values() if p.get("last_active_at")]
    active.sort(key=lambda p: p.get("last_active_at") or "", reverse=True)
    continue_item = None
    for row in active:
        if row["status"] in ("in_progress", "not_started", "walkthrough_open"):
            ch = registry.get_challenge(row["challenge_id"])
            continue_item = summary(ch, row)
            break
    if continue_item is None:
        continue_item = today
    recent = []
    for row in active[:5]:
        ch = registry.get_challenge(row["challenge_id"])
        recent.append(summary(ch, row))

    domains: dict[str, dict[str, Any]] = {}
    for ch in registry.ordered_challenges():
        prog = progress_map.get(ch["id"]) or _blank_progress(ch["id"])
        d = domains.setdefault(
            ch["domain"],
            {
                "domain": ch["domain"],
                "category": ch["category"],
                "total": 0,
                "solved": 0,
                "walkthrough_open": 0,
                "in_progress": 0,
                "not_started": 0,
                "independent_solved": 0,
                "score": 0,
                "challenge_ids": [],
            },
        )
        d["total"] += 1
        d[prog["status"]] = d.get(prog["status"], 0) + 1
        d["score"] += int(prog["score"] or 0)
        d["challenge_ids"].append(ch["id"])
        if prog["status"] == "solved" and (prog["hints_cost"] or 0) == 0 and prog["surrendered_at"] is None:
            d["independent_solved"] += 1

    attempts_total = conn.execute("SELECT COUNT(*) AS c FROM attempt_log").fetchone()["c"]
    review_due = len(review_items(conn))
    now = datetime.now(timezone.utc)
    first_started = next((t["started_at"] for t in active if t.get("started_at")), None)
    study_days = 0
    if first_started:
        start_dt = parse_iso(first_started)
        if start_dt:
            study_days = max(1, (now - start_dt).days + 1)

    return {
        "totals": {
            "challenges": len(items),
            "solved": counts["solved"],
            "walkthrough_open": counts["walkthrough_open"],
            "in_progress": counts["in_progress"],
            "not_started": counts["not_started"],
            "score": total_score,
            "max_score": max_score,
            "hints_unlocked": total_hints,
            "attempts": attempts_total,
            "review_due": review_due,
            "study_days": study_days,
            "completion_percent": round(
                (counts["solved"] + counts["walkthrough_open"]) * 100 / max(1, len(items))
            ),
        },
        "today": {"day": current_day, "challenge": today},
        "continue": continue_item,
        "daily_grid": [
            {
                "day": i["day"],
                "challenge_id": i["id"],
                "title": i["title"],
                "domain": i["domain"],
                "difficulty": i["difficulty"],
                "status": i["progress"]["status"],
                "score": i["progress"]["score"],
            }
            for i in items
        ],
        "domains": list(domains.values()),
        "recent": recent,
        "review_due_count": review_due,
    }


def plan(conn) -> dict[str, Any]:
    progress_map = _all_progress(conn)
    days = []
    current_day = None
    for ch in registry.ordered_challenges():
        prog = progress_map.get(ch["id"]) or _blank_progress(ch["id"])
        if current_day is None and prog["status"] not in ("solved", "walkthrough_open"):
            current_day = ch["day"]
        days.append(
            {
                "day": ch["day"],
                "week": math.ceil(ch["day"] / 7),
                "challenge": summary(ch, prog),
                "focus": ch["objectives"][0],
                "enrichment": ch.get("enrichment", "Ulangi lab tanpa hint dan tuliskan mitigasinya."),
                "estimated_minutes": ch["estimated_minutes"],
            }
        )
    if current_day is None:
        current_day = 30
    return {
        "current_day": current_day,
        "days": days,
        "weeks": sorted({d["week"] for d in days}),
        "note": "Satu hari berisi sesi inti 1–3 jam dengan latihan inti dan pengayaan opsional.",
    }


def skills(conn) -> dict[str, Any]:
    progress_map = _all_progress(conn)
    domains: dict[str, dict[str, Any]] = {}
    categories: dict[str, dict[str, Any]] = {}
    skills_map: dict[str, dict[str, Any]] = {}
    for ch in registry.ordered_challenges():
        prog = progress_map.get(ch["id"]) or _blank_progress(ch["id"])
        status = prog["status"]
        solved = status == "solved"
        independent = solved and (prog["hints_cost"] or 0) == 0 and prog["surrendered_at"] is None
        for bucket, key in ((domains, ch["domain"]), (categories, ch["category"])):
            b = bucket.setdefault(
                key,
                {
                    "name": key,
                    "total": 0,
                    "solved": 0,
                    "walkthrough_open": 0,
                    "in_progress": 0,
                    "not_started": 0,
                    "independent_solved": 0,
                    "mastery_percent": 0,
                    "challenges": [],
                },
            )
            b["total"] += 1
            b[status] = b.get(status, 0) + 1
            if independent:
                b["independent_solved"] += 1
            b["challenges"].append(
                {
                    "id": ch["id"],
                    "day": ch["day"],
                    "title": ch["title"],
                    "difficulty": ch["difficulty"],
                    "status": status,
                }
            )
            b["mastery_percent"] = round(b["solved"] * 100 / b["total"])
        for skill in ch["skills"]:
            s = skills_map.setdefault(
                skill,
                {"skill": skill, "total": 0, "solved": 0, "challenge_ids": []},
            )
            s["total"] += 1
            if solved:
                s["solved"] += 1
            s["challenge_ids"].append(ch["id"])
    return {
        "domains": sorted(domains.values(), key=lambda d: d["name"]),
        "categories": sorted(categories.values(), key=lambda d: d["name"]),
        "skills": sorted(skills_map.values(), key=lambda s: s["skill"]),
    }


def log_lab_event(conn, challenge_id: str, action: str, detail: str | None = None) -> None:
    conn.execute(
        "INSERT INTO lab_events (challenge_id, action, at, detail) VALUES (?, ?, ?, ?)",
        (challenge_id, action, utcnow(), detail),
    )
