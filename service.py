from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_gallery_items(
    request: Request,
    db: Session,
):

    query = db.query(models.GalleryItems)

    gallery_items_all = query.all()
    gallery_items_all = (
        [new_data.to_dict() for new_data in gallery_items_all]
        if gallery_items_all
        else gallery_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_items_all": gallery_items_all},
    }
    return res


async def get_gallery_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GalleryItems)
    query = query.filter(and_(models.GalleryItems.id == id))

    gallery_items_one = query.first()

    gallery_items_one = (
        (
            gallery_items_one.to_dict()
            if hasattr(gallery_items_one, "to_dict")
            else vars(gallery_items_one)
        )
        if gallery_items_one
        else gallery_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_items_one": gallery_items_one},
    }
    return res


async def post_gallery_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostGalleryItems,
):
    image_url: str = raw_data.image_url
    alt_text: str = raw_data.alt_text
    category: str = raw_data.category
    caption: str = raw_data.caption
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "caption": caption,
        "alt_text": alt_text,
        "category": category,
        "image_url": image_url,
        "is_featured": is_featured,
        "created_at_dt": created_at_dt,
    }
    new_gallery_items = models.GalleryItems(**record_to_be_added)
    db.add(new_gallery_items)
    db.commit()
    db.refresh(new_gallery_items)
    gallery_items_inserted_record = new_gallery_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_items_inserted_record": gallery_items_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    reviewer_name: str = raw_data.reviewer_name
    rating: Union[int, float] = raw_data.rating
    review_text: str = raw_data.review_text
    review_date_dt: str = convert_to_datetime(raw_data.review_date_dt)
    source: str = raw_data.source
    is_highlighted: Union[int, float] = raw_data.is_highlighted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "source": source,
        "user_id": user_id,
        "review_text": review_text,
        "created_at_dt": created_at_dt,
        "reviewer_name": reviewer_name,
        "is_highlighted": is_highlighted,
        "review_date_dt": review_date_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def get_location_info(
    request: Request,
    db: Session,
):

    query = db.query(models.LocationInfo)

    location_info_all = query.all()
    location_info_all = (
        [new_data.to_dict() for new_data in location_info_all]
        if location_info_all
        else location_info_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"location_info_all": location_info_all},
    }
    return res


async def get_menu_items(
    request: Request,
    db: Session,
):

    query = db.query(models.MenuItems)

    menu_items_all = query.all()
    menu_items_all = (
        [new_data.to_dict() for new_data in menu_items_all]
        if menu_items_all
        else menu_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_all": menu_items_all},
    }
    return res


async def get_menu_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuItems)
    query = query.filter(and_(models.MenuItems.id == id))

    menu_items_one = query.first()

    menu_items_one = (
        (
            menu_items_one.to_dict()
            if hasattr(menu_items_one, "to_dict")
            else vars(menu_items_one)
        )
        if menu_items_one
        else menu_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_one": menu_items_one},
    }
    return res


async def post_menu_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostMenuItems,
):
    name: str = raw_data.name
    description: str = raw_data.description
    price: float = raw_data.price
    category: str = raw_data.category
    dietary_tags: str = raw_data.dietary_tags
    image_url: str = raw_data.image_url
    is_available: Union[int, float] = raw_data.is_available
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "price": price,
        "category": category,
        "image_url": image_url,
        "description": description,
        "is_featured": is_featured,
        "dietary_tags": dietary_tags,
        "is_available": is_available,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_menu_items = models.MenuItems(**record_to_be_added)
    db.add(new_menu_items)
    db.commit()
    db.refresh(new_menu_items)
    menu_items_inserted_record = new_menu_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_inserted_record": menu_items_inserted_record},
    }
    return res


async def put_menu_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMenuItemsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    price: float = raw_data.price
    category: str = raw_data.category
    dietary_tags: str = raw_data.dietary_tags
    image_url: str = raw_data.image_url
    is_available: Union[int, float] = raw_data.is_available
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MenuItems)
    query = query.filter(and_(models.MenuItems.id == id))
    menu_items_edited_record = query.first()

    if menu_items_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "price": price,
            "category": category,
            "image_url": image_url,
            "description": description,
            "is_featured": is_featured,
            "dietary_tags": dietary_tags,
            "is_available": is_available,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(menu_items_edited_record, key, value)

        db.commit()

        db.refresh(menu_items_edited_record)

        menu_items_edited_record = (
            menu_items_edited_record.to_dict()
            if hasattr(menu_items_edited_record, "to_dict")
            else vars(menu_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_edited_record": menu_items_edited_record},
    }
    return res


async def delete_menu_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuItems)
    query = query.filter(and_(models.MenuItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        menu_items_deleted = record_to_delete.to_dict()
    else:
        menu_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_deleted": menu_items_deleted},
    }
    return res


async def get_reservations(
    request: Request,
    db: Session,
):

    query = db.query(models.Reservations)

    reservations_all = query.all()
    reservations_all = (
        [new_data.to_dict() for new_data in reservations_all]
        if reservations_all
        else reservations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_all": reservations_all},
    }
    return res


async def get_reservations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reservations)
    query = query.filter(and_(models.Reservations.id == id))

    reservations_one = query.first()

    reservations_one = (
        (
            reservations_one.to_dict()
            if hasattr(reservations_one, "to_dict")
            else vars(reservations_one)
        )
        if reservations_one
        else reservations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_one": reservations_one},
    }
    return res


