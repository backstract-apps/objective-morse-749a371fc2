from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Chefs(Base):
    __tablename__ = "chefs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    title = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    specialties = Column(String, nullable=True)
    years_experience = Column(Integer, nullable=True)
    signature_dish = Column(String, nullable=True)
    philosophy_quote = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GalleryItems(Base):
    __tablename__ = "gallery_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    image_url = Column(String)
    alt_text = Column(String, nullable=True)
    category = Column(String, nullable=True)
    caption = Column(String, nullable=True)
    is_featured = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LocationInfo(Base):
    __tablename__ = "location_info"

    id = Column(Integer, primary_key=True, autoincrement=True)
    address_line1 = Column(String)
    address_line2 = Column(String, nullable=True)
    city = Column(String)
    state = Column(String)
    zip_code = Column(String)
    phone_number = Column(String, nullable=True)
    email_address = Column(String, nullable=True)
    map_embed_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MenuItems(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    price = Column(Float, nullable=True)
    category = Column(String, nullable=True)
    dietary_tags = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    is_available = Column(Integer, nullable=True)
    is_featured = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OperatingHours(Base):
    __tablename__ = "operating_hours"

    id = Column(Integer, primary_key=True, autoincrement=True)
    day_of_week = Column(String)
    opening_time_str = Column(String)
    closing_time_str = Column(String)
    is_closed = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reservations(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    guest_name = Column(String)
    email = Column(String)
    phone = Column(String, nullable=True)
    reservation_date_dt = Column(DateTime, server_default=text_sql("now()"))
    reservation_time_str = Column(String)
    party_size = Column(Integer)
    occasion = Column(String, nullable=True)
    special_requests = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    reviewer_name = Column(String)
    rating = Column(Integer)
    review_text = Column(String)
    review_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    source = Column(String, nullable=True)
    is_highlighted = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


