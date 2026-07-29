"""Seed baseline master data: roles, admin user, poli, doctors, rooms/beds, ICD codes, drugs, tariffs.

Usage: python -m scripts.seed
"""

from datetime import time

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.master_data import (
    Bed,
    CareClass,
    Doctor,
    DoctorSchedule,
    Drug,
    Icd9Cm,
    Icd10,
    Nurse,
    Poli,
    Room,
    Tariff,
)
from app.models.user import Role, User

ROLES = [
    ("admin", "Administrator sistem, akses penuh"),
    ("dokter", "Dokter - EMR, SOAP, resep, diagnosis"),
    ("perawat", "Perawat - vital sign, keperawatan"),
    ("pendaftaran", "Petugas pendaftaran / registrasi"),
    ("farmasi", "Petugas farmasi - dispensing, stok obat"),
    ("kasir", "Kasir - billing dan pembayaran"),
]

ICD10_SAMPLES = [
    ("A09", "Diare dan gastroenteritis"),
    ("J06.9", "Infeksi akut saluran pernapasan atas, tidak spesifik"),
    ("I10", "Hipertensi esensial (primer)"),
    ("E11.9", "Diabetes melitus tipe 2 tanpa komplikasi"),
    ("K29.7", "Gastritis, tidak spesifik"),
    ("R50.9", "Demam, tidak spesifik"),
    ("J45.9", "Asma, tidak spesifik"),
    ("M79.1", "Mialgia"),
    ("R51", "Sakit kepala"),
    ("B34.9", "Infeksi virus, tidak spesifik"),
]

ICD9_SAMPLES = [
    ("89.03", "Konsultasi medis"),
    ("93.83", "Terapi latihan fisik"),
    ("99.29", "Injeksi obat lain"),
    ("87.44", "Rontgen dada rutin"),
    ("90.59", "Pemeriksaan darah lengkap"),
]

DRUGS = [
    ("OBT-0001", "Paracetamol 500mg", "Analgesik", "tablet", "strip", 5000, 500, 50),
    ("OBT-0002", "Amoxicillin 500mg", "Antibiotik", "capsule", "strip", 12000, 300, 50),
    ("OBT-0003", "Omeprazole 20mg", "Antasida", "capsule", "strip", 15000, 200, 30),
    ("OBT-0004", "Cetirizine 10mg", "Antihistamin", "tablet", "strip", 8000, 150, 30),
    ("OBT-0005", "Amlodipine 5mg", "Antihipertensi", "tablet", "strip", 10000, 250, 40),
    ("OBT-0006", "Metformin 500mg", "Antidiabetes", "tablet", "strip", 9000, 200, 40),
    ("OBT-0007", "Ibuprofen 400mg", "Analgesik", "tablet", "strip", 7000, 300, 50),
    ("OBT-0008", "Vitamin C 500mg", "Vitamin", "tablet", "strip", 4000, 400, 50),
]

TARIFFS = [
    ("TRF-001", "Konsultasi Dokter Umum", "konsultasi", 100000),
    ("TRF-002", "Konsultasi Dokter Spesialis", "konsultasi", 200000),
    ("TRF-003", "Tindakan Jahit Luka Ringan", "tindakan", 150000),
    ("TRF-004", "Pemeriksaan Darah Lengkap", "lab", 120000),
    ("TRF-005", "Rontgen Dada", "radiologi", 200000),
    ("TRF-006", "Kamar Kelas 1 / Hari", "kamar", 350000),
]


