from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import RequireRole
from app.core.security import hash_password
from app.models.user import Role, User
from app.schemas.auth import RoleRead, UserCreate, UserRead, UserUpdate

router = APIRouter(prefix="/api/users", tags=["Users & Roles"])
roles_router = APIRouter(prefix="/api/roles", tags=["Users & Roles"])


@router.get("", response_model=list[UserRead])
def list_users(db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    return db.query(User).order_by(User.id).all()


@router.post("", response_model=UserRead, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    user = User(
        username=payload.username,
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role_id=payload.role_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int, payload: UserUpdate, db: Session = Depends(get_db), _=Depends(RequireRole("admin"))
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@roles_router.get("", response_model=list[RoleRead])
def list_roles(db: Session = Depends(get_db), _=Depends(RequireRole("admin"))):
    return db.query(Role).order_by(Role.id).all()
