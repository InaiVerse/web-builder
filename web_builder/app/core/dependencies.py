from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
import jwt
import os
import json

from web_builder.app.utils.security import decode_token
from web_builder.app.utils.project_utils import find_project_folder
from web_builder.app.db.session import get_db
from web_builder.app.crud import auth as crud_auth, other as crud_other

bearer_scheme = HTTPBearer()   # Extract Authorization header


# ---------------------------------------------------------
# 1️⃣ VERIFY NORMAL JWT TOKEN
# ---------------------------------------------------------
def verify_token(auth=Depends(bearer_scheme)) -> int:
    """Extract user_id from JWT and validate basics."""
    token = auth.credentials
    try:
        payload = decode_token(token)
        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid token payload"
            )

        return int(user_id)

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")

    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    except Exception:
        raise HTTPException(status_code=401, detail="Token verification failed")


 # ----------------------GET CURRENT USER----------------------
def get_current_user(
    user_id: int = Depends(verify_token),
    db: Session = Depends(get_db),
):
    """Return current authenticated user using user_id extracted from token."""

    # Fetch user from database
    user = crud_auth.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check active login session
    active_record = crud_other.get_active_login_record(db, user.user_id)
    if not active_record:
        raise HTTPException(
            status_code=401,
            detail="No active session found"
        )

    return {
        "user_id": user.user_id,
        "username": user.username,
        "email": user.email
    }


# ---------------------------------------------------------
# 3️⃣ READ main.json FILE (AS YOU REQUESTED)
# ---------------------------------------------------------
def read_main_json(user_id: int, project_id: int, project_name: str):
    """
    Read main.json file from user's project folder
    """
    project_folder_path = find_project_folder(user_id, project_id, project_name)
    if not project_folder_path:
        raise HTTPException(status_code=404, detail="Project folder not found")
    
    file_path = os.path.join(project_folder_path, "main.json")

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="main.json file not found")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            raw_data = f.read().strip()

        if not raw_data:
            # Treat an empty file as an empty JSON document instead of failing
            return {}

        return json.loads(raw_data)
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid main.json contents: {e.msg}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error reading main.json: {str(e)}"
        )
