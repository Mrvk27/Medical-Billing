from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from app.auth import is_authenticated

router = APIRouter()


@router.get("/")
def login_page(request: Request, error: str = None):
    if is_authenticated(request):
        return RedirectResponse(url="/dashboard", status_code=303)

    with open("app/html/login.html", "r", encoding="utf-8") as file:
        html_content = file.read()


    error_msg = f'<div class="error-msg">{error}</div>' if error else ''
    html_content = html_content.replace("<!-- ERROR_MSG_PLACEHOLDER -->", error_msg)

    return HTMLResponse(html_content)


@router.post("/login")
def login(
    username: str = Form(...),
    password: str = Form(...)
):
    if username == "admin" and password == "admin":
        response = RedirectResponse(url="/dashboard", status_code=303)
        response.set_cookie(
            key="session_user",
            value="admin",
            httponly=True,
            max_age=43200,  # 12 hours
            samesite="lax"
        )
        return response

    return RedirectResponse(url="/?error=Invalid+Credentials", status_code=303)


@router.get("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("session_user")
    return response