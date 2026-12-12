import time
import random
import requests

API_URL = "http://127.0.0.1:8000"

SAMPLE_PARTS = [
    ("Servo Actuator Housing", "TI-6AL-4V-2026-B1"),
    ("Hydraulic Control Manifold", "AL-7075-2026-B4"),
    ("Electro-Mechanical Valve Body", "SS-316L-2026-B2"),
    ("Flight Control Rotor Shaft", "INCONEL-718-B9"),
]

def run_simulation(cycles=4):
    print("🚀 Starting Live Factory Floor Simulator...\n")

    for i in range(cycles):
        part_name, batch = SAMPLE_PARTS[i % len(SAMPLE_PARTS)]

        # 1. PLM: Register new part
        res = requests.post(f"{API_URL}/parts/", json={
            "part_name": part_name,
            "batch_number": batch
        })
        part = res.json()
        serial_id = part["serial_id"]
        print(f"📦 [PLM] Registered {serial_id} ({part_name})")
        time.sleep(1.5)

        # 2. MES: CNC Machining complete
        requests.post(f"{API_URL}/parts/{serial_id}/events", json={
            "source_system": "MES",
            "event_type": "CNC_MACHINING_COMPLETE",
            "result": "PASS",
            "details": "5-axis milling within ±0.005mm tolerance"
        })
        print(f"⚙️  [MES] {serial_id} machined successfully.")
        time.sleep(1.5)

        # 3. AI_VISION: Randomized defect inspection
        outcome = random.choice(["PASS", "FAIL", "LOW_CONFIDENCE"])

        if outcome == "PASS":
            ai_payload = {
                "source_system": "AI_VISION",
                "event_type": "SURFACE_CRACK_CHECK",
                "result": "PASS",
                "confidence_score": round(random.uniform(0.91, 0.99), 2),
                "details": "No surface anomalies detected"
            }
        elif outcome == "FAIL":
            ai_payload = {
                "source_system": "AI_VISION",
                "event_type": "SURFACE_CRACK_CHECK",
                "result": "FAIL",
                "confidence_score": round(random.uniform(0.88, 0.98), 2),
                "details": "Micro-fracture detected near mounting flange"
            }
        else:
            ai_payload = {
                "source_system": "AI_VISION",
                "event_type": "SURFACE_CRACK_CHECK",
                "result": "PASS",
                "confidence_score": round(random.uniform(0.60, 0.80), 2),
                "details": "Low lighting variance — flagged for human review"
            }

        ai_res = requests.post(f"{API_URL}/parts/{serial_id}/events", json=ai_payload).json()
        print(f"🤖 [AI_VISION] {serial_id} -> {outcome} | Status: {ai_res['updated_status']}")
        time.sleep(1.5)

        # 4. ERP: Attempt to ship the part
        erp_res = requests.post(f"{API_URL}/parts/{serial_id}/events", json={
            "source_system": "ERP",
            "event_type": "SHIPPED",
            "result": "INFO",
            "details": "Automated warehouse dispatch"
        })

        if erp_res.status_code == 400:
            print(f"🛑 [ERP BLOCKED] {serial_id} -> {erp_res.json()['detail']}\n")
        else:
            print(f"🚚 [ERP SHIPPED] {serial_id} dispatched to customer.\n")

        time.sleep(2)

    print("✅ Simulation complete! Refresh your dashboard to inspect all audit trails.")

if __name__ == "__main__":
    run_simulation()