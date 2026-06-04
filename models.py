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




class AiModes(Base):
    __tablename__ = "ai_modes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mode_label = Column(String)
    mode_name = Column(String)
    description = Column(String, nullable=True)
    upgrade_price = Column(Float)
    is_free = Column(Integer)
    max_screens = Column(Integer, nullable=True)
    allows_db_integration = Column(Integer)
    allows_auth_system = Column(Integer)
    allows_api_connections = Column(Integer)
    allows_custom_domain = Column(Integer)
    allows_code_download = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BuildVersions(Base):
    __tablename__ = "build_versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    prompt_text = Column(String)
    generated_code = Column(String, nullable=True)
    version_number = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Projects(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    project_name = Column(String)
    description = Column(String, nullable=True)
    active_mode = Column(String)
    status = Column(String)
    published_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PublishDeployments(Base):
    __tablename__ = "publish_deployments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer)
    build_version_id = Column(Integer)
    deployed_url = Column(String)
    domain_type = Column(String)
    custom_domain = Column(String, nullable=True)
    deploy_status = Column(String)
    deployed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Subscriptions(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    plan_name = Column(String)
    amount_paid = Column(Float)
    currency = Column(String)
    payment_status = Column(String)
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserUsageMetrics(Base):
    __tablename__ = "user_usage_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    total_builds = Column(Integer)
    total_publishes = Column(Integer)
    modes_accessed = Column(String, nullable=True)
    last_build_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


