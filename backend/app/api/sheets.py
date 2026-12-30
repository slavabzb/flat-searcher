from pydantic import BaseModel
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.models import Search, SearchResult, Flat
from app.services.sheets_export import SheetsExporter

router = APIRouter()


class ExportRequest(BaseModel):
    search_id: int
    spreadsheet_name: str | None = None


class ExportResponse(BaseModel):
    spreadsheet_url: str


@router.post("/export", response_model=ExportResponse)
def export_to_sheets(data: ExportRequest, db: Session = Depends(get_db)):
    """Export search results to Google Sheets.

    Requires credentials.json to be in the backend root directory.
    First run will open a browser for Google authentication.
    """
    # Get search
    search = db.query(Search).get(data.search_id)
    if not search:
        raise HTTPException(status_code=404, detail="Search not found")

    if search.status != "completed":
        raise HTTPException(status_code=400, detail="Search not completed yet")

    # Get ranked results
    results = (
        db.query(SearchResult, Flat)
        .join(Flat, SearchResult.flat_id == Flat.id)
        .filter(SearchResult.search_id == data.search_id)
        .order_by(SearchResult.score.desc())
        .all()
    )

    flats_with_scores = [(flat, result.score) for result, flat in results]

    # Export
    try:
        exporter = SheetsExporter()
        spreadsheet_url = exporter.export(flats_with_scores, data.spreadsheet_name)
        return ExportResponse(spreadsheet_url=spreadsheet_url)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to export to Google Sheets: {str(e)}"
        )
