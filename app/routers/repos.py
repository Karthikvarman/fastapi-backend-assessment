from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.db import get_session
from app.models import Repo, RepoCreateRequest, RepoRead, RepoUpdate
from app.external_services import fetch_github_repo_details
from app.exceptions import RepoNotFoundException, ExternalAPIException
from datetime import datetime

router = APIRouter(prefix="/repos", tags=["repos"])

@router.post("/", response_model=RepoRead, status_code=status.HTTP_201_CREATED)
async def create_repo(repo_request: RepoCreateRequest, session: AsyncSession = Depends(get_session)):
    statement = select(Repo).where(Repo.owner == repo_request.owner, Repo.name == repo_request.name)
    results = await session.exec(statement)
    existing_repo = results.first()
    if existing_repo:
        raise HTTPException(status_code=409, detail="Repository already tracked")

    details = await fetch_github_repo_details(repo_request.owner, repo_request.name)

    new_repo = Repo(
        owner=repo_request.owner,
        name=repo_request.name,
        notes=repo_request.notes,
        description=details["description"],
        stars=details["stars"],
        url=details["url"]
    )
    session.add(new_repo)
    await session.commit()
    await session.refresh(new_repo)
    return new_repo

@router.get("/{repo_id}", response_model=RepoRead)
async def get_repo(repo_id: int, session: AsyncSession = Depends(get_session)):
    repo = await session.get(Repo, repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repo

@router.put("/{repo_id}", response_model=RepoRead)
async def update_repo(repo_id: int, repo_update: RepoUpdate, session: AsyncSession = Depends(get_session)):
    repo = await session.get(Repo, repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    
    repo_data = repo_update.dict(exclude_unset=True)
    for key, value in repo_data.items():
        setattr(repo, key, value)
    
    repo.updated_at = datetime.utcnow()
    
    session.add(repo)
    await session.commit()
    await session.refresh(repo)
    return repo

@router.delete("/{repo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_repo(repo_id: int, session: AsyncSession = Depends(get_session)):
    repo = await session.get(Repo, repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    
    await session.delete(repo)
    await session.commit()
