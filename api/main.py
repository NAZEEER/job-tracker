from typing import Optional

from fastapi import FastAPI
from sqlmodel import Field, SQLModel, create_engine


class Job(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    company: str
    role: str
    link: str = ""
    status: str = "saved"


engine = create_engine("sqlite:///jobs.db")
SQLModel.metadata.create_all(engine)

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def home():
    return {"app": "Job Tracker"}