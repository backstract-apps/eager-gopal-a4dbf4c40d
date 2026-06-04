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

    secret_key = """XmHiN-ulh5opmoBlAuJp6DY_TQA1hC2hmr56JwHCNVY="""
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

    secret_key = """XmHiN-ulh5opmoBlAuJp6DY_TQA1hC2hmr56JwHCNVY="""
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


async def get_build_versions(
    request: Request,
    db: Session,
):

    query = db.query(models.BuildVersions)

    build_versions_all = query.all()
    build_versions_all = (
        [new_data.to_dict() for new_data in build_versions_all]
        if build_versions_all
        else build_versions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"build_versions_all": build_versions_all},
    }
    return res


async def get_build_versions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BuildVersions)
    query = query.filter(and_(models.BuildVersions.id == id))

    build_versions_one = query.first()

    build_versions_one = (
        (
            build_versions_one.to_dict()
            if hasattr(build_versions_one, "to_dict")
            else vars(build_versions_one)
        )
        if build_versions_one
        else build_versions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"build_versions_one": build_versions_one},
    }
    return res


async def post_build_versions(
    request: Request,
    db: Session,
    raw_data: schemas.PostBuildVersions,
):
    project_id: Union[int, float] = raw_data.project_id
    prompt_text: str = raw_data.prompt_text
    generated_code: str = raw_data.generated_code
    version_number: Union[int, float] = raw_data.version_number
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "project_id": project_id,
        "prompt_text": prompt_text,
        "created_at_dt": created_at_dt,
        "generated_code": generated_code,
        "version_number": version_number,
    }
    new_build_versions = models.BuildVersions(**record_to_be_added)
    db.add(new_build_versions)
    db.commit()
    db.refresh(new_build_versions)
    build_versions_inserted_record = new_build_versions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"build_versions_inserted_record": build_versions_inserted_record},
    }
    return res


async def put_build_versions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBuildVersionsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    prompt_text: str = raw_data.prompt_text
    generated_code: str = raw_data.generated_code
    version_number: Union[int, float] = raw_data.version_number
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BuildVersions)
    query = query.filter(and_(models.BuildVersions.id == id))
    build_versions_edited_record = query.first()

    if build_versions_edited_record:
        for key, value in {
            "id": id,
            "project_id": project_id,
            "prompt_text": prompt_text,
            "created_at_dt": created_at_dt,
            "generated_code": generated_code,
            "version_number": version_number,
        }.items():
            setattr(build_versions_edited_record, key, value)

        db.commit()

        db.refresh(build_versions_edited_record)

        build_versions_edited_record = (
            build_versions_edited_record.to_dict()
            if hasattr(build_versions_edited_record, "to_dict")
            else vars(build_versions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"build_versions_edited_record": build_versions_edited_record},
    }
    return res


async def delete_build_versions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BuildVersions)
    query = query.filter(and_(models.BuildVersions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        build_versions_deleted = record_to_delete.to_dict()
    else:
        build_versions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"build_versions_deleted": build_versions_deleted},
    }
    return res


async def get_projects(
    request: Request,
    db: Session,
):

    query = db.query(models.Projects)

    projects_all = query.all()
    projects_all = (
        [new_data.to_dict() for new_data in projects_all]
        if projects_all
        else projects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_all": projects_all},
    }
    return res


async def get_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    projects_one = query.first()

    projects_one = (
        (
            projects_one.to_dict()
            if hasattr(projects_one, "to_dict")
            else vars(projects_one)
        )
        if projects_one
        else projects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_one": projects_one},
    }
    return res


async def post_projects(
    request: Request,
    db: Session,
    raw_data: schemas.PostProjects,
):
    user_id: Union[int, float] = raw_data.user_id
    project_name: str = raw_data.project_name
    description: str = raw_data.description
    active_mode: str = raw_data.active_mode
    status: str = raw_data.status
    published_url: str = raw_data.published_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "active_mode": active_mode,
        "description": description,
        "project_name": project_name,
        "created_at_dt": created_at_dt,
        "published_url": published_url,
        "updated_at_dt": updated_at_dt,
    }
    new_projects = models.Projects(**record_to_be_added)
    db.add(new_projects)
    db.commit()
    db.refresh(new_projects)
    projects_inserted_record = new_projects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_inserted_record": projects_inserted_record},
    }
    return res


