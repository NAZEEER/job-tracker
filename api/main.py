from typing import Optional

from fastapi import FastAPI
from sqlmodel import Field, Session, SQLModel, create_engine, select


class Job(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    company: str
    role: str
    link: str = ""
    status: str = "saved"


class JobCreate(SQLModel):
    company: str = Field(min_length=1, max_length=80)
    role: str = Field(min_length=1, max_length=80)
    link: str = ""


engine = create_engine("sqlite:///jobs.db")
SQLModel.metadata.create_all(engine)

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def home():
    return {"app": "Job Tracker"}


@app.post("/jobs")
def create_job(data: JobCreate):
    
    job = Job(company=data.company, role=data.role, link=data.link)
    
    with Session(engine) as session:
        session.add(job)
        session.commit()
        session.refresh(job)
    
    return job


@app.get("/jobs")
def list_jobs():
    with Session(engine) as session:
        jobs = session.exec(select(Job)).all()
    return jobs