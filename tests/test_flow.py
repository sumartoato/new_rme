from tests.conftest import auth_headers, login, make_user


def test_end_to_end_patient_journey(client, db_session):
    make_user(db_session, "admin1", "admin")
    make_user(db_session, "front1", "pendaftaran")
    make_user(db_session, "doc1", "dokter")
    make_user(db_session, "pharm1", "farmasi")
    make_user(db_session, "cashier1", "kasir")

    admin_token = login(client, "admin1")
    front_token = login(client, "front1")
    doc_token = login(client, "doc1")
    pharm_token = login(client, "pharm1")
    cashier_token = login(client, "cashier1")

    # Master data setup (admin)
    poli = client.post(
        "/api/poli", json={"code": "POL-UMUM", "name": "Poli Umum"}, headers=auth_headers(admin_token)
    ).json()
    doctor = client.post(
        "/api/doctors", json={"name": "Dr. Test"}, headers=auth_headers(admin_token)
    ).json()
    icd10 = client.post(
        "/api/icd10", json={"code": "A09", "description": "Diare"}, headers=auth_headers(admin_token)
    ).json()
    drug = client.post(
        "/api/drugs",
        json={"code": "OBT-TEST", "name": "Paracetamol", "stock_qty": 100, "price": 5000},
        headers=auth_headers(admin_token),
    ).json()

    # Registration (pendaftaran)
    patient = client.post(
        "/api/patients",
        json={"name": "Budi Santoso", "gender": "L"},
        headers=auth_headers(front_token),
    ).json()
    assert patient["mrn"].startswith("MRN-")

    registration = client.post(
        "/api/registrations",
        json={"patient_id": patient["id"], "poli_id": poli["id"], "doctor_id": doctor["id"]},
        headers=auth_headers(front_token),
    ).json()
    assert registration["registration_number"].startswith("REG-")

    ticket = client.post(
        "/api/queue",
        json={"registration_id": registration["id"], "poli_id": poli["id"]},
        headers=auth_headers(front_token),
    ).json()
    assert ticket["queue_number"] == "001"

    # Clinical encounter (dokter)
    encounter = client.post(
        "/api/encounters",
        json={
            "patient_id": patient["id"],
            "registration_id": registration["id"],
            "doctor_id": doctor["id"],
            "poli_id": poli["id"],
        },
        headers=auth_headers(doc_token),
    ).json()
    assert encounter["encounter_number"].startswith("ENC-")

    anamnesis_res = client.put(
        f"/api/encounters/{encounter['id']}/anamnesis",
        json={"chief_complaint": "Demam 2 hari"},
        headers=auth_headers(doc_token),
    )
    assert anamnesis_res.status_code == 200

    vital_res = client.post(
        f"/api/encounters/{encounter['id']}/vital-signs",
        json={"height_cm": 170, "weight_kg": 70, "systolic": 120, "diastolic": 80},
        headers=auth_headers(doc_token),
    )
    assert vital_res.status_code == 201
    assert vital_res.json()["bmi"] == 24.22

    soap_res = client.post(
        f"/api/encounters/{encounter['id']}/soap",
        json={"subjective": "Demam", "assessment": "Diare akut", "plan": "Rehidrasi"},
        headers=auth_headers(doc_token),
    )
    assert soap_res.status_code == 201

    diag_res = client.post(
        f"/api/encounters/{encounter['id']}/diagnoses",
        json={"icd10_id": icd10["id"], "diagnosis_type": "primary"},
        headers=auth_headers(doc_token),
    )
    assert diag_res.status_code == 201

    prescription = client.post(
        f"/api/encounters/{encounter['id']}/prescriptions",
        json={"items": [{"drug_id": drug["id"], "quantity": 10, "dosage": "500mg", "frequency": "3x1"}]},
        headers=auth_headers(doc_token),
    ).json()
    assert prescription["status"] == "pending"
    item_id = prescription["items"][0]["id"]

    # Pharmacy dispensing (farmasi)
    pending = client.get("/api/pharmacy/prescriptions/pending", headers=auth_headers(pharm_token)).json()
    assert any(p["id"] == prescription["id"] for p in pending)

    dispense_res = client.post(
        "/api/pharmacy/dispense",
        json={
            "prescription_id": prescription["id"],
            "items": [{"prescription_item_id": item_id, "quantity_dispensed": 10}],
        },
        headers=auth_headers(pharm_token),
    )
    assert dispense_res.status_code == 201

    drug_after = client.get("/api/drugs", headers=auth_headers(pharm_token)).json()
    dispensed_drug = next(d for d in drug_after if d["id"] == drug["id"])
    assert dispensed_drug["stock_qty"] == 90

    # Billing (kasir)
    invoice = client.post(
        "/api/billing/invoices",
        json={
            "patient_id": patient["id"],
            "encounter_id": encounter["id"],
            "items": [
                {"description": "Konsultasi Dokter Umum", "category": "konsultasi", "qty": 1, "unit_price": 100000},
                {"description": "Paracetamol", "category": "obat", "qty": 10, "unit_price": 5000},
            ],
        },
        headers=auth_headers(cashier_token),
    ).json()
    assert invoice["total_amount"] == 150000
    assert invoice["status"] == "unpaid"

    payment_res = client.post(
        f"/api/billing/invoices/{invoice['id']}/payments",
        json={"amount": 150000, "payment_method": "cash"},
        headers=auth_headers(cashier_token),
    )
    assert payment_res.status_code == 201

    invoice_after = client.get(f"/api/billing/invoices/{invoice['id']}", headers=auth_headers(cashier_token)).json()
    assert invoice_after["status"] == "paid"
    assert invoice_after["paid_amount"] == 150000

    # Dashboard
    dashboard = client.get("/api/dashboard/summary", headers=auth_headers(admin_token)).json()
    assert dashboard["total_patients"] >= 1
    assert dashboard["today_revenue"] >= 150000

    # Patient timeline
    timeline = client.get(f"/api/patients/{patient['id']}/timeline", headers=auth_headers(doc_token)).json()
    assert len(timeline) >= 2
