from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["Web UI"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def index(request: Request):
    return templates.TemplateResponse(request, "dashboard.html", {"active": "dashboard"})


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {})


@router.get("/patients")
def patients_page(request: Request):
    return templates.TemplateResponse(request, "patients.html", {"active": "patients"})


@router.get("/registration")
def registration_page(request: Request):
    return templates.TemplateResponse(request, "registration.html", {"active": "registration"})


@router.get("/queue")
def queue_page(request: Request):
    return templates.TemplateResponse(request, "queue.html", {"active": "queue"})


@router.get("/encounters/{encounter_id}")
def encounter_page(request: Request, encounter_id: int):
    return templates.TemplateResponse(
        request, "encounter.html", {"active": "encounter", "encounter_id": encounter_id}
    )


@router.get("/pharmacy")
def pharmacy_page(request: Request):
    return templates.TemplateResponse(request, "pharmacy.html", {"active": "pharmacy"})


@router.get("/billing")
def billing_page(request: Request):
    return templates.TemplateResponse(request, "billing.html", {"active": "billing"})
