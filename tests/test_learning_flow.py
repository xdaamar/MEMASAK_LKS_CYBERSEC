"""Test alur belajar: scoring, hint, surrender, refleksi, review, timer, catatan, dashboard."""

from __future__ import annotations

import time

MEDIUM_HINTS_ID = "07-web-ssti-preview"  # base 200, hint 20/30/40
EASY_ID = "08-web-lfi-gateway"  # base 100
WALK_ID = "09-web-xss-guestbook"  # base 200
HARD_ID = "14-crypto-aes-cbc-bitflip"  # base 300


def test_score_math_hints_deduct_then_lock_after_solve(client, expected_flag):
    cid = MEDIUM_HINTS_ID
    detail = client.get(f"/api/challenges/{cid}").json()
    assert detail["base_points"] == 200
    assert detail["hint_costs"] == [20, 30, 40]
    assert detail["progress"]["status"] == "not_started"

    r = client.post(f"/api/challenges/{cid}/hints/1/unlock")
    assert r.status_code == 200
    assert r.json()["progress"]["max_possible_score"] == 180
    assert r.json()["progress"]["status"] == "in_progress"

    # Salah flag tidak mengubah skor/potensi, hanya mencatat attempt.
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": "LKS{salah}"})
    assert r.status_code == 200
    body = r.json()
    assert body["correct"] is False and body["status"] == "in_progress"
    assert body["progress"]["wrong_attempts"] == 1
    assert body["progress"]["total_attempts"] == 1

    client.post(f"/api/challenges/{cid}/hints/2/unlock")
    detail = client.get(f"/api/challenges/{cid}").json()
    assert detail["progress"]["hints_cost"] == 50
    assert detail["progress"]["max_possible_score"] == 150
    assert [h["level"] for h in detail["hints"]] == [1, 2]

    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
    body = r.json()
    assert body["correct"] is True and body["already_solved"] is False
    assert body["status"] == "solved"
    assert body["score"] == 150
    assert body["progress"]["hints_unlocked"] == 2

    # Hint ke-3 setelah solve tidak mengurangi skor yang sudah diperoleh.
    r = client.post(f"/api/challenges/{cid}/hints/3/unlock")
    assert r.status_code == 200
    prog = r.json()["progress"]
    assert prog["hints_unlocked"] == 3
    assert prog["hints_cost"] == 90
    assert prog["score"] == 150
    assert prog["status"] == "solved"
    assert prog["solved_at"] is not None

    # Submit ulang flag benar tetap solved, skor tidak berubah.
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
    body = r.json()
    assert body["correct"] is True and body["already_solved"] is True
    assert body["score"] == 150

    # Hints setelah solve tidak membuka walkthrough dan tidak mengubah status.
    detail = client.get(f"/api/challenges/{cid}").json()
    assert detail["progress"]["walkthrough_unlocked"] is False
    assert detail["progress"]["debrief_unlocked"] is True
    assert detail["progress"]["hints_total"] == 3


def test_solve_without_hints_gets_full_base_score(client, expected_flag):
    for cid, base in ((EASY_ID, 100), (HARD_ID, 300)):
        r = client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
        body = r.json()
        assert body["correct"] is True
        assert body["score"] == base
        assert body["status"] == "solved"


def test_surrender_before_solve_gives_zero_and_preserves_learning_debrief(client, expected_flag):
    cid = WALK_ID
    r = client.post(f"/api/challenges/{cid}/surrender", json={"confirm": True})
    assert r.status_code == 200
    prog = r.json()["progress"]
    assert prog["status"] == "walkthrough_open"
    assert prog["walkthrough_unlocked"] is True
    assert prog["walkthrough_unlocked_at"] is not None
    assert prog["surrendered_at"] is not None
    assert prog["score"] == 0
    assert prog["max_possible_score"] == 0
    assert prog["debrief_unlocked"] is True
    assert r.json()["walkthrough_md"].startswith("# Walkthrough")
    assert r.json()["mitigations"]

    # Surrender kedua idempotent: timestamp walkthrough tidak berubah.
    r2 = client.post(f"/api/challenges/{cid}/surrender", json={"confirm": True})
    assert r2.status_code == 200
    assert r2.json()["progress"]["walkthrough_unlocked_at"] == prog["walkthrough_unlocked_at"]
    assert r2.json()["progress"]["status"] == "walkthrough_open"

    # Solve setelah surrender: status solved, tetapi skor tetap 0.
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
    body = r.json()
    assert body["correct"] is True
    assert body["status"] == "solved"
    assert body["score"] == 0
    prog = body["progress"]
    assert prog["surrendered_at"] is not None
    assert prog["walkthrough_unlocked"] is True
    assert prog["debrief_unlocked"] is True
    assert prog["score"] == 0


