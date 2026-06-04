from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AiModes(BaseModel):
    mode_label: str
    mode_name: str
    description: Optional[str]=None
    upgrade_price: float
    is_free: int
    max_screens: Optional[Union[int, float]]=None
    allows_db_integration: int
    allows_auth_system: int
    allows_api_connections: int
    allows_custom_domain: int
    allows_code_download: int
    created_at_dt: Optional[Any]=None


class ReadAiModes(BaseModel):
    mode_label: str
    mode_name: str
    description: Optional[str]=None
    upgrade_price: float
    is_free: int
    max_screens: Optional[Union[int, float]]=None
    allows_db_integration: int
    allows_auth_system: int
    allows_api_connections: int
    allows_custom_domain: int
    allows_code_download: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BuildVersions(BaseModel):
    project_id: int
    prompt_text: str
    generated_code: Optional[str]=None
    version_number: int
    created_at_dt: Optional[Any]=None


class ReadBuildVersions(BaseModel):
    project_id: int
    prompt_text: str
    generated_code: Optional[str]=None
    version_number: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Projects(BaseModel):
    user_id: int
    project_name: str
    description: Optional[str]=None
    active_mode: str
    status: str
    published_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProjects(BaseModel):
    user_id: int
    project_name: str
    description: Optional[str]=None
    active_mode: str
    status: str
    published_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PublishDeployments(BaseModel):
    project_id: int
    build_version_id: int
    deployed_url: str
    domain_type: str
    custom_domain: Optional[str]=None
    deploy_status: str
    deployed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadPublishDeployments(BaseModel):
    project_id: int
    build_version_id: int
    deployed_url: str
    domain_type: str
    custom_domain: Optional[str]=None
    deploy_status: str
    deployed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subscriptions(BaseModel):
    user_id: int
    plan_name: str
    amount_paid: float
    currency: str
    payment_status: str
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSubscriptions(BaseModel):
    user_id: int
    plan_name: str
    amount_paid: float
    currency: str
    payment_status: str
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserUsageMetrics(BaseModel):
    user_id: int
    total_builds: int
    total_publishes: int
    modes_accessed: Optional[str]=None
    last_build_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserUsageMetrics(BaseModel):
    user_id: int
    total_builds: int
    total_publishes: int
    modes_accessed: Optional[str]=None
    last_build_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostBuildVersions(BaseModel):
    project_id: int = Field(...)
    prompt_text: str = Field(..., max_length=100)
    generated_code: Optional[str]=None
    version_number: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBuildVersionsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: int = Field(...)
    prompt_text: str = Field(..., max_length=100)
    generated_code: Optional[str]=None
    version_number: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProjects(BaseModel):
    user_id: int = Field(...)
    project_name: str = Field(..., max_length=150)
    description: Optional[str]=None
    active_mode: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    published_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    project_name: str = Field(..., max_length=150)
    description: Optional[str]=None
    active_mode: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    published_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptions(BaseModel):
    user_id: int = Field(...)
    plan_name: str = Field(..., max_length=30)
    amount_paid: Any = Field(...)
    currency: str = Field(..., max_length=10)
    payment_status: str = Field(..., max_length=20)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    plan_name: str = Field(..., max_length=30)
    amount_paid: Any = Field(...)
    currency: str = Field(..., max_length=10)
    payment_status: str = Field(..., max_length=20)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserUsageMetrics(BaseModel):
    user_id: int = Field(...)
    total_builds: int = Field(...)
    total_publishes: int = Field(...)
    modes_accessed: Optional[str]=None
    last_build_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserUsageMetricsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    total_builds: int = Field(...)
    total_publishes: int = Field(...)
    modes_accessed: Optional[str]=None
    last_build_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiModes(BaseModel):
    mode_label: str = Field(..., max_length=10)
    mode_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    upgrade_price: Any = Field(...)
    is_free: Union[int, float] = Field(...)
    max_screens: Optional[Union[int, float]]=None
    allows_db_integration: Union[int, float] = Field(...)
    allows_auth_system: Union[int, float] = Field(...)
    allows_api_connections: Union[int, float] = Field(...)
    allows_custom_domain: Union[int, float] = Field(...)
    allows_code_download: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiModesId(BaseModel):
    id: str = Field(..., max_length=100)
    mode_label: str = Field(..., max_length=10)
    mode_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    upgrade_price: Any = Field(...)
    is_free: Union[int, float] = Field(...)
    max_screens: Optional[Union[int, float]]=None
    allows_db_integration: Union[int, float] = Field(...)
    allows_auth_system: Union[int, float] = Field(...)
    allows_api_connections: Union[int, float] = Field(...)
    allows_custom_domain: Union[int, float] = Field(...)
    allows_code_download: Union[int, float] = Field(...)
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



class PostPublishDeployments(BaseModel):
    project_id: Union[int, float] = Field(...)
    build_version_id: Union[int, float] = Field(...)
    deployed_url: str = Field(..., max_length=100)
    domain_type: str = Field(..., max_length=20)
    custom_domain: Optional[str]=None
    deploy_status: str = Field(..., max_length=20)
    deployed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPublishDeploymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    project_id: Union[int, float] = Field(...)
    build_version_id: Union[int, float] = Field(...)
    deployed_url: str = Field(..., max_length=100)
    domain_type: str = Field(..., max_length=20)
    custom_domain: Optional[str]=None
    deploy_status: str = Field(..., max_length=20)
    deployed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetBuildVersionsIdQueryParams(BaseModel):
    """Query parameter validation for get_build_versions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBuildVersionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_build_versions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_projects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserUsageMetricsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_usage_metrics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserUsageMetricsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_usage_metrics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiModesIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_modes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiModesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_modes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPublishDeploymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_publish_deployments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePublishDeploymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_publish_deployments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