async def post_reservations(
    request: Request,
    db: Session,
    raw_data: schemas.PostReservations,
):
    user_id: Union[int, float] = raw_data.user_id
    guest_name: str = raw_data.guest_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    reservation_date_dt: str = convert_to_datetime(raw_data.reservation_date_dt)
    reservation_time_str: str = convert_to_datetime(raw_data.reservation_time_str)
    party_size: Union[int, float] = raw_data.party_size
    occasion: str = raw_data.occasion
    special_requests: str = raw_data.special_requests
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "phone": phone,
        "user_id": user_id,
        "occasion": occasion,
        "guest_name": guest_name,
        "party_size": party_size,
        "created_at_dt": created_at_dt,
        "special_requests": special_requests,
        "reservation_date_dt": reservation_date_dt,
        "reservation_time_str": reservation_time_str,
    }
    new_reservations = models.Reservations(**record_to_be_added)
    db.add(new_reservations)
    db.commit()
    db.refresh(new_reservations)
    reservations_inserted_record = new_reservations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_inserted_record": reservations_inserted_record},
    }
    return res


async def put_reservations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReservationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    guest_name: str = raw_data.guest_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    reservation_date_dt: str = convert_to_datetime(raw_data.reservation_date_dt)
    reservation_time_str: str = convert_to_datetime(raw_data.reservation_time_str)
    party_size: Union[int, float] = raw_data.party_size
    occasion: str = raw_data.occasion
    special_requests: str = raw_data.special_requests
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reservations)
    query = query.filter(and_(models.Reservations.id == id))
    reservations_edited_record = query.first()

    if reservations_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "phone": phone,
            "user_id": user_id,
            "occasion": occasion,
            "guest_name": guest_name,
            "party_size": party_size,
            "created_at_dt": created_at_dt,
            "special_requests": special_requests,
            "reservation_date_dt": reservation_date_dt,
            "reservation_time_str": reservation_time_str,
        }.items():
            setattr(reservations_edited_record, key, value)

        db.commit()

        db.refresh(reservations_edited_record)

        reservations_edited_record = (
            reservations_edited_record.to_dict()
            if hasattr(reservations_edited_record, "to_dict")
            else vars(reservations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_edited_record": reservations_edited_record},
    }
    return res


async def delete_reservations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reservations)
    query = query.filter(and_(models.Reservations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reservations_deleted = record_to_delete.to_dict()
    else:
        reservations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_deleted": reservations_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_operating_hours(
    request: Request,
    db: Session,
):

    query = db.query(models.OperatingHours)

    operating_hours_all = query.all()
    operating_hours_all = (
        [new_data.to_dict() for new_data in operating_hours_all]
        if operating_hours_all
        else operating_hours_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"operating_hours_all": operating_hours_all},
    }
    return res


async def get_operating_hours_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OperatingHours)
    query = query.filter(and_(models.OperatingHours.id == id))

    operating_hours_one = query.first()

    operating_hours_one = (
        (
            operating_hours_one.to_dict()
            if hasattr(operating_hours_one, "to_dict")
            else vars(operating_hours_one)
        )
        if operating_hours_one
        else operating_hours_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"operating_hours_one": operating_hours_one},
    }
    return res


async def post_operating_hours(
    request: Request,
    db: Session,
    raw_data: schemas.PostOperatingHours,
):
    day_of_week: str = raw_data.day_of_week
    opening_time_str: str = convert_to_datetime(raw_data.opening_time_str)
    closing_time_str: str = convert_to_datetime(raw_data.closing_time_str)
    is_closed: Union[int, float] = raw_data.is_closed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_closed": is_closed,
        "day_of_week": day_of_week,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "closing_time_str": closing_time_str,
        "opening_time_str": opening_time_str,
    }
    new_operating_hours = models.OperatingHours(**record_to_be_added)
    db.add(new_operating_hours)
    db.commit()
    db.refresh(new_operating_hours)
    operating_hours_inserted_record = new_operating_hours.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"operating_hours_inserted_record": operating_hours_inserted_record},
    }
    return res


