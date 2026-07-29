from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_patients: int
    today_registrations: int
    today_rawat_jalan: int
    today_revenue: float
    active_queue: int
    low_stock_drugs: int
    occupied_beds: int
    total_beds: int
    bor_percent: float
