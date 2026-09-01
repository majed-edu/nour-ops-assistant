# from fastapi import (
#     FastAPI,
#     Header,
#     HTTPException,
# )

# from pydantic import BaseModel

# from config import (
#     get_role_from_api_key,
# )

# from permissions import (
#     can_read,
# )

# from agent import (
#     run_agent_loop,
#     execute_confirmed_action,
# )


# app = FastAPI(
#     title="Nour Ops Assistant API",
#     version="1.0.0",
# )


# class ChatRequest(BaseModel):

#     message: str


# class ConfirmRequest(BaseModel):

#     action: str

#     arguments: dict


# def authenticate(
#     api_key: str | None
# ):

#     if not api_key:

#         raise HTTPException(
#             status_code=401,
#             detail="API key مطلوبة."
#         )

#     role = get_role_from_api_key(
#         api_key
#     )

#     if role is None:

#         raise HTTPException(
#             status_code=403,
#             detail="API key غير صحيحة."
#         )

#     return role


# @app.get("/health")
# def health():

#     return {
#         "status": "ok",
#         "service":
#             "Nour Ops Assistant",
#     }


# @app.post("/chat")
# def chat(
#     request: ChatRequest,
#     x_api_key: str | None = Header(
#         default=None
#     ),
#     x_user: str = Header(
#         default="api_user"
#     ),
# ):

#     role = authenticate(
#         x_api_key
#     )

#     if not can_read(role):

#         raise HTTPException(
#             status_code=403,
#             detail="لا توجد صلاحية."
#         )

#     result = run_agent_loop(
#         request.message,
#         role=role,
#         user=x_user,
#     )

#     return {
#         "success": True,
#         "data": result,
#     }


# @app.post("/confirm")
# def confirm(
#     request: ConfirmRequest,
#     x_api_key: str | None = Header(
#         default=None
#     ),
#     x_user: str = Header(
#         default="api_user"
#     ),
# ):

#     role = authenticate(
#         x_api_key
#     )

#     result = execute_confirmed_action(
#         request.action,
#         request.arguments,
#         role,
#         x_user,
#     )

#     return {
#         "success": True,
#         "data": result,
#     }



from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agent import run_agent_loop


app = FastAPI(
    title="Nour Ops Assistant API",
    version="1.0.0",
    description="AI Operations Assistant powered by MCP",
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "Nour Ops Assistant",
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="الرسالة لا يمكن أن تكون فارغة.",
        )

    try:
        answer = run_agent_loop(message)

        return ChatResponse(
            answer=answer
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"حدث خطأ أثناء معالجة الطلب: {error}",
        )