async def put_projects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProjectsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    project_name: str = raw_data.project_name
    description: str = raw_data.description
    active_mode: str = raw_data.active_mode
    status: str = raw_data.status
    published_url: str = raw_data.published_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))
    projects_edited_record = query.first()

    if projects_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "active_mode": active_mode,
            "description": description,
            "project_name": project_name,
            "created_at_dt": created_at_dt,
            "published_url": published_url,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(projects_edited_record, key, value)

        db.commit()

        db.refresh(projects_edited_record)

        projects_edited_record = (
            projects_edited_record.to_dict()
            if hasattr(projects_edited_record, "to_dict")
            else vars(projects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_edited_record": projects_edited_record},
    }
    return res


async def delete_projects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Projects)
    query = query.filter(and_(models.Projects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        projects_deleted = record_to_delete.to_dict()
    else:
        projects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"projects_deleted": projects_deleted},
    }
    return res


async def get_user_usage_metrics(
    request: Request,
    db: Session,
):

    query = db.query(models.UserUsageMetrics)

    user_usage_metrics_all = query.all()
    user_usage_metrics_all = (
        [new_data.to_dict() for new_data in user_usage_metrics_all]
        if user_usage_metrics_all
        else user_usage_metrics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_metrics_all": user_usage_metrics_all},
    }
    return res


async def get_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Subscriptions)

    subscriptions_all = query.all()
    subscriptions_all = (
        [new_data.to_dict() for new_data in subscriptions_all]
        if subscriptions_all
        else subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_all": subscriptions_all},
    }
    return res


async def get_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    subscriptions_one = query.first()

    subscriptions_one = (
        (
            subscriptions_one.to_dict()
            if hasattr(subscriptions_one, "to_dict")
            else vars(subscriptions_one)
        )
        if subscriptions_one
        else subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_one": subscriptions_one},
    }
    return res


async def post_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptions,
):
    user_id: Union[int, float] = raw_data.user_id
    plan_name: str = raw_data.plan_name
    amount_paid: float = raw_data.amount_paid
    currency: str = raw_data.currency
    payment_status: str = raw_data.payment_status
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "currency": currency,
        "plan_name": plan_name,
        "amount_paid": amount_paid,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "payment_status": payment_status,
    }
    new_subscriptions = models.Subscriptions(**record_to_be_added)
    db.add(new_subscriptions)
    db.commit()
    db.refresh(new_subscriptions)
    subscriptions_inserted_record = new_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_inserted_record": subscriptions_inserted_record},
    }
    return res


async def put_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    plan_name: str = raw_data.plan_name
    amount_paid: float = raw_data.amount_paid
    currency: str = raw_data.currency
    payment_status: str = raw_data.payment_status
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))
    subscriptions_edited_record = query.first()

    if subscriptions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "currency": currency,
            "plan_name": plan_name,
            "amount_paid": amount_paid,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "payment_status": payment_status,
        }.items():
            setattr(subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(subscriptions_edited_record)

        subscriptions_edited_record = (
            subscriptions_edited_record.to_dict()
            if hasattr(subscriptions_edited_record, "to_dict")
            else vars(subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_edited_record": subscriptions_edited_record},
    }
    return res


async def delete_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscriptions_deleted = record_to_delete.to_dict()
    else:
        subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_deleted": subscriptions_deleted},
    }
    return res


async def get_user_usage_metrics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserUsageMetrics)
    query = query.filter(and_(models.UserUsageMetrics.id == id))

    user_usage_metrics_one = query.first()

    user_usage_metrics_one = (
        (
            user_usage_metrics_one.to_dict()
            if hasattr(user_usage_metrics_one, "to_dict")
            else vars(user_usage_metrics_one)
        )
        if user_usage_metrics_one
        else user_usage_metrics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_metrics_one": user_usage_metrics_one},
    }
    return res


async def post_user_usage_metrics(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserUsageMetrics,
):
    user_id: Union[int, float] = raw_data.user_id
    total_builds: Union[int, float] = raw_data.total_builds
    total_publishes: Union[int, float] = raw_data.total_publishes
    modes_accessed: str = raw_data.modes_accessed
    last_build_at_dt: str = convert_to_datetime(raw_data.last_build_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "total_builds": total_builds,
        "updated_at_dt": updated_at_dt,
        "modes_accessed": modes_accessed,
        "total_publishes": total_publishes,
        "last_build_at_dt": last_build_at_dt,
    }
    new_user_usage_metrics = models.UserUsageMetrics(**record_to_be_added)
    db.add(new_user_usage_metrics)
    db.commit()
    db.refresh(new_user_usage_metrics)
    user_usage_metrics_inserted_record = new_user_usage_metrics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_usage_metrics_inserted_record": user_usage_metrics_inserted_record
        },
    }
    return res


