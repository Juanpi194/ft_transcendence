from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.friends import router as friends_router
from app.routers.blocks import router as blocks_router
from app.core.constants import API_NAME

app = FastAPI(title=API_NAME)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(friends_router)
app.include_router(blocks_router)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "¡Hola desde el backend de ft-transcendence!"}
