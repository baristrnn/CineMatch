from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from core.auth import get_current_user
from core.supabase_client import get_user_supabase
from ml.instance import engine

router = APIRouter(prefix="/ratings", tags=["ratings"])


class RatingIn(BaseModel):
    rating: int = Field(ge=1, le=10)


@router.put("/{movie_id}")
def rate_movie(movie_id: int, body: RatingIn, user: dict = Depends(get_current_user)):
    if engine.get_movie(movie_id) is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    supabase = get_user_supabase(user["token"])
    supabase.table("user_ratings").upsert({
        "user_id": user["id"],
        "movie_id": movie_id,
        "rating": body.rating,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }).execute()

    return {"movie_id": movie_id, "rating": body.rating}


@router.get("")
def list_ratings(user: dict = Depends(get_current_user)):
    supabase = get_user_supabase(user["token"])
    response = (
        supabase.table("user_ratings")
        .select("movie_id, rating, updated_at")
        .eq("user_id", user["id"])
        .order("updated_at", desc=True)
        .execute()
    )

    ratings = []
    for row in response.data:
        movie = engine.get_movie(row["movie_id"])
        ratings.append({
            "movie_id": row["movie_id"],
            "title": movie["title"] if movie else "Unknown",
            "rating": row["rating"],
            "updated_at": row["updated_at"],
        })

    return ratings


@router.delete("/{movie_id}")
def delete_rating(movie_id: int, user: dict = Depends(get_current_user)):
    supabase = get_user_supabase(user["token"])
    response = (
        supabase.table("user_ratings")
        .delete()
        .eq("user_id", user["id"])
        .eq("movie_id", movie_id)
        .execute()
    )

    if not response.data:
        raise HTTPException(status_code=404, detail="Rating not found")

    return {"deleted": movie_id}