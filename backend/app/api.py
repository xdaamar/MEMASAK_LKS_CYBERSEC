"""Router API JSON. Semua data publik disaring lewat store; tidak ada flag/walkthrough terkunci."""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import __version__, config, db, registry, resources, store
from .labs import LabError, manager

router = APIRouter(prefix="/api")


class FlagSubmission(BaseModel):
    flag: str = Field(min_length=1, max_length=256)


class SurrenderBody(BaseModel):
    confirm: bool = False


class TimerBody(BaseModel):
    action: Literal["start", "pause", "reset"]


class NoteBody(BaseModel):
    content: str = Field(max_length=20000)


class ReflectionBody(BaseModel):
    answers: list[str] | None = Field(default=None, max_length=10)
    needs_review: bool | None = None
    mark_reviewed: bool = False


class ResetBody(BaseModel):
    confirm: bool = False


def _challenge_or_404(cid: str) -> dict[str, Any]:
    try:
        return registry.get_challenge(cid)
    except KeyError:
        raise HTTPException(status_code=404, detail="Challenge tidak ditemukan.")


def _conn():
    return db.connect()


@router.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "version": __version__}


@router.get("/meta")
def meta() -> dict[str, Any]:
    return {
        "name": "BELAJAR_MEMASAK_LKS_CYBER",
        "brand": "Dapur LKS",
        "tagline": "Masak skill cyber, satu hari satu challenge.",
        "principle": "Belajar sampai paham, bukan sekadar dapat flag.",
        "version": __version__,
        "total_days": 30,
        "total_challenges": len(registry.load_registry()),
        "scoring": {
            "formula": "skor = max(0, base_points - total_biaya_hint); 0 jika walkthrough dibuka sebelum solve",
            "hint_penalty_locked_after_solve": True,
            "walkthrough_preserves_earned_score": True,
        },
        "safety": "Semua target berjalan lokal di 127.0.0.1 dengan data sintetis. Jangan gunakan teknik ini di sistem tanpa izin.",
        "runtime": {
            "default_host": "127.0.0.1",
            "docker_required": False,
            "vm_required_for_core": False,
            "note": "Boot2Root memakai simulator offline yang jelas; panduan VM tersedia sebagai pengayaan opsional.",
        },
    }


@router.get("/challenges")
def list_challenges(
    domain: str | None = None,
    category: str | None = None,
    difficulty: str | None = None,
    status: str | None = None,
    q: str | None = Query(default=None, max_length=120),
) -> dict[str, Any]:
    conn = _conn()
    try:
        progress_map = store._all_progress(conn)
        items = []
        for ch in registry.ordered_challenges():
            prog = progress_map.get(ch["id"]) or store._blank_progress(ch["id"])
            items.append(store.summary(ch, prog))
        all_domains = sorted({i["domain"] for i in items})
        all_categories = sorted({i["category"] for i in items})
        all_difficulties = ["easy", "medium", "hard"]
        filtered = []
        needle = (q or "").strip().lower()
        for item in items:
            if domain and item["domain"] != domain:
                continue
            if category and item["category"] != category:
                continue
            if difficulty and item["difficulty"] != difficulty:
                continue
            if status and item["progress"]["status"] != status:
                continue
            if needle:
                haystack = " ".join(
                    [
                        item["title"],
                        item["subtitle"],
                        item["domain"],
                        item["category"],
                        item["day"].__str__(),
                        " ".join(item["skills"]),
                        " ".join(item["tags"]),
                    ]
                ).lower()
                if needle not in haystack:
                    continue
            filtered.append(item)
        return {
            "items": filtered,
            "total": len(filtered),
            "filters": {
                "domains": all_domains,
                "categories": all_categories,
                "difficulties": all_difficulties,
                "statuses": list(store.STATUSES),
            },
        }
    finally:
        conn.close()


@router.get("/challenges/{cid}")
def get_challenge(cid: str) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    conn = _conn()
    try:
        prog = store.get_progress(conn, cid)
        unlocked = store.get_unlocked_hints(conn, ch)
        note = store.get_note(conn, cid)
        reflection = store.get_reflection(conn, cid)
        lab_status = manager.status(cid, ch)
        return store.detail(ch, prog, unlocked, note, reflection, lab_status)
    finally:
        conn.close()


@router.post("/challenges/{cid}/submit")
def submit_flag(cid: str, body: FlagSubmission) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    conn = _conn()
    try:
        return store.submit_flag(conn, ch, body.flag)
    finally:
        conn.close()


@router.post("/challenges/{cid}/hints/{level}/unlock")
def unlock_hint(cid: str, level: int) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    conn = _conn()
    try:
        try:
            return store.unlock_hint(conn, ch, level)
        except KeyError:
            raise HTTPException(status_code=404, detail="Level hint tidak ditemukan.")
        except PermissionError as exc:
            raise HTTPException(status_code=409, detail=str(exc))
    finally:
        conn.close()


@router.post("/challenges/{cid}/surrender")
def surrender(cid: str, body: SurrenderBody) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    if not body.confirm:
        raise HTTPException(
            status_code=400,
            detail="Konfirmasi eksplisit diperlukan: kirim {\"confirm\": true} untuk membuka walkthrough.",
        )
    conn = _conn()
    try:
        return store.surrender(conn, ch)
    finally:
        conn.close()


