import logging

from fastapi import APIRouter, Depends

from app.middleware.auth_middleware import (
    create_access_token,
    get_current_user,
    verify_password,
)
from app.database.mongo import users_col
from app.schemas.auth import LoginRequest
from app.utils.response import error, success

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/login")
async def login(body: LoginRequest):
    try:
        user = await users_col.find_one({"email": body.email.lower()})
        if not user or not verify_password(body.password, user.get("passwordHash", "")):
            return error(message="Invalid email or password", status_code=401)

        token = create_access_token({"sub": str(user["_id"]), "email": user["email"]})
        user_data = {
            "id": str(user["_id"]),
            "name": user.get("name", ""),
            "email": user.get("email", ""),
            "role": user.get("role", "user"),
        }
        return success(
            data={
                "accessToken": token,
                "tokenType": "bearer",
                "user": user_data,
            },
            message="Login successful",
        )
    except Exception as e:
        logger.exception("Login failed: %s", e)
        return error(message=str(e), status_code=500)


@router.post("/logout")
async def logout():
    return success(data={"loggedOut": True}, message="Logged out successfully")


@router.get("/me")
async def me(current_user: dict = Depends(get_current_user)):
    return success(data={"user": current_user}, message="User profile retrieved")
