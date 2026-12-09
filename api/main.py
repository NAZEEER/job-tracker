from typing import Literal, Optional

from fastapi import FastAPI
from fastapi.exceptions import HTTPException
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

class JobUpdate(SQLModel):
    status:Literal["saved","applied","interview","offer","rejected"]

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

@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    with Session(engine) as session:
        job= session.get(Job, job_id)


    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return job

@app.patch("/jobs/{job_id}")
def update_job(job_id: int, data: JobUpdate):
    with Session(engine) as session:
        job = session.get(Job, job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")

        job.status = data.status
        session.commit()
        session.refresh(job)

    return job

@app.delete("/jobs/{job_id}")
def delete_job(job_id: int):
    with Session(engine) as session:
        job = session.get(Job, job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")

        session.delete(job)
        session.commit()

    return {"deleted": job_id}