def seed():
    db = SessionLocal()
    try:
        role_map = {}
        for name, description in ROLES:
            role = db.query(Role).filter(Role.name == name).first()
            if not role:
                role = Role(name=name, description=description)
                db.add(role)
                db.flush()
            role_map[name] = role

        if not db.query(User).filter(User.username == "admin").first():
            db.add(
                User(
                    username="admin",
                    email="admin@rme.local",
                    full_name="Administrator",
                    hashed_password=hash_password("admin123"),
                    role_id=role_map["admin"].id,
                    is_active=True,
                )
            )

        demo_users = [
            ("dokter1", "dokter1@rme.local", "Dr. Andi Wijaya", "dokter123", "dokter"),
            ("perawat1", "perawat1@rme.local", "Ns. Siti Aminah", "perawat123", "perawat"),
            ("pendaftaran1", "pendaftaran1@rme.local", "Budi Santoso", "daftar123", "pendaftaran"),
            ("farmasi1", "farmasi1@rme.local", "Rina Kusuma", "farmasi123", "farmasi"),
            ("kasir1", "kasir1@rme.local", "Dewi Lestari", "kasir123", "kasir"),
        ]
        for username, email, full_name, password, role_name in demo_users:
            if not db.query(User).filter(User.username == username).first():
                db.add(
                    User(
                        username=username,
                        email=email,
                        full_name=full_name,
                        hashed_password=hash_password(password),
                        role_id=role_map[role_name].id,
                        is_active=True,
                    )
                )
        db.flush()

        poli_data = [
            ("POL-UMUM", "Poli Umum"),
            ("POL-ANAK", "Poli Anak"),
            ("POL-GIGI", "Poli Gigi"),
            ("POL-KANDUNGAN", "Poli Kandungan"),
            ("POL-JANTUNG", "Poli Jantung"),
        ]
        poli_map = {}
        for code, name in poli_data:
            poli = db.query(Poli).filter(Poli.code == code).first()
            if not poli:
                poli = Poli(code=code, name=name)
                db.add(poli)
                db.flush()
            poli_map[code] = poli

        if not db.query(Doctor).first():
            doctor1 = Doctor(
                name="Dr. Andi Wijaya",
                specialty="Umum",
                sip_number="SIP-001",
                consultation_fee=100000,
            )
            doctor2 = Doctor(
                name="Dr. Maya Putri, Sp.A",
                specialty="Anak",
                sip_number="SIP-002",
                consultation_fee=200000,
            )
            db.add_all([doctor1, doctor2])
            db.flush()
            db.add(
                DoctorSchedule(
                    doctor_id=doctor1.id,
                    poli_id=poli_map["POL-UMUM"].id,
                    day_of_week=0,
                    start_time=time(8, 0),
                    end_time=time(14, 0),
                    quota=30,
                )
            )
            db.add(
                DoctorSchedule(
                    doctor_id=doctor2.id,
                    poli_id=poli_map["POL-ANAK"].id,
                    day_of_week=1,
                    start_time=time(9, 0),
                    end_time=time(15, 0),
                    quota=20,
                )
            )

        if not db.query(Nurse).first():
            db.add(Nurse(name="Ns. Siti Aminah", str_number="STR-001"))

        if not db.query(CareClass).first():
            classes = [
                CareClass(name="VIP", daily_rate=750000),
                CareClass(name="Kelas 1", daily_rate=350000),
                CareClass(name="Kelas 2", daily_rate=250000),
                CareClass(name="Kelas 3", daily_rate=150000),
            ]
            db.add_all(classes)
            db.flush()
            room = Room(code="R-101", name="Ruang Melati", room_type="rawat_inap", floor="1")
            db.add(room)
            db.flush()
            for i in range(1, 5):
                db.add(Bed(room_id=room.id, code=f"BED-{i}", care_class_id=classes[i % 4].id))

        for code, description in ICD10_SAMPLES:
            if not db.query(Icd10).filter(Icd10.code == code).first():
                db.add(Icd10(code=code, description=description))

        for code, description in ICD9_SAMPLES:
            if not db.query(Icd9Cm).filter(Icd9Cm.code == code).first():
                db.add(Icd9Cm(code=code, description=description))

        for code, name, category, form, unit, price, stock, min_stock in DRUGS:
            if not db.query(Drug).filter(Drug.code == code).first():
                db.add(
                    Drug(
                        code=code,
                        name=name,
                        category=category,
                        form=form,
                        unit=unit,
                        price=price,
                        stock_qty=stock,
                        min_stock=min_stock,
                    )
                )

        for code, name, category, price in TARIFFS:
            if not db.query(Tariff).filter(Tariff.code == code).first():
                db.add(Tariff(code=code, name=name, category=category, price=price))

        db.commit()
        print("Seed data berhasil ditambahkan.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
