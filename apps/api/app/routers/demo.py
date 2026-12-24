from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import require_roles
from app.database import get_db
from app.services.demo_mode import DEMO_SCHOOL, demo_is_on, disable_demo, enable_demo, school_has_data

router = APIRouter(prefix="/v1", tags=["demo"])


class DemoIn(BaseModel):
    on: bool
    confirm: bool = False


@router.get("/demo")
def demo_status():
    return {"on": demo_is_on(), "institution": DEMO_SCHOOL if demo_is_on() else None}


@router.post("/demo")
def set_demo(body: DemoIn, db: Session = Depends(get_db), user=Depends(require_roles("constructor"))):
    try:
        if body.on:
            if not demo_is_on() and school_has_data(db) and not body.confirm:
                raise HTTPException(
                    409,
                    "Demo mode replaces the teachers, classes, subjects, and lessons in this file. Turn it on?",
                )
            return enable_demo(db)
        if demo_is_on() and not body.confirm:
            raise HTTPException(409, "Turn demo mode off and restore the school that was open before?")
        return disable_demo(db)
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
