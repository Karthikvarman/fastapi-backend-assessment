from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime
class RepoBase(SQLModel):
    owner: str = Field(index=True)
    name: str = Field(index=True)
    description: Optional[str] = None
    stars: int = 0
    url: str
    notes: Optional[str] = None
class Repo(RepoBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class RepoCreateRequest(SQLModel):
    owner: str
    name: str
    notes: Optional[str] = None
class RepoUpdate(SQLModel):
    notes: Optional[str] = None
class RepoRead(RepoBase):
    id: int
    created_at: datetime
    updated_at: datetime
