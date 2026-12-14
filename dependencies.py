from fastapi import HTTPException, Request


def get_current_user_id(request: Request) -> int:
    user_id = request.session.get("user_id")

    if user_id is None:
        raise HTTPException(status_code=401, detail="Necessário Login.")

    return user_id