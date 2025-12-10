from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from web_builder.app.db.session import get_db
from web_builder.app.models.user import User
from web_builder.app.models.login_record import LoginRecord
from web_builder.app.utils.security import create_access_token, create_refresh_token
from web_builder.app.schemas.social_login import SocialLoginRequest

router = APIRouter(tags=["Social Login"])


# ---------------------------------------------------------
# COMMON SOCIAL LOGIN PROCESSOR (GOOGLE / FACEBOOK / APPLE)
# ---------------------------------------------------------
def process_social_login(data: SocialLoginRequest, method: str, db: Session, request: Request):

    if not data.social_id:
        raise HTTPException(status_code=400, detail="Missing social_id")

    # 1️⃣ FIND USER BY EMAIL (manual/signup/social)
    user = db.query(User).filter(User.email == data.email).first()

    # ---------------------------------------------------------
    # 2️⃣ CREATE NEW USER (first login — manual or social)
    # ---------------------------------------------------------
    if not user:
        user = User(
            username=data.username,
            email=data.email,
            phone_number="",
            password_hash="",  # manual login will have password, social won't
            login_method=method,
            profile_picture=data.picture
        )

        # Set correct social id column
        if method == "google":
            user.google_social_id = data.social_id
        elif method == "facebook":
            user.facebook_social_id = data.social_id
        elif method == "apple":
            user.apple_social_id = data.social_id

        db.add(user)
        db.commit()
        db.refresh(user)

    else:
        # -----------------------------------------------------
        # 3️⃣ APPEND LOGIN METHOD IN ORDER (manual,google,facebook)
        # -----------------------------------------------------
        methods = []

        if user.login_method:
            methods = user.login_method.split("+")

        if method not in methods:
            methods.append(method)

        user.login_method = "+".join(methods)

        # -----------------------------------------------------
        # 4️⃣ UPDATE SOCIAL ID (correct column, DO NOT overwrite others)
        # -----------------------------------------------------
        if method == "google":
            user.google_social_id = data.social_id
        elif method == "facebook":
            user.facebook_social_id = data.social_id
        elif method == "apple":
            user.apple_social_id = data.social_id

        if data.picture:
            user.profile_picture = data.picture

        db.commit()

    # ---------------------------------------------------------
    # 5️⃣ ADD LOGIN RECORD (EVERY login stores new row)
    # ---------------------------------------------------------
    login_entry = LoginRecord(
        user_id=user.user_id,
        username=user.username,
        email=user.email,
        login_method=method,
        ip_address=request.client.host,
        is_active=True
    )
    db.add(login_entry)
    db.commit()

    # ---------------------------------------------------------
    # 6️⃣ GENERATE TOKENS
    # ---------------------------------------------------------
    access_token, jti = create_access_token(str(user.user_id))
    refresh_token = create_refresh_token(str(user.user_id))

    # ---------------------------------------------------------
    # 7️⃣ RESPONSE
    # ---------------------------------------------------------
    return {
        "status": True,
        "message": f"{method.capitalize()} login successful",
        "data": {
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "login_method": user.login_method,  # manual,google,facebook
            "google_social_id": user.google_social_id,
            "facebook_social_id": user.facebook_social_id,
            "apple_social_id": user.apple_social_id,
            "profile_picture": user.profile_picture
        }
    }


# ---------------------------------------------------------
# SOCIAL LOGIN ROUTES
# ---------------------------------------------------------

@router.post("/google-login")
def google_login(
    data: SocialLoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    return process_social_login(data, method="google", db=db, request=request)


@router.post("/facebook-login")
def facebook_login(
    data: SocialLoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    return process_social_login(data, method="facebook", db=db, request=request)


@router.post("/apple-login")
def apple_login(
    data: SocialLoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    return process_social_login(data, method="apple", db=db, request=request)
