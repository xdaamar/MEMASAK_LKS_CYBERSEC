# 08 — Acceptance Tests

Definisi selesai dapat diuji. Setiap butir merujuk otomatis ke test di `tests/` atau
langkah manual yang terdokumentasi.

## 1. Kontrak paket spesifikasi

| Kriteria | Bukti otomatis |
| --- | --- |
| Semua dokumen wajib `docs/00`–`docs/10`, katalog, brand, README, status, test report, security notes ada dan tidak kosong | `python3 tests/validate_spec_pack.py`; `tests/test_registry_spec.py::test_handoff_documents_present` |
| 30 folder challenge dengan 5 berkas wajib, ID cocok folder, hari 1–30 unik | `test_exactly_30_challenge_folders_with_required_files`, validator |
| Semua manifest valid terhadap JSON Schema; schema tidak memuat walkthrough/flag | `test_all_manifests_validate_against_schema`, `test_manifest_does_not_leak_solution_fields_to_public_contract` |
| Distribusi runtime artifact 17 / service 8 / binary 2 / guided 3 | `test_registry_loads_and_classifies_runtimes`, validator |
| Setiap challenge ≥3 hint berurutan, biaya > 0, unik, non-spoiler; brief/walkthrough/debrief cukup | `test_every_challenge_has_at_least_three_progressive_hints`, validator |
| Guided Boot2Root jujur (`vm_required=false`, `vm_optional=true`, simulator, `VM_GUIDE.md`, teks simulasi) | `test_guided_runtime_is_honest_about_simulation`, validator |
| Tidak ada token flag nyata di berkas publik challenge | `test_public_challenge_text_never_contains_real_flag_token`, validator |
| Katalog menyebut ke-30 ID | validator |

## 2. API dan keamanan

| Kriteria | Bukti otomatis |
| --- | --- |
| API publik tidak membocorkan flag, digest vault, secret, walkthrough, hint/debrief terkunci | `tests/test_api_security.py::test_public_api_never_leaks_flags_digests_or_secret`, `test_locked_hints_bodies_not_exposed_until_unlocked` |
| Hint hanya terbuka berurutan, idempoten, biaya benar | `test_hint_unlock_is_progressive_and_server_side`, `tests/test_learning_flow.py::test_score_math_hints_deduct_then_lock_after_solve` |
| Walkthrough 403 sampai surrender eksplisit, bahkan setelah solve | `test_walkthrough_requires_explicit_surrender_even_after_solve` |
| Debrief/refleksi terkunci sebelum solve/surrender | `test_debrief_and_reflection_locked_until_solved_or_surrendered` |
| `attempt_log` dan DB tidak menyimpan plaintext flag | `test_attempt_log_never_stores_plaintext_flag_and_api_hides_it` |
| Vault & secret hashed/0600, secret 256-bit | `test_vault_and_secret_files_are_hashed_and_private` |
| Bundle frontend bebas flag/walkthrough/secret | `test_frontend_bundle_contains_no_flags_walkthroughs_or_secrets` |
| Security header ada | `test_security_headers_present` |
| Traversal, symlink, nama file tidak valid ditolak | `test_file_download_rejects_traversal_and_symlink` |
| Input malformed ditolak (submit, timer, refleksi, notes, reset) | `test_api_rejects_malformed_inputs` |
| Reset lab wajib `{confirm:true}` dan tidak menghapus progress | `test_reset_lab_requires_confirm_and_preserves_learning_progress` |
| Route API tak dikenal mengembalikan 404 JSON, bukan SPA | `test_unknown_api_route_is_404_json_not_spa` |

## 3. Alur belajar dan scoring

| Kriteria | Bukti otomatis |
| --- | --- |
| Solve tanpa hint mendapat base score penuh | `tests/test_learning_flow.py::test_solve_without_hints_gets_full_base_score` |
| Surrender sebelum solve: skor 0, walkthrough/debrief terbuka, submit kemudian tetap 0 | `test_surrender_before_solve_gives_zero_and_preserves_learning_debrief` |
| Surrender setelah solve: status solved & skor tetap | `test_surrender_after_solve_preserves_earned_score` |
| Hint setelah surrender tidak menambah/mengurangi skor negatif | `test_hints_after_surrender_do_not_restore_or_negative_score` |
| Refleksi, needs_review, review queue, mark reviewed | `test_reflection_and_review_queue_lifecycle` |
| Refleksi menjawab pertanyaan; jawaban kosong tidak dianggap selesai; maks 10 | `test_reflection_answers_limited_and_empty_answers_not_completed` |
| Timer start/pause/resume/reset | `test_timer_start_pause_resume_reset` |
| Catatan per challenge tersimpan | `test_notes_crud_isolated_per_challenge` |
| Dashboard, rencana 30 hari, peta skill konsisten dengan progress | `test_dashboard_plan_skills_reflect_progress` |
| Filter katalog domain/kesulitan/status/pencarian | `test_catalog_filters_and_search` |
| Resource eksternal lengkap dengan kategori | `test_resources_endpoint_returns_real_categories` |

