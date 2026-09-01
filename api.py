import traceback

from fastapi import (
    FastAPI,
    Header,
    HTTPException,
)
from pydantic import BaseModel

from agent import (
    execute_confirmed_action,
    pending_confirmations,
    run_agent_loop,
)
from audit import audit
from config import (
    APP_NAME,
    APP_VERSION,
)
from permissions import (
    can_read,
)


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "AI Operations Assistant "
        "powered by MCP"
    ),
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


class ConfirmRequest(BaseModel):
    action: str
    arguments: dict


def authenticate(
    api_key: str | None,
):
    from config import (
        get_role_from_api_key,
    )

    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API key مطلوبة.",
        )

    role = get_role_from_api_key(
        api_key
    )

    if role is None:
        raise HTTPException(
            status_code=403,
            detail="API key غير صحيحة.",
        )

    return role


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": APP_NAME,
        "version": APP_VERSION,
    }


@app.post(
    "/chat",
    response_model=ChatResponse,
)
def chat(
    request: ChatRequest,
    x_api_key: str | None = Header(
        default=None
    ),
    x_user: str = Header(
        default="api_user"
    ),
):
    role = authenticate(
        x_api_key
    )

    if not can_read(role):
        raise HTTPException(
            status_code=403,
            detail="لا توجد صلاحية للقراءة.",
        )

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="الرسالة لا يمكن أن تكون فارغة.",
        )

    try:
        answer = run_agent_loop(
            message,
            role=role,
            user=x_user,
        )

        audit(
            "CHAT",
            user=x_user,
            role=role,
            details={
                "message": message,
            },
            success=True,
        )

        return ChatResponse(
            answer=answer
        )

    except PermissionError as error:
        audit(
            "CHAT",
            user=x_user,
            role=role,
            details={
                "message": message,
            },
            success=False,
            error=str(error),
        )

        raise HTTPException(
            status_code=403,
            detail=str(error),
        )

    except Exception as error:
        print(
            f"[CHAT ERROR] "
            f"{type(error).__name__}: {error}"
        )

        traceback.print_exc()

        audit(
            "CHAT",
            user=x_user,
            role=role,
            details={
                "message": message,
            },
            success=False,
            error=str(error),
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "حدث خطأ أثناء معالجة الطلب: "
                f"{type(error).__name__}"
            ),
        )


@app.post("/confirm")
def confirm(
    request: ConfirmRequest,
    x_api_key: str | None = Header(
        default=None
    ),
    x_user: str = Header(
        default="api_user"
    ),
):
    role = authenticate(
        x_api_key
    )

    try:
        result = execute_confirmed_action(
            request.action,
            request.arguments,
            role,
            x_user,
        )

        return {
            "success": True,
            "data": result,
        }

    except PermissionError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="فشل تنفيذ العملية المؤكدة.",
        )


@app.get("/pending")
def pending(
    x_api_key: str | None = Header(
        default=None
    ),
    x_user: str = Header(
        default="api_user"
    ),
):
    authenticate(
        x_api_key
    )

    item = pending_confirmations.get(
        x_user
    )

    if not item:
        return {
            "pending": False
        }

    return {
        "pending": True,
        "action": item["action"],
        "arguments": item["arguments"],
    }
