import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
    Enum,
    UniqueConstraint,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    username = Column(String(32), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    display_name = Column(String(64), nullable=False)
    avatar_url = Column(String(512), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    photos = relationship("Photo", back_populates="owner", cascade="all, delete-orphan")


class FriendshipStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"


class Friendship(Base):
    """Directional request row. requester -> addressee.
    A pair is 'friends' once an accepted row exists (checked both directions)."""

    __tablename__ = "friendships"
    __table_args__ = (UniqueConstraint("requester_id", "addressee_id", name="uq_friend_pair"),)

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    requester_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    addressee_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    status = Column(Enum(FriendshipStatus), default=FriendshipStatus.pending, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    requester = relationship("User", foreign_keys=[requester_id])
    addressee = relationship("User", foreign_keys=[addressee_id])


class Photo(Base):
    __tablename__ = "photos"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    owner_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    image_path = Column(String(512), nullable=False)
    caption = Column(String(280), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    owner = relationship("User", back_populates="photos")
    comments = relationship("Comment", back_populates="photo", cascade="all, delete-orphan")
    reactions = relationship("Reaction", back_populates="photo", cascade="all, delete-orphan")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    photo_id = Column(UUID(as_uuid=False), ForeignKey("photos.id"), nullable=False)
    author_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    photo = relationship("Photo", back_populates="comments")
    author = relationship("User")


class Reaction(Base):
    __tablename__ = "reactions"
    __table_args__ = (UniqueConstraint("photo_id", "author_id", name="uq_reaction_per_user"),)

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    photo_id = Column(UUID(as_uuid=False), ForeignKey("photos.id"), nullable=False)
    author_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    emoji = Column(String(8), nullable=False, default="\u2764\ufe0f")
    created_at = Column(DateTime, default=datetime.utcnow)

    photo = relationship("Photo", back_populates="reactions")
    author = relationship("User")
