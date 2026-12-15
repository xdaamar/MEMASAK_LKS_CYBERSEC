# Walkthrough — PowerShell Encoded Command

1. Temukan event:

   ```bash
   python3 - <<'PY'
   import json
   data = json.load(open("security_events.json"))
   for ev in data["events"]:
       if ev.get("EventID") == 4688 and "powershell" in ev.get("NewProcessName", "").lower():
           print(ev["time"], ev["CommandLine"])
   PY
   ```

2. Dekode:

   ```python
   import base64, json, re
   data = json.load(open("security_events.json"))
   for ev in data["events"]:
       if ev.get("EventID") == 4688 and "-Enc" in ev.get("CommandLine", ""):
           enc = re.search(r"-Enc\s+(\S+)", ev["CommandLine"]).group(1)
           script = base64.b64decode(enc).decode("utf-16le")
           print(script)
   ```

   Hasilnya menyerupai:

   ```powershell
   $t = 'LKS{...}'; $env:TEMP + '\' + ($t.Substring(4,4)) | Out-Null; Write-Output $t
   ```

   Flag adalah string `LKS{...}` di dalam variabel `$t`. Submit flag.

3. Catatan tambahan: event 1102 (audit log cleared) tidak lama setelah eksekusi adalah
   indikator anti-forensik yang menguatkan kecurigaan.

# Mitigasi

- Aktifkan PowerShell Script Block Logging (4104) dan Module Logging; kirim ke SIEM.
- Blokir atau alarmi `powershell.exe -Enc` dari proses Office/browser/user biasa.
- Gunakan Constrained Language Mode, AppLocker/WDAC, dan lindungi log dengan WEF/immutable storage.
- Selidiki akun `petugas` (kemungkinan akun korban) dan reset kredensialnya.
