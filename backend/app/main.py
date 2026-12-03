from fastapi import FastAPI

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.routers.auth import router
from app.database import get_db
from app.core.constants import API_NAME
from app.services.follows import follow_user
from app.services.exceptions import SocialError

app = FastAPI(title=API_NAME)
app.include_router(router)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "¡Hola desde el backend de ft-transcendence!"}


# TODO: Move to a router folder
@app.post("/users/{followed_id}/follow")
def follow_user_main(follower_id: int, followed_id: int,
                     db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        follow = follow_user(db, follower_id, followed_id)
    except SocialError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return {"status": follow.status}
