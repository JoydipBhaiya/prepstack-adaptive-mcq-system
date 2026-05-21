from fastapi import FastAPI

from app.db.database import engine
from app.models.models import Base

from app.api.routes import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PrepStack API"
)

app.include_router(router)


@app.get("/")
def root():

    return {
        "message": "PrepStack API is running"
    }