@router.get("/challenges/{cid}/walkthrough")
def get_walkthrough(cid: str) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    conn = _conn()
    try:
        try:
            return store.walkthrough(conn, ch)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
    finally:
        conn.close()


@router.post("/challenges/{cid}/timer")
def timer(cid: str, body: TimerBody) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    conn = _conn()
    try:
        return store.timer_action(conn, ch, body.action)
    finally:
        conn.close()


@router.get("/challenges/{cid}/notes")
def get_note(cid: str) -> dict[str, Any]:
    _challenge_or_404(cid)
    conn = _conn()
    try:
        row = conn.execute(
            "SELECT content, updated_at FROM notes WHERE challenge_id = ?", (cid,)
        ).fetchone()
        return {
            "challenge_id": cid,
            "content": row["content"] if row else "",
            "updated_at": row["updated_at"] if row else None,
        }
    finally:
        conn.close()


@router.put("/challenges/{cid}/notes")
def put_note(cid: str, body: NoteBody) -> dict[str, Any]:
    _challenge_or_404(cid)
    conn = _conn()
    try:
        return store.save_note(conn, cid, body.content)
    finally:
        conn.close()


@router.post("/challenges/{cid}/reflection")
def post_reflection(cid: str, body: ReflectionBody) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    conn = _conn()
    try:
        try:
            return store.save_reflection(conn, ch, body.answers, body.needs_review, body.mark_reviewed)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
    finally:
        conn.close()


@router.get("/challenges/{cid}/attempts")
def get_attempts(cid: str) -> dict[str, Any]:
    _challenge_or_404(cid)
    conn = _conn()
    try:
        rows = conn.execute(
            "SELECT id, submitted_at, correct FROM attempt_log WHERE challenge_id = ? ORDER BY id DESC LIMIT 100",
            (cid,),
        ).fetchall()
        return {
            "challenge_id": cid,
            "attempts": [
                {"id": r["id"], "submitted_at": r["submitted_at"], "correct": bool(r["correct"])}
                for r in rows
            ],
            "note": "Attempt log tidak menyimpan plaintext flag.",
        }
    finally:
        conn.close()


# ---------- labs ----------


@router.post("/challenges/{cid}/lab/start")
def lab_start(cid: str) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    conn = _conn()
    try:
        try:
            status = manager.start(cid, ch)
        except LabError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc))
        store.touch(conn, cid)
        store.log_lab_event(conn, cid, "start", status.get("target_url"))
        return status
    finally:
        conn.close()


@router.post("/challenges/{cid}/lab/stop")
def lab_stop(cid: str) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    conn = _conn()
    try:
        try:
            status = manager.stop(cid, ch)
        except LabError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc))
        store.log_lab_event(conn, cid, "stop")
        return status
    finally:
        conn.close()


@router.post("/challenges/{cid}/lab/reset")
def lab_reset(cid: str, body: ResetBody) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    if not body.confirm:
        raise HTTPException(
            status_code=400,
            detail="Reset lab memerlukan konfirmasi eksplisit: {\"confirm\": true}. Progress belajar tidak dihapus.",
        )
    conn = _conn()
    try:
        try:
            status = manager.reset(cid, ch)
        except LabError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc))
        store.log_lab_event(conn, cid, "reset")
        return status
    finally:
        conn.close()


@router.get("/challenges/{cid}/lab/status")
def lab_status(cid: str) -> dict[str, Any]:
    ch = _challenge_or_404(cid)
    try:
        return manager.status(cid, ch)
    except LabError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc))


@router.get("/challenges/{cid}/files")
def list_files(cid: str) -> dict[str, Any]:
    _challenge_or_404(cid)
    return {"challenge_id": cid, "files": manager.list_files(cid)}


@router.get("/challenges/{cid}/files/{filename}")
def download_file(cid: str, filename: str) -> FileResponse:
    _challenge_or_404(cid)
    try:
        path = manager.resolve_public_file(cid, filename)
    except LabError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc))
    return FileResponse(
        path,
        filename=filename,
        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "no-store"},
    )


# ---------- learning workflow & meta ----------


@router.get("/dashboard")
def dashboard() -> dict[str, Any]:
    conn = _conn()
    try:
        return store.dashboard(conn)
    finally:
        conn.close()


@router.get("/plan")
def plan() -> dict[str, Any]:
    conn = _conn()
    try:
        return store.plan(conn)
    finally:
        conn.close()


@router.get("/skills")
def skills() -> dict[str, Any]:
    conn = _conn()
    try:
        return store.skills(conn)
    finally:
        conn.close()


@router.get("/review")
def review() -> dict[str, Any]:
    conn = _conn()
    try:
        items = store.review_items(conn)
        return {"items": items, "count": len(items)}
    finally:
        conn.close()


@router.get("/resources")
def resource_library() -> dict[str, Any]:
    return {
        "resources": resources.RESOURCES,
        "note": "Resource eksternal bersifat opsional untuk pendalaman; lab tidak membutuhkan internet.",
    }
