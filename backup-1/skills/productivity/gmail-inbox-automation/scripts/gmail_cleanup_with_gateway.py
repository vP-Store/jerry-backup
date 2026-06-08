#!/usr/bin/env python3
"""Gmail Cleanup + Gateway Watchdog.

1. Führt gmail_cleanup.py aus
2. Prüft ob Gateway läuft
3. Startet Gateway neu falls nötig
4. Gibt alles als eine Nachricht aus

Installation: Kopiere nach ~/AppData/Local/hermes/scripts/ und referenziere
im Cron-Job via "script": "gmail_cleanup_with_gateway.py"
"""

import subprocess
import sys
import time
from pathlib import Path

HERMES_HOME = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = HERMES_HOME / "scripts"


def run_cleanup():
    """Führe Gmail Cleanup aus und gib Output zurück."""
    cleanup_py = SCRIPTS_DIR / "gmail_cleanup.py"
    if not cleanup_py.exists():
        return f"❌ gmail_cleanup.py nicht gefunden unter {cleanup_py}"

    result = subprocess.run(
        [sys.executable, str(cleanup_py)],
        capture_output=True, text=True, timeout=120
    )
    return result.stdout + (result.stderr if result.stderr else "")


def check_gateway():
    """Prüfe ob der Gateway läuft. Restarte falls nötig."""
    try:
        result = subprocess.run(
            ["hermes", "gateway", "status"],
            capture_output=True, text=True, timeout=15
        )
        output = (result.stdout + result.stderr).lower()

        if "running" in output and "pid" in output:
            return "✅ Gateway läuft bereits."
        else:
            print("⚠️ Gateway läuft NICHT — starte neu...")
            restart = subprocess.run(
                ["hermes", "gateway", "restart"],
                capture_output=True, text=True, timeout=30
            )
            time.sleep(5)
            # Prüfe ob's geklappt hat
            verify = subprocess.run(
                ["hermes", "gateway", "status"],
                capture_output=True, text=True, timeout=15
            )
            v_output = (verify.stdout + verify.stderr).lower()
            if "running" in v_output:
                return "✅ Gateway wurde neugestartet und läuft jetzt."
            return f"❌ Gateway-Neustart fehlgeschlagen:\n{verify.stdout}\n{verify.stderr}"
    except Exception as e:
        return f"❌ Gateway-Check fehlgeschlagen: {e}"


def main():
    print("╔══════════════════════════════════════════╗")
    print("║  Gmail Cleanup + Gateway Watchdog        ║")
    print("╚══════════════════════════════════════════╝")
    print()

    # Schritt 1: Mails sortieren
    print("📬 Schritt 1: Gmail Cleanup...")
    cleanup_output = run_cleanup()
    print(cleanup_output)

    # Schritt 2: Gateway checken
    print("\n🔌 Schritt 2: Gateway-Check...")
    gateway_result = check_gateway()
    print(gateway_result)

    # Schritt 3: Fertig
    print("\n✅ Alles erledigt! 👋 Jerry")


if __name__ == "__main__":
    main()
