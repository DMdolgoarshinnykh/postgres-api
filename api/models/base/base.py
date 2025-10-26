from typing import Optional
from sqlmodel import SQLModel


class BuildingBase(SQLModel, table=False):
    address: str


class ActivityBase(SQLModel, table=False):
    name: str
    parent_id: Optional[int] = None


class OrganizationBase(SQLModel, table=False):
    name: str
    phone: Optional[str] = None
    building_id: int
