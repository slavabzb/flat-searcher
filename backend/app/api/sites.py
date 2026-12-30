import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import SiteConfig
from app.scrapers import SCRAPERS

router = APIRouter()


class SiteConfigResponse(BaseModel):
    site: str
    enabled: bool
    has_cookies: bool
    updated_at: datetime | None

    class Config:
        from_attributes = True


class CookiesUpdate(BaseModel):
    cookies: list[dict]


@router.get("/", response_model=list[SiteConfigResponse])
def list_sites(db: Session = Depends(get_db)):
    """List all supported sites with their configuration status."""
    sites = []

    for site_name in SCRAPERS.keys():
        config = db.query(SiteConfig).filter(SiteConfig.site == site_name).first()

        if config:
            sites.append(SiteConfigResponse(
                site=site_name,
                enabled=config.enabled,
                has_cookies=bool(config.cookies),
                updated_at=config.updated_at,
            ))
        else:
            sites.append(SiteConfigResponse(
                site=site_name,
                enabled=True,
                has_cookies=False,
                updated_at=None,
            ))

    return sites


@router.get("/{site}", response_model=SiteConfigResponse)
def get_site(site: str, db: Session = Depends(get_db)):
    """Get configuration for a specific site."""
    if site not in SCRAPERS:
        raise HTTPException(status_code=404, detail=f"Site '{site}' not supported")

    config = db.query(SiteConfig).filter(SiteConfig.site == site).first()

    if config:
        return SiteConfigResponse(
            site=site,
            enabled=config.enabled,
            has_cookies=bool(config.cookies),
            updated_at=config.updated_at,
        )

    return SiteConfigResponse(
        site=site,
        enabled=True,
        has_cookies=False,
        updated_at=None,
    )


@router.put("/{site}/cookies")
def update_cookies(site: str, data: CookiesUpdate, db: Session = Depends(get_db)):
    """Update cookies for a site."""
    if site not in SCRAPERS:
        raise HTTPException(status_code=404, detail=f"Site '{site}' not supported")

    config = db.query(SiteConfig).filter(SiteConfig.site == site).first()

    if config:
        config.cookies = json.dumps(data.cookies)
        config.updated_at = datetime.utcnow()
    else:
        config = SiteConfig(
            site=site,
            cookies=json.dumps(data.cookies),
        )
        db.add(config)

    db.commit()

    return {"status": "ok", "message": f"Cookies updated for {site}"}


@router.delete("/{site}/cookies")
def delete_cookies(site: str, db: Session = Depends(get_db)):
    """Delete cookies for a site."""
    config = db.query(SiteConfig).filter(SiteConfig.site == site).first()

    if config:
        config.cookies = None
        config.updated_at = datetime.utcnow()
        db.commit()

    return {"status": "ok", "message": f"Cookies deleted for {site}"}


@router.put("/{site}/enabled")
def toggle_site(site: str, enabled: bool, db: Session = Depends(get_db)):
    """Enable or disable a site for searching."""
    if site not in SCRAPERS:
        raise HTTPException(status_code=404, detail=f"Site '{site}' not supported")

    config = db.query(SiteConfig).filter(SiteConfig.site == site).first()

    if config:
        config.enabled = enabled
    else:
        config = SiteConfig(site=site, enabled=enabled)
        db.add(config)

    db.commit()

    return {"status": "ok", "enabled": enabled}
