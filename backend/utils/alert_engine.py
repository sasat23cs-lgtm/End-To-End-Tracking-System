"""
Evaluates an incoming sensor reading against the thresholds in Config
and creates an Alert row (with severity) if a threshold is breached.
Email/SMS dispatch are stubbed - wire real providers in notifier.py.
"""
from flask import current_app
from backend.extensions import db
from backend.models.alert import Alert
from backend.utils.notifier import send_email_alert, send_sms_alert


def evaluate_reading(reading):
    cfg = current_app.config
    breach = None
    severity = "info"

    if reading.sensor_type == "temperature":
        if reading.value < cfg["TEMP_MIN_C"] or reading.value > cfg["TEMP_MAX_C"]:
            breach = f"Temperature {reading.value}°C outside safe range " \
                     f"({cfg['TEMP_MIN_C']}-{cfg['TEMP_MAX_C']}°C)"
            severity = "critical"

    elif reading.sensor_type == "humidity":
        if reading.value > cfg["HUMIDITY_MAX_PERCENT"]:
            breach = f"Humidity {reading.value}% exceeds max {cfg['HUMIDITY_MAX_PERCENT']}%"
            severity = "warning"

    elif reading.sensor_type == "gas_leakage":
        if reading.value > cfg["GAS_LEAK_THRESHOLD_PPM"]:
            breach = f"Gas leakage detected: {reading.value} ppm (threshold {cfg['GAS_LEAK_THRESHOLD_PPM']} ppm)"
            severity = "critical"

    elif reading.sensor_type == "pressure":
        if reading.value < cfg["PRESSURE_MIN_KPA"] or reading.value > cfg["PRESSURE_MAX_KPA"]:
            breach = f"Pressure {reading.value} kPa outside safe range"
            severity = "warning"

    elif reading.sensor_type == "motion":
        if reading.value > 0:
            breach = "Unexpected motion detected in monitored zone"
            severity = "warning"

    if not breach:
        return None

    alert = Alert(
        title=f"{reading.sensor_type.replace('_', ' ').title()} Alert",
        message=breach,
        severity=severity,
        source="sensor",
        sensor_reading_id=reading.id,
        warehouse_id=reading.warehouse_id,
        shipment_id=reading.shipment_id,
    )
    db.session.add(alert)
    db.session.commit()

    if severity == "critical":
        alert.email_sent = send_email_alert(alert)
        alert.sms_sent = send_sms_alert(alert)
        db.session.commit()

    return alert
