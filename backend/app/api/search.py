import json

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Flat, Search, SearchResult
from app.schemas.flat import FlatResponse
from app.schemas.search import SearchCreate, SearchResponse
from app.services.orchestrator import SearchOrchestrator

router = APIRouter()


@router.post("/", response_model=SearchResponse)
async def create_search(
    search_data: SearchCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Create a new search and start scraping in background."""
    # Create search record
    search = Search(
        criteria=search_data.criteria.model_dump_json(),
        ranking_weights=search_data.ranking_weights.model_dump_json(),
        status="pending",
    )
    db.add(search)
    db.commit()
    db.refresh(search)

    # Start search in background
    background_tasks.add_task(run_search_task, search.id)

    return SearchResponse(
        id=search.id,
        created_at=search.created_at,
        status=search.status,
    )


async def run_search_task(search_id: int):
    """Background task to run search."""
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        search = db.query(Search).get(search_id)
        if not search:
            return

        search.status = "running"
        db.commit()

        orchestrator = SearchOrchestrator(db)
        await orchestrator.run_search(search)

    except Exception as e:
        search.status = "failed"
        search.error_message = str(e)
        db.commit()
    finally:
        db.close()


@router.get("/{search_id}", response_model=SearchResponse)
def get_search(search_id: int, db: Session = Depends(get_db)):
    """Get search status and metadata."""
    search = db.query(Search).get(search_id)
    if not search:
        raise HTTPException(status_code=404, detail="Search not found")

    results_count = db.query(SearchResult).filter(SearchResult.search_id == search_id).count()

    return SearchResponse(
        id=search.id,
        created_at=search.created_at,
        status=search.status,
        error_message=search.error_message,
        results_count=results_count,
    )


@router.get("/{search_id}/results", response_model=list[FlatResponse])
def get_search_results(
    search_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """Get search results with ranking scores."""
    search = db.query(Search).get(search_id)
    if not search:
        raise HTTPException(status_code=404, detail="Search not found")

    results = (
        db.query(SearchResult, Flat)
        .join(Flat, SearchResult.flat_id == Flat.id)
        .filter(SearchResult.search_id == search_id)
        .order_by(SearchResult.score.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    flats = []
    for result, flat in results:
        flat_response = FlatResponse(
            id=flat.id,
            source=flat.source,
            external_id=flat.external_id,
            url=flat.url,
            price=flat.price,
            rooms=flat.rooms,
            area=flat.area,
            floor=flat.floor,
            total_floors=flat.total_floors,
            address=flat.address,
            metro_station=flat.metro_station,
            metro_distance_min=flat.metro_distance_min,
            district=flat.district,
            description=flat.description,
            photos=json.loads(flat.photos) if flat.photos else [],
            published_at=flat.published_at,
            scraped_at=flat.scraped_at,
            score=result.score,
        )
        flats.append(flat_response)

    return flats


@router.get("/", response_model=list[SearchResponse])
def list_searches(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """List all searches."""
    searches = db.query(Search).order_by(Search.created_at.desc()).offset(skip).limit(limit).all()

    return [
        SearchResponse(
            id=s.id,
            created_at=s.created_at,
            status=s.status,
            error_message=s.error_message,
            results_count=len(s.results),
        )
        for s in searches
    ]
