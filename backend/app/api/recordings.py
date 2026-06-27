from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import RecordingResponse
from app.services.recording_service import list_recordings

router = APIRouter(prefix="/recordings", tags=["recordings"])


@router.get("", response_model=list[RecordingResponse])
def get_recordings(db: Session = Depends(get_db)):
    return list_recordings(db)
