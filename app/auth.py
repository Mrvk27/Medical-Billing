from fastapi import Request

def is_authenticated(request: Request) -> bool:
    return request.cookies.get("session_user") == "admin"
