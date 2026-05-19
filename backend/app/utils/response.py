from fastapi.responses import JSONResponse
from typing import Any


def success(
    data: Any = None,
    message: str = "Success",
    metadata: dict | None = None,
    status_code: int = 200,
):
    return JSONResponse(
        status_code=status_code,
        content={
            "success": True,
            "message": message,
            "data": data,
            "metadata": metadata or {},
        },
    )


def error(message: str = "Error", status_code: int = 400, data: Any = None):
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "message": message,
            "data": data,
            "metadata": {},
        },
    )
