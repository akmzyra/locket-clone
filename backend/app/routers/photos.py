from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status, Form
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session, joinedload

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db
from app.storage import photo_url, save_photo

router = APIRouter(prefix="/photos", tags=["photos"])


def _to_photo_out(photo: models.Photo) -> schemas.PhotoOut:
    return schemas.PhotoOut(
        id=photo.id,
        image_url=photo_url(photo.image_path),
        caption=photo.caption,
        created_at=photo.created_at,
        owner=photo.owner,
        comments=photo.comments,
        reactions=photo.reactions,
    )


def _friend_ids(db: Session, user_id: str) -> list[str]:
    rows = (
        db.query(models.Friendship)
        .filter(
            models.Friendship.status == models.FriendshipStatus.accepted,
            or_(
                models.Friendship.requester_id == user_id,
                models.Friendship.addressee_id == user_id,
            ),
        )
        .all()
    )
    return [
        row.addressee_id if row.requester_id == user_id else row.requester_id for row in rows
    ]


@router.post("", response_model=schemas.PhotoOut, status_code=status.HTTP_201_CREATED)
def upload_photo(
    caption: str | None = Form(default=None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    filename = save_photo(file)
    photo = models.Photo(owner_id=current_user.id, image_path=filename, caption=caption)
    db.add(photo)
    db.commit()
    db.refresh(photo)
    return _to_photo_out(photo)


@router.get("/feed", response_model=list[schemas.PhotoOut])
def feed(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    visible_ids = _friend_ids(db, current_user.id) + [current_user.id]
    photos = (
        db.query(models.Photo)
        .options(
            joinedload(models.Photo.owner),
            joinedload(models.Photo.comments).joinedload(models.Comment.author),
            joinedload(models.Photo.reactions).joinedload(models.Reaction.author),
        )
        .filter(models.Photo.owner_id.in_(visible_ids))
        .order_by(models.Photo.created_at.desc())
        .limit(100)
        .all()
    )
    return [_to_photo_out(p) for p in photos]


def _get_visible_photo(db: Session, photo_id: str, current_user: models.User) -> models.Photo:
    photo = (
        db.query(models.Photo)
        .options(
            joinedload(models.Photo.owner),
            joinedload(models.Photo.comments).joinedload(models.Comment.author),
            joinedload(models.Photo.reactions).joinedload(models.Reaction.author),
        )
        .filter(models.Photo.id == photo_id)
        .first()
    )
    if not photo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo not found.")
    visible_ids = set(_friend_ids(db, current_user.id) + [current_user.id])
    if photo.owner_id not in visible_ids:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can't view this photo.")
    return photo


@router.get("/{photo_id}", response_model=schemas.PhotoOut)
def get_photo(
    photo_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    photo = _get_visible_photo(db, photo_id, current_user)
    return _to_photo_out(photo)


@router.delete("/{photo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_photo(
    photo_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()
    if not photo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo not found.")
    if photo.owner_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only delete your own photos.")
    db.delete(photo)
    db.commit()


@router.post("/{photo_id}/comments", response_model=schemas.CommentOut, status_code=status.HTTP_201_CREATED)
def add_comment(
    photo_id: str,
    payload: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    photo = _get_visible_photo(db, photo_id, current_user)
    comment = models.Comment(photo_id=photo.id, author_id=current_user.id, body=payload.body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.put("/{photo_id}/reaction", response_model=schemas.ReactionOut)
def set_reaction(
    photo_id: str,
    payload: schemas.ReactionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    photo = _get_visible_photo(db, photo_id, current_user)
    reaction = (
        db.query(models.Reaction)
        .filter(models.Reaction.photo_id == photo.id, models.Reaction.author_id == current_user.id)
        .first()
    )
    if reaction:
        reaction.emoji = payload.emoji
    else:
        reaction = models.Reaction(photo_id=photo.id, author_id=current_user.id, emoji=payload.emoji)
        db.add(reaction)
    db.commit()
    db.refresh(reaction)
    return reaction


@router.delete("/{photo_id}/reaction", status_code=status.HTTP_204_NO_CONTENT)
def remove_reaction(
    photo_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    reaction = (
        db.query(models.Reaction)
        .filter(models.Reaction.photo_id == photo_id, models.Reaction.author_id == current_user.id)
        .first()
    )
    if reaction:
        db.delete(reaction)
        db.commit()
