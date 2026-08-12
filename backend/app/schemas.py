from datetime import datetime
from typing import Optional, Literal

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------- Auth ----------

class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[a-zA-Z0-9_.]+$")
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=64)


class LoginRequest(BaseModel):
    username_or_email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- User ----------

class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    display_name: str
    avatar_url: Optional[str] = None


class UserMe(UserPublic):
    email: EmailStr
    created_at: datetime


# ---------- Friendship ----------

class FriendRequestCreate(BaseModel):
    username: str


class FriendshipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    requester: UserPublic
    addressee: UserPublic
    created_at: datetime


class FriendActionRequest(BaseModel):
    action: Literal["accept", "decline"]


# ---------- Comments / Reactions ----------

class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=500)


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    body: str
    created_at: datetime
    author: UserPublic


class ReactionCreate(BaseModel):
    emoji: str = Field(min_length=1, max_length=8)


class ReactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    emoji: str
    author: UserPublic


# ---------- Photo ----------

class PhotoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    image_url: str
    caption: Optional[str]
    created_at: datetime
    owner: UserPublic
    comments: list[CommentOut] = []
    reactions: list[ReactionOut] = []
