from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Chefs(BaseModel):
    name: str
    title: Optional[str]=None
    bio: Optional[str]=None
    photo_url: Optional[str]=None
    specialties: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    signature_dish: Optional[str]=None
    philosophy_quote: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadChefs(BaseModel):
    name: str
    title: Optional[str]=None
    bio: Optional[str]=None
    photo_url: Optional[str]=None
    specialties: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    signature_dish: Optional[str]=None
    philosophy_quote: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GalleryItems(BaseModel):
    image_url: str
    alt_text: Optional[str]=None
    category: Optional[str]=None
    caption: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadGalleryItems(BaseModel):
    image_url: str
    alt_text: Optional[str]=None
    category: Optional[str]=None
    caption: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LocationInfo(BaseModel):
    address_line1: str
    address_line2: Optional[str]=None
    city: str
    state: str
    zip_code: str
    phone_number: Optional[str]=None
    email_address: Optional[str]=None
    map_embed_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLocationInfo(BaseModel):
    address_line1: str
    address_line2: Optional[str]=None
    city: str
    state: str
    zip_code: str
    phone_number: Optional[str]=None
    email_address: Optional[str]=None
    map_embed_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MenuItems(BaseModel):
    name: str
    description: Optional[str]=None
    price: Optional[float]=None
    category: Optional[str]=None
    dietary_tags: Optional[str]=None
    image_url: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMenuItems(BaseModel):
    name: str
    description: Optional[str]=None
    price: Optional[float]=None
    category: Optional[str]=None
    dietary_tags: Optional[str]=None
    image_url: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OperatingHours(BaseModel):
    day_of_week: str
    opening_time_str: str
    closing_time_str: str
    is_closed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOperatingHours(BaseModel):
    day_of_week: str
    opening_time_str: str
    closing_time_str: str
    is_closed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reservations(BaseModel):
    user_id: Optional[Union[int, float]]=None
    guest_name: str
    email: str
    phone: Optional[str]=None
    reservation_date_dt: Any
    reservation_time_str: str
    party_size: int
    occasion: Optional[str]=None
    special_requests: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReservations(BaseModel):
    user_id: Optional[Union[int, float]]=None
    guest_name: str
    email: str
    phone: Optional[str]=None
    reservation_date_dt: Any
    reservation_time_str: str
    party_size: int
    occasion: Optional[str]=None
    special_requests: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    reviewer_name: str
    rating: int
    review_text: str
    review_date_dt: Optional[Any]=None
    source: Optional[str]=None
    is_highlighted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    reviewer_name: str
    rating: int
    review_text: str
    review_date_dt: Optional[Any]=None
    source: Optional[str]=None
    is_highlighted: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostGalleryItems(BaseModel):
    image_url: str = Field(..., max_length=255)
    alt_text: Optional[str]=None
    category: Optional[str]=None
    caption: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    reviewer_name: str = Field(..., max_length=255)
    rating: Union[int, float] = Field(...)
    review_text: str = Field(..., max_length=100)
    review_date_dt: Optional[str]=None
    source: Optional[str]=None
    is_highlighted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMenuItems(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Optional[Any]=None
    category: Optional[str]=None
    dietary_tags: Optional[str]=None
    image_url: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMenuItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Optional[Any]=None
    category: Optional[str]=None
    dietary_tags: Optional[str]=None
    image_url: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReservations(BaseModel):
    user_id: Optional[Union[int, float]]=None
    guest_name: str = Field(..., max_length=255)
    email: str = Field(..., max_length=255)
    phone: Optional[str]=None
    reservation_date_dt: str = Field(..., max_length=100)
    reservation_time_str: str = Field(..., max_length=10)
    party_size: Union[int, float] = Field(...)
    occasion: Optional[str]=None
    special_requests: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReservationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    guest_name: str = Field(..., max_length=255)
    email: str = Field(..., max_length=255)
    phone: Optional[str]=None
    reservation_date_dt: str = Field(..., max_length=100)
    reservation_time_str: str = Field(..., max_length=10)
    party_size: Union[int, float] = Field(...)
    occasion: Optional[str]=None
    special_requests: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostOperatingHours(BaseModel):
    day_of_week: str = Field(..., max_length=20)
    opening_time_str: str = Field(..., max_length=10)
    closing_time_str: str = Field(..., max_length=10)
    is_closed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOperatingHoursId(BaseModel):
    id: str = Field(..., max_length=100)
    day_of_week: str = Field(..., max_length=20)
    opening_time_str: str = Field(..., max_length=10)
    closing_time_str: str = Field(..., max_length=10)
    is_closed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChefs(BaseModel):
    name: str = Field(..., max_length=255)
    title: Optional[str]=None
    bio: Optional[str]=None
    photo_url: Optional[str]=None
    specialties: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    signature_dish: Optional[str]=None
    philosophy_quote: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChefsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    title: Optional[str]=None
    bio: Optional[str]=None
    photo_url: Optional[str]=None
    specialties: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    signature_dish: Optional[str]=None
    philosophy_quote: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    reviewer_name: str = Field(..., max_length=255)
    rating: Union[int, float] = Field(...)
    review_text: str = Field(..., max_length=100)
    review_date_dt: Optional[str]=None
    source: Optional[str]=None
    is_highlighted: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLocationInfo(BaseModel):
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    zip_code: str = Field(..., max_length=20)
    phone_number: Optional[str]=None
    email_address: Optional[str]=None
    map_embed_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLocationInfoId(BaseModel):
    id: str = Field(..., max_length=100)
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    zip_code: str = Field(..., max_length=20)
    phone_number: Optional[str]=None
    email_address: Optional[str]=None
    map_embed_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGalleryItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    image_url: str = Field(..., max_length=255)
    alt_text: Optional[str]=None
    category: Optional[str]=None
    caption: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetGalleryItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_gallery_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMenuItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_menu_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMenuItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_menu_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReservationsIdQueryParams(BaseModel):
    """Query parameter validation for get_reservations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReservationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reservations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOperatingHoursIdQueryParams(BaseModel):
    """Query parameter validation for get_operating_hours_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChefsIdQueryParams(BaseModel):
    """Query parameter validation for get_chefs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLocationInfoIdQueryParams(BaseModel):
    """Query parameter validation for get_location_info_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLocationInfoIdQueryParams(BaseModel):
    """Query parameter validation for delete_location_info_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGalleryItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_gallery_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChefsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chefs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOperatingHoursIdQueryParams(BaseModel):
    """Query parameter validation for delete_operating_hours_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