## 4. Siklus hidup lab

| Kriteria | Bukti otomatis |
| --- | --- |
| Artifact: prepare, daftar, unduh, stop | `tests/test_labs_lifecycle.py::test_artifact_lab_prepare_list_download_stop` |
| Guided: menyiapkan simulator + README + VM_GUIDE | `test_guided_lab_prepares_simulator_and_docs` |
| Service: start → bind loopback → pidfile → health → stop; port tertutup | `test_service_lab_start_health_loopback_stop` |
| Binary: TCP target start → stop | `test_binary_lab_tcp_target_start_and_stop` |
| Reset memulihkan workspace dari build pristine | `test_reset_restores_workspace_from_pristine_build` |
| Pidfile stale berisi PID asing tidak membunuh proses asing | `test_stop_never_kills_foreign_pid_from_stale_pidfile` |
| Endpoint tak dikenal 404; challenge tak dikenal 404 | `test_lab_endpoints_404_unknown_and_require_challenge` |

## 5. Ke-30 challenge dapat diselesaikan lewat jalur peserta

| Grup | Test |
| --- | --- |
| 05–10, 14, 26 (layanan Flask loopback) dan 19–20 (binary TCP) | `tests/test_live_challenges.py::test_live_challenge_solved_via_real_target` — start lab → eksploit target nyata → submit flag → stop |
| 01–04 (hardening), 11–13, 15–18, 21–25, 30 (artefak offline) | `tests/test_offline_challenges.py` — start → baca/analisis artefak workspace → submit |
| 27–29 (Boot2Root) | `tests/test_offline_challenges.py::test_guided_simulator_challenge` — start → jalankan `boot2root_sim.py` → flag → submit |

## 6. UI Playwright

`npm run test:ui` (`tests/ui/run_ui_tests.mjs`, 22 skenario, 0 console/page error):

- Dashboard: hero, CTA, grid 30 hari.
- Katalog: filter domain (Kriptografi → 4), pencarian “ssti” → SSTI Preview Invoice,
  empty state + bersihkan filter.
- Mobile 390×844: drawer buka/tutup, navigasi menutup drawer, tanpa overflow horizontal.
- Challenge 06 live: start lab, target URL tampil, SQLi nyata via fetch, flag salah
  ditolak, flag benar diterima, skor `100 / 100`, status `Selesai`, 2 attempt tanpa
  plaintext; catatan tersimpan dan persisten setelah reload; debrief + mitigasi +
  refleksi (needs_review); timer start/pause/reset; stop lab menghilangkan target URL.
- Challenge 08: hint 1 membuka (skor potensial 100 → 90, hint 3 tetap terkunci); modal
  surrender: batal mempertahankan kunci & skor 90; konfirmasi membuka walkthrough,
  skor 0, status `Walkthrough terbuka`, debrief/refleksi terlihat; modal berada di
  dalam viewport dan backdrop menutup penuh.
- Challenge 27 guided: banner jujur, tombol siapkan menampilkan tautan
  `boot2root_sim.py` dan `VM_GUIDE.md`, tanpa `target_url`.
- Challenge 01 artifact: tautan unduhan `baseline.md` tampil.
- Review queue: 06 (flagged/retry) & 08 (refleksi tertunda); tandai 06 ditinjau
  menghapus hanya 06.
- Rute `/rencana`, `/skill`, `/referensi`, dan halaman 404 tampil.

## 7. Screenshot dan setup bersih

| Kriteria | Bukti |
| --- | --- |
| 16 screenshot UI desktop/mobile tersedia dan dapat direproduksi | `npm run screenshots` → `docs/screenshots/` |
| Salinan bersih tanpa `node_modules`/`dist`/`data` dapat di-setup, dijalankan, dan lulus pemeriksaan runtime | `bash scripts/verify_clean_setup.sh` (SPA, 30 challenge, guided honest, API tanpa flag leak, vault 0600, port tertutup setelah SIGTERM) |

## 8. Status kelulusan terakhir

Lihat `docs/TEST_REPORT.md` untuk jumlah test, durasi, dan output aktual verifikasi
terakhir; lihat `docs/IMPLEMENTATION_STATUS.md` untuk ringkasan status akhir.