async def put_operating_hours_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOperatingHoursId,
):
    id: str = raw_data.id
    day_of_week: str = raw_data.day_of_week
    opening_time_str: str = convert_to_datetime(raw_data.opening_time_str)
    closing_time_str: str = convert_to_datetime(raw_data.closing_time_str)
    is_closed: Union[int, float] = raw_data.is_closed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.OperatingHours)
    query = query.filter(and_(models.OperatingHours.id == id))
    operating_hours_edited_record = query.first()

    if operating_hours_edited_record:
        for key, value in {
            "id": id,
            "is_closed": is_closed,
            "day_of_week": day_of_week,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "closing_time_str": closing_time_str,
            "opening_time_str": opening_time_str,
        }.items():
            setattr(operating_hours_edited_record, key, value)

        db.commit()

        db.refresh(operating_hours_edited_record)

        operating_hours_edited_record = (
            operating_hours_edited_record.to_dict()
            if hasattr(operating_hours_edited_record, "to_dict")
            else vars(operating_hours_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"operating_hours_edited_record": operating_hours_edited_record},
    }
    return res


async def get_chefs(
    request: Request,
    db: Session,
):

    query = db.query(models.Chefs)

    chefs_all = query.all()
    chefs_all = (
        [new_data.to_dict() for new_data in chefs_all] if chefs_all else chefs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chefs_all": chefs_all},
    }
    return res


async def get_chefs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chefs)
    query = query.filter(and_(models.Chefs.id == id))

    chefs_one = query.first()

    chefs_one = (
        (chefs_one.to_dict() if hasattr(chefs_one, "to_dict") else vars(chefs_one))
        if chefs_one
        else chefs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chefs_one": chefs_one},
    }
    return res


async def post_chefs(
    request: Request,
    db: Session,
    raw_data: schemas.PostChefs,
):
    name: str = raw_data.name
    title: str = raw_data.title
    bio: str = raw_data.bio
    photo_url: str = raw_data.photo_url
    specialties: str = raw_data.specialties
    years_experience: Union[int, float] = raw_data.years_experience
    signature_dish: str = raw_data.signature_dish
    philosophy_quote: str = raw_data.philosophy_quote
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "name": name,
        "title": title,
        "photo_url": photo_url,
        "specialties": specialties,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "signature_dish": signature_dish,
        "philosophy_quote": philosophy_quote,
        "years_experience": years_experience,
    }
    new_chefs = models.Chefs(**record_to_be_added)
    db.add(new_chefs)
    db.commit()
    db.refresh(new_chefs)
    chefs_inserted_record = new_chefs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chefs_inserted_record": chefs_inserted_record},
    }
    return res


async def put_chefs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChefsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    title: str = raw_data.title
    bio: str = raw_data.bio
    photo_url: str = raw_data.photo_url
    specialties: str = raw_data.specialties
    years_experience: Union[int, float] = raw_data.years_experience
    signature_dish: str = raw_data.signature_dish
    philosophy_quote: str = raw_data.philosophy_quote
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Chefs)
    query = query.filter(and_(models.Chefs.id == id))
    chefs_edited_record = query.first()

    if chefs_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "name": name,
            "title": title,
            "photo_url": photo_url,
            "specialties": specialties,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "signature_dish": signature_dish,
            "philosophy_quote": philosophy_quote,
            "years_experience": years_experience,
        }.items():
            setattr(chefs_edited_record, key, value)

        db.commit()

        db.refresh(chefs_edited_record)

        chefs_edited_record = (
            chefs_edited_record.to_dict()
            if hasattr(chefs_edited_record, "to_dict")
            else vars(chefs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chefs_edited_record": chefs_edited_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    reviewer_name: str = raw_data.reviewer_name
    rating: Union[int, float] = raw_data.rating
    review_text: str = raw_data.review_text
    review_date_dt: str = convert_to_datetime(raw_data.review_date_dt)
    source: str = raw_data.source
    is_highlighted: Union[int, float] = raw_data.is_highlighted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "source": source,
            "user_id": user_id,
            "review_text": review_text,
            "created_at_dt": created_at_dt,
            "reviewer_name": reviewer_name,
            "is_highlighted": is_highlighted,
            "review_date_dt": review_date_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def get_location_info_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LocationInfo)
    query = query.filter(and_(models.LocationInfo.id == id))

    location_info_one = query.first()

    location_info_one = (
        (
            location_info_one.to_dict()
            if hasattr(location_info_one, "to_dict")
            else vars(location_info_one)
        )
        if location_info_one
        else location_info_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"location_info_one": location_info_one},
    }
    return res


