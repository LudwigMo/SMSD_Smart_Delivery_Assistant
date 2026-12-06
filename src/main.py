import csv
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from delivery_rules import get_delivery_recommendation
from storage import init_database, save_attempt


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "packages.csv"


def load_packages():
    """Lädt die Paketdaten aus der CSV-Datei."""

    with DATA_FILE.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        return {
            row["package_id"].strip(): row
            for row in csv.DictReader(file)
        }


def ask_yes_no(question):
    """Akzeptiert nur eindeutige Ja-/Nein-Eingaben."""

    while True:
        answer = input(f"{question} (j/n): ").strip().lower()

        if answer in ("j", "ja"):
            return True

        if answer in ("n", "nein"):
            return False

        print("Bitte j oder n eingeben.")


def ask_failure_reason():
    """Erfasst einen nicht leeren Grund."""

    while True:
        reason = input("Grund für die Nichtzustellung: ").strip()

        if reason:
            return reason

        print("Bitte einen Grund eingeben.")


def confirm_result(action):
    """Erfasst das tatsächliche Ergebnis getrennt von der Empfehlung."""

    if action == "HAND_TO_RECIPIENT":
        completed = ask_yes_no(
            "\nWurde das Paket tatsächlich persönlich übergeben?"
        )

        if completed:
            return "DELIVERED", None

        return "NOT_DELIVERED", ask_failure_reason()

    if action == "PLACE_AT_AUTHORIZED_LOCATION":
        completed = ask_yes_no(
            "\nWurde das Paket tatsächlich am genehmigten Ort abgelegt?"
        )

        if completed:
            return "DELIVERED_TO_SAFE_PLACE", None

        return "NOT_DELIVERED", ask_failure_reason()

    if action == "REDELIVERY":
        confirmed = ask_yes_no(
            "\nDiesen Versuch als nicht zugestellt erfassen?"
        )

        if confirmed:
            return "NOT_DELIVERED", ask_failure_reason()

    # Ohne Bestätigung wird kein Ergebnis gespeichert.
    return None, None


def main():
    init_database()
    packages = load_packages()

    package_id = input("Paketnummer eingeben: ").strip().upper()
    package = packages.get(package_id)

    if package is None:
        result = get_delivery_recommendation(None, False)
        print(f"\nEmpfehlung: {result['message']}")
        return

    # Jeder neue Zustellversuch erhält eine eindeutige ID.
    attempt_id = str(uuid4())
    started_at = datetime.now(timezone.utc).isoformat()

    print(f"\nEmpfänger: {package['recipient_name']}")
    print(f"Adresse: {package['address']}")
    print(f"Etage: {package['floor']}")
    print(f"Hinweis: {package['delivery_note']}")

    recipient_home = ask_yes_no(
        "\nIst der Empfänger zu Hause?"
    )

    result = get_delivery_recommendation(
        package,
        recipient_home,
    )

    if result["action"] == "CHECK_LOCATION":
        print(f"\n{result['message']}")

        accessible = ask_yes_no(
            "Ist der Ablageort zugänglich und nutzbar?"
        )

        result = get_delivery_recommendation(
            package,
            recipient_home,
            dropoff_accessible=accessible,
        )

    print(f"\nAktion: {result['action']}")
    print(f"Empfehlung: {result['message']}")

    actual_status, failure_reason = confirm_result(
        result["action"]
    )

    if actual_status is None:
        print("\nKein bestätigtes Zustellergebnis gespeichert.")
        return

    confirmed_at = datetime.now(timezone.utc).isoformat()

    saved = save_attempt(
        attempt_id=attempt_id,
        package_id=package_id,
        started_at=started_at,
        confirmed_at=confirmed_at,
        recommended_action=result["action"],
        actual_status=actual_status,
        failure_reason=failure_reason,
    )

    if saved:
        print("\nZustellversuch gespeichert.")
        print(f"Paket: {package_id}")
        print(f"Ergebnis: {actual_status}")
        print(f"Versuch-ID: {attempt_id}")
    else:
        print("\nDieser Versuch wurde bereits gespeichert.")


if __name__ == "__main__":
    main()