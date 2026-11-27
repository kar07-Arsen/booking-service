from fastapi import APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from app.core.limiter import limiter
from app.core.security import create_access_token
from app.db.session import get_db
from app.modules.auth import service
from app.modules.auth.schemas import Token, UserOut, UserRegister

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    return service.register_user(db, data)


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    # OAuth2 Password Flow: username = email
    user = service.authenticate_user(db, form_data.username, form_data.password)
    token = create_access_token(subject=user.id, role=user.role)
    return Token(access_token=token)