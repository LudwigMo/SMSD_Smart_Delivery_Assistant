def get_delivery_recommendation(
    package,
    recipient_home,
    dropoff_accessible=None,
):
    """Generate a recommendation without confirming delivery."""
    #package：从CSV读取的包裹信息；查不到时为`None`
    if package is None:
        return {
            "action": "CHECK_PACKAGE",
            "message": "Paket nicht gefunden. Bitte Paketnummer prüfen.",
        }

    if not package.get("package_id") or not package.get("address"):
        return {
            "action": "CHECK_DATA",
            "message": "Paketdaten unvollständig. Bitte Daten prüfen.",
        }
    #recipient_home: 收件人是否在家：`True`或`False`
    if recipient_home:
        return {
            "action": "HAND_TO_RECIPIENT",
            "message": "Paket persönlich übergeben und anschließend bestätigen.",
        }

    # CSV values are strings: explicitly check "true" and "false".
    authorization = str(
        package.get("dropoff_authorized", "")
    ).strip().lower()

    if authorization not in ("true", "false"):
        return {
            "action": "CHECK_DATA",
            "message": "Ablagegenehmigung unklar. Bitte Daten prüfen.",
        }

    if authorization == "false":
        return {
            "action": "REDELIVERY",
            "message": (
                "Keine Ablagegenehmigung. Nicht ablegen. "
                "Erneute Zustellung im Demo-Ablauf vorsehen."
            ),
        }

    location = str(
        package.get("dropoff_location", "")
    ).strip()

    if not location:
        return {
            "action": "CHECK_DATA",
            "message": "Ablagegenehmigung vorhanden, aber Ablageort fehlt.",
        }
    #dropoff_accessible： 放置地点是否可用：`True`、`False`；尚未检查时为`None`
    if dropoff_accessible is None:
        return {
            "action": "CHECK_LOCATION",
            "message": f"Ist der genehmigte Ablageort zugänglich? {location}",
        }

    if not dropoff_accessible:
        return {
            "action": "REDELIVERY",
            "message": (
                "Ablageort nicht zugänglich. Nicht ablegen. "
                "Erneute Zustellung im Demo-Ablauf vorsehen."
            ),
        }

    return {
        "action": "PLACE_AT_AUTHORIZED_LOCATION",
        "message": (
            f"Paket am genehmigten Ablageort ablegen: {location}. "
            "Anschließend die tatsächliche Ablage bestätigen."
        ),
    }