async def post_location_info(
    request: Request,
    db: Session,
    raw_data: schemas.PostLocationInfo,
):
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    state: str = raw_data.state
    zip_code: str = raw_data.zip_code
    phone_number: str = raw_data.phone_number
    email_address: str = raw_data.email_address
    map_embed_url: str = raw_data.map_embed_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "state": state,
        "zip_code": zip_code,
        "phone_number": phone_number,
        "address_line1": address_line1,
        "address_line2": address_line2,
        "created_at_dt": created_at_dt,
        "email_address": email_address,
        "map_embed_url": map_embed_url,
        "updated_at_dt": updated_at_dt,
    }
    new_location_info = models.LocationInfo(**record_to_be_added)
    db.add(new_location_info)
    db.commit()
    db.refresh(new_location_info)
    location_info_inserted_record = new_location_info.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"location_info_inserted_record": location_info_inserted_record},
    }
    return res


async def put_location_info_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLocationInfoId,
):
    id: str = raw_data.id
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    state: str = raw_data.state
    zip_code: str = raw_data.zip_code
    phone_number: str = raw_data.phone_number
    email_address: str = raw_data.email_address
    map_embed_url: str = raw_data.map_embed_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LocationInfo)
    query = query.filter(and_(models.LocationInfo.id == id))
    location_info_edited_record = query.first()

    if location_info_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "state": state,
            "zip_code": zip_code,
            "phone_number": phone_number,
            "address_line1": address_line1,
            "address_line2": address_line2,
            "created_at_dt": created_at_dt,
            "email_address": email_address,
            "map_embed_url": map_embed_url,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(location_info_edited_record, key, value)

        db.commit()

        db.refresh(location_info_edited_record)

        location_info_edited_record = (
            location_info_edited_record.to_dict()
            if hasattr(location_info_edited_record, "to_dict")
            else vars(location_info_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"location_info_edited_record": location_info_edited_record},
    }
    return res


async def delete_location_info_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LocationInfo)
    query = query.filter(and_(models.LocationInfo.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        location_info_deleted = record_to_delete.to_dict()
    else:
        location_info_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"location_info_deleted": location_info_deleted},
    }
    return res


async def put_gallery_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGalleryItemsId,
):
    id: str = raw_data.id
    image_url: str = raw_data.image_url
    alt_text: str = raw_data.alt_text
    category: str = raw_data.category
    caption: str = raw_data.caption
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GalleryItems)
    query = query.filter(and_(models.GalleryItems.id == id))
    gallery_items_edited_record = query.first()

    if gallery_items_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "alt_text": alt_text,
            "category": category,
            "image_url": image_url,
            "is_featured": is_featured,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(gallery_items_edited_record, key, value)

        db.commit()

        db.refresh(gallery_items_edited_record)

        gallery_items_edited_record = (
            gallery_items_edited_record.to_dict()
            if hasattr(gallery_items_edited_record, "to_dict")
            else vars(gallery_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_items_edited_record": gallery_items_edited_record},
    }
    return res


async def delete_gallery_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GalleryItems)
    query = query.filter(and_(models.GalleryItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        gallery_items_deleted = record_to_delete.to_dict()
    else:
        gallery_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_items_deleted": gallery_items_deleted},
    }
    return res


async def delete_chefs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chefs)
    query = query.filter(and_(models.Chefs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chefs_deleted = record_to_delete.to_dict()
    else:
        chefs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chefs_deleted": chefs_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSswNkBub3Zvc3RhY2suY29tIiwgInVzZXJfaWQiOiAiOTNlZDllMzgyYmNiNDkxMjhjNmI0N2M0MDY3MmRjN2YiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiOTNlZDllMzgyYmNiNDkxMjhjNmI0N2M0MDY3MmRjN2YiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE4NTc0MzksICJleHBpcnlfdGltZSI6IDE3ODE4NTc0Mzl9udp2U0SpTjxWYnsybYtoOOpJK7Vy-ByI3GAnEUbZN1lhnhjoMEAR--yNxb4kJh0llkCqFbIs0sKvDPEAlgSvAw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_665057360c084dbebf08f9c68cbccf83",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_operating_hours_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OperatingHours)
    query = query.filter(and_(models.OperatingHours.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        operating_hours_deleted = record_to_delete.to_dict()
    else:
        operating_hours_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"operating_hours_deleted": operating_hours_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """EK4hdgKpUDqtrpJVksg5e6TLZrcpvX6c92bH7mS2JQo=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """EK4hdgKpUDqtrpJVksg5e6TLZrcpvX6c92bH7mS2JQo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """EK4hdgKpUDqtrpJVksg5e6TLZrcpvX6c92bH7mS2JQo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res