async def put_user_usage_metrics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserUsageMetricsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    total_builds: Union[int, float] = raw_data.total_builds
    total_publishes: Union[int, float] = raw_data.total_publishes
    modes_accessed: str = raw_data.modes_accessed
    last_build_at_dt: str = convert_to_datetime(raw_data.last_build_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserUsageMetrics)
    query = query.filter(and_(models.UserUsageMetrics.id == id))
    user_usage_metrics_edited_record = query.first()

    if user_usage_metrics_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "total_builds": total_builds,
            "updated_at_dt": updated_at_dt,
            "modes_accessed": modes_accessed,
            "total_publishes": total_publishes,
            "last_build_at_dt": last_build_at_dt,
        }.items():
            setattr(user_usage_metrics_edited_record, key, value)

        db.commit()

        db.refresh(user_usage_metrics_edited_record)

        user_usage_metrics_edited_record = (
            user_usage_metrics_edited_record.to_dict()
            if hasattr(user_usage_metrics_edited_record, "to_dict")
            else vars(user_usage_metrics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_metrics_edited_record": user_usage_metrics_edited_record},
    }
    return res


async def delete_user_usage_metrics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserUsageMetrics)
    query = query.filter(and_(models.UserUsageMetrics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_usage_metrics_deleted = record_to_delete.to_dict()
    else:
        user_usage_metrics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_metrics_deleted": user_usage_metrics_deleted},
    }
    return res


async def get_ai_modes(
    request: Request,
    db: Session,
):

    query = db.query(models.AiModes)

    ai_modes_all = query.all()
    ai_modes_all = (
        [new_data.to_dict() for new_data in ai_modes_all]
        if ai_modes_all
        else ai_modes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_modes_all": ai_modes_all},
    }
    return res


async def get_ai_modes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiModes)
    query = query.filter(and_(models.AiModes.id == id))

    ai_modes_one = query.first()

    ai_modes_one = (
        (
            ai_modes_one.to_dict()
            if hasattr(ai_modes_one, "to_dict")
            else vars(ai_modes_one)
        )
        if ai_modes_one
        else ai_modes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_modes_one": ai_modes_one},
    }
    return res


async def post_ai_modes(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiModes,
):
    mode_label: str = raw_data.mode_label
    mode_name: str = raw_data.mode_name
    description: str = raw_data.description
    upgrade_price: float = raw_data.upgrade_price
    is_free: Union[int, float] = raw_data.is_free
    max_screens: Union[int, float] = raw_data.max_screens
    allows_db_integration: Union[int, float] = raw_data.allows_db_integration
    allows_auth_system: Union[int, float] = raw_data.allows_auth_system
    allows_api_connections: Union[int, float] = raw_data.allows_api_connections
    allows_custom_domain: Union[int, float] = raw_data.allows_custom_domain
    allows_code_download: Union[int, float] = raw_data.allows_code_download
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_free": is_free,
        "mode_name": mode_name,
        "mode_label": mode_label,
        "description": description,
        "max_screens": max_screens,
        "created_at_dt": created_at_dt,
        "upgrade_price": upgrade_price,
        "allows_auth_system": allows_auth_system,
        "allows_code_download": allows_code_download,
        "allows_custom_domain": allows_custom_domain,
        "allows_db_integration": allows_db_integration,
        "allows_api_connections": allows_api_connections,
    }
    new_ai_modes = models.AiModes(**record_to_be_added)
    db.add(new_ai_modes)
    db.commit()
    db.refresh(new_ai_modes)
    ai_modes_inserted_record = new_ai_modes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_modes_inserted_record": ai_modes_inserted_record},
    }
    return res


async def put_ai_modes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiModesId,
):
    id: str = raw_data.id
    mode_label: str = raw_data.mode_label
    mode_name: str = raw_data.mode_name
    description: str = raw_data.description
    upgrade_price: float = raw_data.upgrade_price
    is_free: Union[int, float] = raw_data.is_free
    max_screens: Union[int, float] = raw_data.max_screens
    allows_db_integration: Union[int, float] = raw_data.allows_db_integration
    allows_auth_system: Union[int, float] = raw_data.allows_auth_system
    allows_api_connections: Union[int, float] = raw_data.allows_api_connections
    allows_custom_domain: Union[int, float] = raw_data.allows_custom_domain
    allows_code_download: Union[int, float] = raw_data.allows_code_download
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AiModes)
    query = query.filter(and_(models.AiModes.id == id))
    ai_modes_edited_record = query.first()

    if ai_modes_edited_record:
        for key, value in {
            "id": id,
            "is_free": is_free,
            "mode_name": mode_name,
            "mode_label": mode_label,
            "description": description,
            "max_screens": max_screens,
            "created_at_dt": created_at_dt,
            "upgrade_price": upgrade_price,
            "allows_auth_system": allows_auth_system,
            "allows_code_download": allows_code_download,
            "allows_custom_domain": allows_custom_domain,
            "allows_db_integration": allows_db_integration,
            "allows_api_connections": allows_api_connections,
        }.items():
            setattr(ai_modes_edited_record, key, value)

        db.commit()

        db.refresh(ai_modes_edited_record)

        ai_modes_edited_record = (
            ai_modes_edited_record.to_dict()
            if hasattr(ai_modes_edited_record, "to_dict")
            else vars(ai_modes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_modes_edited_record": ai_modes_edited_record},
    }
    return res


async def delete_ai_modes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiModes)
    query = query.filter(and_(models.AiModes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_modes_deleted = record_to_delete.to_dict()
    else:
        ai_modes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_modes_deleted": ai_modes_deleted},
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


async def get_publish_deployments(
    request: Request,
    db: Session,
):

    query = db.query(models.PublishDeployments)

    publish_deployments_all = query.all()
    publish_deployments_all = (
        [new_data.to_dict() for new_data in publish_deployments_all]
        if publish_deployments_all
        else publish_deployments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"publish_deployments_all": publish_deployments_all},
    }
    return res


async def get_publish_deployments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PublishDeployments)
    query = query.filter(and_(models.PublishDeployments.id == id))

    publish_deployments_one = query.first()

    publish_deployments_one = (
        (
            publish_deployments_one.to_dict()
            if hasattr(publish_deployments_one, "to_dict")
            else vars(publish_deployments_one)
        )
        if publish_deployments_one
        else publish_deployments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"publish_deployments_one": publish_deployments_one},
    }
    return res


