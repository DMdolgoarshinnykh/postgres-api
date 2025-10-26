from typing import Any, Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column
from geoalchemy2.types import Geography

import models as models


class OrganizationActivity(SQLModel, table=True):
    __tablename__ = "organization_activity"

    organization_id: int = Field(foreign_key="organization.id", primary_key=True)
    activity_id: int = Field(foreign_key="activity.id", primary_key=True)


class Building(models.base.BuildingBase, table=True):
    __tablename__ = "building"

    id: Optional[int] = Field(default=None, primary_key=True)
    location: Any = Field(sa_column=Column(Geography(geometry_type="POINT", srid=4326), nullable=False))
    organizations: list["Organization"] = Relationship(back_populates="building")


class Activity(models.base.ActivityBase, table=True):
    __tablename__ = "activity"

    id: Optional[int] = Field(default=None, primary_key=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="activity.id")
    parent: Optional["Activity"] = Relationship(
        back_populates="children",
        sa_relationship_kwargs={"remote_side": "Activity.id"},
    )
    children: list["Activity"] = Relationship(back_populates="parent")
    organizations: list["Organization"] = Relationship(
        back_populates="activities",
        link_model=OrganizationActivity,
    )


class Organization(models.base.OrganizationBase, table=True):
    __tablename__ = "organization"

    id: Optional[int] = Field(default=None, primary_key=True)
    building_id: int = Field(foreign_key="building.id")
    building: "Building" = Relationship(back_populates="organizations")
    activities: list["Activity"] = Relationship(
        back_populates="organizations",
        link_model=OrganizationActivity,
    )
