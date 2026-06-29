def should_alert(report):
    return report["system_health"] in ["WARNING", "CRITICAL"]


def build_alert_message(report):
    system_health = report["system_health"]

    alert_lines = [
        "=== ALERT ===",
        f"System health: {system_health}",
        f"Time: {report['timestamp']}",
        "",
        "Problem metrics:"
    ]

    for metric, data in report["metrics"].items():
        if data["status"] in ["WARNING", "CRITICAL"]:
            alert_lines.append(
                f"- {metric}: {data['value']}% -> {data['status']}"
            )

    return "\n".join(alert_lines)


def send_alert(report):
    if not should_alert(report):
        return

    alert_message = build_alert_message(report)
    print("\n" + alert_message)