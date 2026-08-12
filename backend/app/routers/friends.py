from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/friends", tags=["friends"])


@router.post("/requests", response_model=schemas.FriendshipOut, status_code=status.HTTP_201_CREATED)
def send_request(
    payload: schemas.FriendRequestCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    target = db.query(models.User).filter(models.User.username == payload.username).first()
    if not target:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found.")
    if target.id == current_user.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You can't friend yourself.")

    existing = (
        db.query(models.Friendship)
        .filter(
            or_(
                and_(
                    models.Friendship.requester_id == current_user.id,
                    models.Friendship.addressee_id == target.id,
                ),
                and_(
                    models.Friendship.requester_id == target.id,
                    models.Friendship.addressee_id == current_user.id,
                ),
            )
        )
        .first()
    )
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "A friend request already exists between you two.")

    friendship = models.Friendship(requester_id=current_user.id, addressee_id=target.id)
    db.add(friendship)
    db.commit()
    db.refresh(friendship)
    return friendship


@router.get("/requests/incoming", response_model=list[schemas.FriendshipOut])
def incoming_requests(
    db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)
):
    return (
        db.query(models.Friendship)
        .filter(
            models.Friendship.addressee_id == current_user.id,
            models.Friendship.status == models.FriendshipStatus.pending,
        )
        .all()
    )


@router.post("/requests/{friendship_id}")
def respond_to_request(
    friendship_id: str,
    payload: schemas.FriendActionRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    friendship = db.query(models.Friendship).filter(models.Friendship.id == friendship_id).first()
    if not friendship:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Friend request not found.")
    if friendship.addressee_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This request isn't addressed to you.")

    if payload.action == "accept":
        friendship.status = models.FriendshipStatus.accepted
        db.commit()
        db.refresh(friendship)
        return schemas.FriendshipOut.model_validate(friendship)
    else:
        db.delete(friendship)
        db.commit()
        return {"status": "declined"}


@router.get("", response_model=list[schemas.UserPublic])
def list_friends(
    db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)
):
    rows = (
        db.query(models.Friendship)
        .filter(
            models.Friendship.status == models.FriendshipStatus.accepted,
            or_(
                models.Friendship.requester_id == current_user.id,
                models.Friendship.addressee_id == current_user.id,
            ),
        )
        .all()
    )
    friends = []
    for row in rows:
        friends.append(row.addressee if row.requester_id == current_user.id else row.requester)
    return friends


@router.delete("/{username}", status_code=status.HTTP_204_NO_CONTENT)
def remove_friend(
    username: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    target = db.query(models.User).filter(models.User.username == username).first()
    if not target:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found.")

    friendship = (
        db.query(models.Friendship)
        .filter(
            or_(
                and_(
                    models.Friendship.requester_id == current_user.id,
                    models.Friendship.addressee_id == target.id,
                ),
                and_(
                    models.Friendship.requester_id == target.id,
                    models.Friendship.addressee_id == current_user.id,
                ),
            )
        )
        .first()
    )
    if friendship:
        db.delete(friendship)
        db.commit()