async def post_publish_deployments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPublishDeployments,
):
    project_id: Union[int, float] = raw_data.project_id
    build_version_id: Union[int, float] = raw_data.build_version_id
    deployed_url: str = raw_data.deployed_url
    domain_type: str = raw_data.domain_type
    custom_domain: str = raw_data.custom_domain
    deploy_status: str = raw_data.deploy_status
    deployed_at_dt: str = convert_to_datetime(raw_data.deployed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "project_id": project_id,
        "domain_type": domain_type,
        "deployed_url": deployed_url,
        "created_at_dt": created_at_dt,
        "custom_domain": custom_domain,
        "deploy_status": deploy_status,
        "deployed_at_dt": deployed_at_dt,
        "build_version_id": build_version_id,
    }
    new_publish_deployments = models.PublishDeployments(**record_to_be_added)
    db.add(new_publish_deployments)
    db.commit()
    db.refresh(new_publish_deployments)
    publish_deployments_inserted_record = new_publish_deployments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "publish_deployments_inserted_record": publish_deployments_inserted_record
        },
    }
    return res


async def put_publish_deployments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPublishDeploymentsId,
):
    id: str = raw_data.id
    project_id: Union[int, float] = raw_data.project_id
    build_version_id: Union[int, float] = raw_data.build_version_id
    deployed_url: str = raw_data.deployed_url
    domain_type: str = raw_data.domain_type
    custom_domain: str = raw_data.custom_domain
    deploy_status: str = raw_data.deploy_status
    deployed_at_dt: str = convert_to_datetime(raw_data.deployed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PublishDeployments)
    query = query.filter(and_(models.PublishDeployments.id == id))
    publish_deployments_edited_record = query.first()

    if publish_deployments_edited_record:
        for key, value in {
            "id": id,
            "project_id": project_id,
            "domain_type": domain_type,
            "deployed_url": deployed_url,
            "created_at_dt": created_at_dt,
            "custom_domain": custom_domain,
            "deploy_status": deploy_status,
            "deployed_at_dt": deployed_at_dt,
            "build_version_id": build_version_id,
        }.items():
            setattr(publish_deployments_edited_record, key, value)

        db.commit()

        db.refresh(publish_deployments_edited_record)

        publish_deployments_edited_record = (
            publish_deployments_edited_record.to_dict()
            if hasattr(publish_deployments_edited_record, "to_dict")
            else vars(publish_deployments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "publish_deployments_edited_record": publish_deployments_edited_record
        },
    }
    return res


async def delete_publish_deployments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PublishDeployments)
    query = query.filter(and_(models.PublishDeployments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        publish_deployments_deleted = record_to_delete.to_dict()
    else:
        publish_deployments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"publish_deployments_deleted": publish_deployments_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYW5kZWVwMjVqYW44M0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJhNDMzODYzYWNiNjA0NzFhYTEzNzI0M2FhZjI2YWI4NyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJTYW5kZWVwIEt1bWFyU2luZ2giLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODExNjMyODgsICJleHBpcnlfdGltZSI6IDE3ODExNjMyODh9ltdc8aiRP2IlipX76-cyS0r3nUnej__ravHWPbMwyFKvQPOczj7OzfgVuqMVnh3_-XO-d-CbFtiBiD90OBBIBA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f0c2420f6bf9468883280cd6f9c46a24",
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
            """XmHiN-ulh5opmoBlAuJp6DY_TQA1hC2hmr56JwHCNVY=""",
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
