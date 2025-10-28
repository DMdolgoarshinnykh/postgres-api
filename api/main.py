from fastapi import HTTPException, status, Security, FastAPI, Depends
from fastapi.security import APIKeyHeader, APIKeyQuery
from geoalchemy2 import Geometry
from sqlalchemy import func
from sqlmodel import cast

import models 
from db import *

API_KEYS = [
    "11111111-1111-1111-1111-111111111111",
]


api_key_query = APIKeyQuery(name="api-key", auto_error=False)
api_key_header = APIKeyHeader(name="x-api-key", auto_error=False)


def get_api_key(api_key_query: str = Security(api_key_query), api_key_header: str = Security(api_key_header)) -> str:
    if api_key_query in API_KEYS:
        return api_key_query
    if api_key_header in API_KEYS:
        return api_key_header
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing API Key",
    )

app = FastAPI()

@app.get("/buildings/{building_id}/organizations", description="организации в здании")
async def get_organizations_in_building(building_id : int, session: Session = Depends(get_session), api_key: str = Security(get_api_key)):
    orgs = (
            session.query(models.database.Organization)
            .filter(models.database.Organization.building_id == building_id)
            .all()
           )
    return orgs


@app.get("/activities/{activity_id}/organizations", description="организации по виду деятельности (считаем только конкретный вид без дочерних элементов)")
async def get_organizations_by_activity(activity_id: int,session: Session = Depends(get_session), api_key: str = Security(get_api_key)):
    orgs = (
        session.query(models.database.Organization)
        .join(models.database.OrganizationActivity, models.database.Organization.id == models.database.OrganizationActivity.organization_id)
        .filter(models.database.OrganizationActivity.activity_id == activity_id)
        .all()
    )
    return orgs


@app.get("/organizations/{organization_id}", description="Организация по идентификатору")
async def get_organization_by_id(organization_id: int, session: Session = Depends(get_session), api_key: str = Security(get_api_key)):
    org = (
        session.query(models.database.Organization).filter(models.database.Organization.id == organization_id).one_or_none()
    )
    return org

@app.get("/organizations/name/{organization_name}", description="организация по названию")
async def get_organization_by_name(organization_name: str, session: Session = Depends(get_session), api_key: str = Security(get_api_key)):
    orgs = (
        session.query(models.database.Organization).filter(models.database.Organization.name == organization_name).all()
    )
    return orgs


@app.get("/buildings/near", description="здания в радиусе")
async def buildings_near(lon: float, lat: float, radius_m: int = 1000, session: Session = Depends(get_session), api_key: str = Security(get_api_key),):
    point = func.ST_GeogFromText(f"SRID=4326;POINT({lon} {lat})")
    result = (
        session.query(
            models.database.Building.id,
            models.database.Building.address,
            func.ST_Y(cast(models.database.Building.location, Geometry("POINT", 4326))).label("lat"),
            func.ST_X(cast(models.database.Building.location, Geometry("POINT", 4326))).label("lon"),
            func.ST_Distance(models.database.Building.location, point).label("distance_m"),
        )
        .filter(func.ST_DWithin(models.database.Building.location, point, radius_m))
        .order_by(func.ST_Distance(models.database.Building.location, point))
        .all()
    )
    return [
        {"id": building.id, "address": building.address, "lat": float(building.lat), "lon": float(building.lon), "distance_m": float(building.distance_m)}
        for building in result
    ]


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app=f"main:app", host=conf.TEST_API_HOST, port=int(conf.TEST_API_PORT))