def test_surrender_after_solve_preserves_earned_score(client, expected_flag):
    cid = EASY_ID
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
    assert r.json()["score"] == 100
    r = client.post(f"/api/challenges/{cid}/surrender", json={"confirm": True})
    prog = r.json()["progress"]
    assert prog["status"] == "solved"
    assert prog["score"] == 100
    assert prog["walkthrough_unlocked"] is True
    assert prog["surrendered_at"] is not None
    # Skor tetap 100 walau walkthrough dibuka setelah solve.
    detail = client.get(f"/api/challenges/{cid}").json()
    assert detail["progress"]["score"] == 100
    assert detail["progress"]["status"] == "solved"


def test_hints_after_surrender_do_not_restore_or_negative_score(client, expected_flag):
    cid = WALK_ID
    client.post(f"/api/challenges/{cid}/surrender", json={"confirm": True})
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
    assert r.json()["score"] == 0
    r = client.post(f"/api/challenges/{cid}/hints/1/unlock")
    assert r.status_code == 200
    prog = r.json()["progress"]
    assert prog["score"] == 0
    assert prog["status"] == "solved"
    assert prog["hints_cost"] > 0


def test_reflection_and_review_queue_lifecycle(client, expected_flag):
    # 07: solve dengan hint + refleksi needs_review -> flagged + retry.
    client.post(f"/api/challenges/{MEDIUM_HINTS_ID}/hints/1/unlock")
    client.post(f"/api/challenges/{MEDIUM_HINTS_ID}/submit", json={"flag": expected_flag(MEDIUM_HINTS_ID)})
    r = client.get("/api/review").json()
    assert [i["challenge"]["id"] for i in r["items"]] == [MEDIUM_HINTS_ID]
    assert r["items"][0]["reasons"] == ["reflection_pending", "retry_recommended"]

    r = client.post(
        f"/api/challenges/{MEDIUM_HINTS_ID}/reflection",
        json={"answers": ["Saya paham SSTI terjadi karena render_template_string.", "Mitigasi: sandbox/allowlist."], "needs_review": True},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["reflection"]["completed_at"] is not None
    assert body["reflection"]["needs_review"] is True
    assert body["progress"]["reflection_completed"] is True
    assert body["progress"]["needs_review"] is True
    assert body["progress"]["score"] == 180  # skor tidak berubah oleh refleksi

    r = client.get("/api/review").json()
    item = next(i for i in r["items"] if i["challenge"]["id"] == MEDIUM_HINTS_ID)
    assert set(item["reasons"]) == {"flagged_for_review", "retry_recommended"}
    assert item["reflection"]["answers"][0].startswith("Saya paham SSTI")

    # Tandai sudah ditinjau + needs_review false -> hilang dari antrean.
    r = client.post(
        f"/api/challenges/{MEDIUM_HINTS_ID}/reflection",
        json={"answers": None, "needs_review": False, "mark_reviewed": True},
    )
    assert r.status_code == 200
    prog = r.json()["progress"]
    assert prog["reviewed_at"] is not None
    assert prog["needs_review"] is False
    r = client.get("/api/review").json()
    assert MEDIUM_HINTS_ID not in [i["challenge"]["id"] for i in r["items"]]

    # 08: solve tanpa hint, lalu tulis refleksi -> antrean bersih.
    client.post(f"/api/challenges/{EASY_ID}/submit", json={"flag": expected_flag(EASY_ID)})
    items = client.get("/api/review").json()["items"]
    assert [i["challenge"]["id"] for i in items] == [EASY_ID]
    assert items[0]["reasons"] == ["reflection_pending"]
    client.post(f"/api/challenges/{EASY_ID}/reflection", json={"answers": ["Refleksi LFI selesai."], "needs_review": False})
    assert client.get("/api/review").json()["items"] == []
    assert client.get("/api/dashboard").json()["totals"]["review_due"] == 0

    # 09: surrender sebelum solve -> walkthrough_open tetap perlu refleksi.
    client.post(f"/api/challenges/{WALK_ID}/surrender", json={"confirm": True})
    items = client.get("/api/review").json()["items"]
    walk_item = next(i for i in items if i["challenge"]["id"] == WALK_ID)
    assert walk_item["challenge"]["progress"]["status"] == "walkthrough_open"
    assert "reflection_pending" in walk_item["reasons"]
    assert "retry_recommended" in walk_item["reasons"]
    client.post(
        f"/api/challenges/{WALK_ID}/reflection",
        json={"answers": ["Belajar stored XSS + HttpOnly."], "needs_review": False, "mark_reviewed": True},
    )
    items = client.get("/api/review").json()["items"]
    assert WALK_ID not in [i["challenge"]["id"] for i in items]


def test_reflection_answers_limited_and_empty_answers_not_completed(client, expected_flag):
    cid = EASY_ID
    client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
    r = client.post(f"/api/challenges/{cid}/reflection", json={"answers": ["   ", ""], "needs_review": False})
    assert r.status_code == 200
    assert r.json()["reflection"]["completed_at"] is None
    assert r.json()["progress"]["reflection_completed"] is False
    r = client.post(f"/api/challenges/{cid}/reflection", json={"answers": [f"a{i}" for i in range(20)]})
    assert r.status_code == 422


def test_timer_start_pause_resume_reset(client):
    cid = EASY_ID
    detail = client.get(f"/api/challenges/{cid}").json()
    assert detail["progress"]["timer"] == {
        "running": False,
        "started_at": None,
        "accumulated_seconds": 0,
        "total_seconds": 0,
    }
    r = client.post(f"/api/challenges/{cid}/timer", json={"action": "start"})
    assert r.status_code == 200 and r.json()["running"] is True
    time.sleep(1.15)
    r = client.post(f"/api/challenges/{cid}/timer", json={"action": "pause"})
    paused = r.json()
    assert paused["running"] is False
    assert paused["accumulated_seconds"] >= 1
    acc = paused["accumulated_seconds"]

    # Pause kedua tidak menambah waktu.
    time.sleep(0.2)
    r = client.post(f"/api/challenges/{cid}/timer", json={"action": "pause"})
    assert r.json()["accumulated_seconds"] == acc

    r = client.post(f"/api/challenges/{cid}/timer", json={"action": "start"})
    assert r.json()["running"] is True
    assert r.json()["accumulated_seconds"] == acc
    r = client.post(f"/api/challenges/{cid}/timer", json={"action": "reset"})
    assert r.json()["running"] is False
    assert r.json()["accumulated_seconds"] == 0
    assert r.json()["total_seconds"] == 0
    assert client.post(f"/api/challenges/{cid}/timer", json={"action": "lompat"}).status_code == 422


def test_notes_crud_isolated_per_challenge(client):
    a, b = EASY_ID, WALK_ID
    assert client.get(f"/api/challenges/{a}/notes").json()["content"] == ""
    r = client.put(f"/api/challenges/{a}/notes", json={"content": "Hipotesis: cek parameter name"})
    assert r.status_code == 200
    assert r.json()["content"] == "Hipotesis: cek parameter name"
    assert client.get(f"/api/challenges/{a}/notes").json()["content"] == "Hipotesis: cek parameter name"
    assert client.get(f"/api/challenges/{b}/notes").json()["content"] == ""
    r = client.put(f"/api/challenges/{a}/notes", json={"content": "x" * 20001})
    assert r.status_code == 422
    r = client.put(f"/api/challenges/{a}/notes", json={"content": "Catatan diperbarui"})
    assert r.json()["content"] == "Catatan diperbarui"


def test_dashboard_plan_skills_reflect_progress(client, expected_flag):
    base = client.get("/api/dashboard").json()
    assert base["totals"]["challenges"] == 30
    assert base["totals"]["solved"] == 0
    assert base["totals"]["not_started"] == 30
    assert base["totals"]["score"] == 0
    assert base["totals"]["max_score"] == 4800
    assert base["today"]["day"] == 1
    assert len(base["daily_grid"]) == 30
    assert len(base["domains"]) == 10

    # Solve 07 (medium 200) dengan hint 1 (20) -> 180; solve 08 (easy 100) tanpa hint -> 100.
    client.post(f"/api/challenges/{MEDIUM_HINTS_ID}/hints/1/unlock")
    client.post(f"/api/challenges/{MEDIUM_HINTS_ID}/submit", json={"flag": expected_flag(MEDIUM_HINTS_ID)})
    client.post(f"/api/challenges/{EASY_ID}/submit", json={"flag": expected_flag(EASY_ID)})

    dash = client.get("/api/dashboard").json()
    assert dash["totals"]["solved"] == 2
    assert dash["totals"]["score"] == 280
    assert dash["totals"]["hints_unlocked"] == 1
    assert dash["totals"]["attempts"] == 2
    assert dash["totals"]["review_due"] == 2
    assert dash["totals"]["completion_percent"] == 7  # round(2/30*100)=7
    assert dash["today"]["day"] == 1
    # Semua item aktif sudah solved -> continue fallback ke challenge hari aktif (hari 1).
    assert dash["continue"]["id"] == "01-linux-ssh-sudo-audit"
    assert dash["domains"][2]["domain"] == "Offensive Web" or any(d["domain"] == "Offensive Web" for d in dash["domains"])
    web = next(d for d in dash["domains"] if d["domain"] == "Offensive Web")
    assert web["solved"] == 2 and web["score"] == 280
    assert web["independent_solved"] == 1
    grid = {g["challenge_id"]: g for g in dash["daily_grid"]}
    assert grid[MEDIUM_HINTS_ID]["status"] == "solved"
    assert grid[MEDIUM_HINTS_ID]["score"] == 180
    assert len(dash["recent"]) == 2

    plan = client.get("/api/plan").json()
    assert plan["current_day"] == 1
    assert plan["weeks"] == [1, 2, 3, 4, 5]
    assert len(plan["days"]) == 30
    assert plan["days"][7]["challenge"]["id"] == EASY_ID
    assert plan["days"][7]["challenge"]["progress"]["score"] == 100
    assert all(d["focus"] for d in plan["days"])

    skills = client.get("/api/skills").json()
    assert len(skills["domains"]) >= 9
    web_bucket = next(b for b in skills["domains"] if b["name"] == "Offensive Web")
    assert web_bucket["solved"] == 2 and web_bucket["total"] == 7
    assert web_bucket["independent_solved"] == 1
    assert web_bucket["mastery_percent"] == round(2 / 7 * 100)
    assert all(len(b["challenges"]) == b["total"] for b in skills["categories"])
    assert all(s["solved"] <= s["total"] for s in skills["skills"])
    # Skill yang diajarkan 07 sekarang terhitung selesai.
    from backend.app import registry

    for skill in registry.get_challenge(MEDIUM_HINTS_ID)["skills"]:
        entry = next(s for s in skills["skills"] if s["skill"] == skill)
        assert entry["solved"] >= 1


def test_catalog_filters_and_search(client):
    all_items = client.get("/api/challenges").json()
    assert all_items["total"] == 30
    assert len(all_items["items"]) == 30
    assert len(all_items["filters"]["domains"]) == 10

    crypto = client.get("/api/challenges", params={"domain": "Kriptografi"}).json()
    assert crypto["total"] == 4
    assert all(i["domain"] == "Kriptografi" for i in crypto["items"])

    hard = client.get("/api/challenges", params={"difficulty": "hard"}).json()
    assert hard["total"] > 0 and all(i["difficulty"] == "hard" for i in hard["items"])

    search = client.get("/api/challenges", params={"q": "ssti"}).json()
    assert [i["id"] for i in search["items"]] == [MEDIUM_HINTS_ID]

    # Status filter bekerja dari database.
    client.post(f"/api/challenges/{EASY_ID}/submit", json={"flag": "salah"})
    inprog = client.get("/api/challenges", params={"status": "in_progress"}).json()
    assert [i["id"] for i in inprog["items"]] == [EASY_ID]
    none = client.get("/api/challenges", params={"status": "solved"}).json()
    assert none["total"] == 0


def test_resources_endpoint_returns_real_categories(client):
    data = client.get("/api/resources").json()
    assert data["resources"]
    for item in data["resources"]:
        assert item["url"].startswith("https://")
        assert item["title"] and item["description"]
        assert isinstance(item["related_days"], list) and item["related_days"]
        assert all(1 <= d <= 30 for d in item["related_days"])
