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

    secret_key = """FQVRS46hzDFbYyjAVwJwFHcx2YknevOhsN5bnw3NZhE="""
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

    secret_key = """FQVRS46hzDFbYyjAVwJwFHcx2YknevOhsN5bnw3NZhE="""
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


async def get_deals(
    request: Request,
    db: Session,
):

    query = db.query(models.Deals)

    deals_all = query.all()
    deals_all = (
        [new_data.to_dict() for new_data in deals_all] if deals_all else deals_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deals_all": deals_all},
    }
    return res


async def get_customers(
    request: Request,
    db: Session,
):

    query = db.query(models.Customers)

    customers_all = query.all()
    customers_all = (
        [new_data.to_dict() for new_data in customers_all]
        if customers_all
        else customers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_all": customers_all},
    }
    return res


async def get_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    customers_one = query.first()

    customers_one = (
        (
            customers_one.to_dict()
            if hasattr(customers_one, "to_dict")
            else vars(customers_one)
        )
        if customers_one
        else customers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_one": customers_one},
    }
    return res


async def get_deal_line_items(
    request: Request,
    db: Session,
):

    query = db.query(models.DealLineItems)

    deal_line_items_all = query.all()
    deal_line_items_all = (
        [new_data.to_dict() for new_data in deal_line_items_all]
        if deal_line_items_all
        else deal_line_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deal_line_items_all": deal_line_items_all},
    }
    return res


async def get_deal_line_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DealLineItems)
    query = query.filter(and_(models.DealLineItems.id == id))

    deal_line_items_one = query.first()

    deal_line_items_one = (
        (
            deal_line_items_one.to_dict()
            if hasattr(deal_line_items_one, "to_dict")
            else vars(deal_line_items_one)
        )
        if deal_line_items_one
        else deal_line_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deal_line_items_one": deal_line_items_one},
    }
    return res


async def post_deal_line_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostDealLineItems,
):
    deal_id: Union[int, float] = raw_data.deal_id
    price_list_id: Union[int, float] = raw_data.price_list_id
    quantity: Union[int, float] = raw_data.quantity
    margin_pct: float = raw_data.margin_pct
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "deal_id": deal_id,
        "quantity": quantity,
        "margin_pct": margin_pct,
        "created_at_dt": created_at_dt,
        "price_list_id": price_list_id,
    }
    new_deal_line_items = models.DealLineItems(**record_to_be_added)
    db.add(new_deal_line_items)
    db.commit()
    db.refresh(new_deal_line_items)
    deal_line_items_inserted_record = new_deal_line_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deal_line_items_inserted_record": deal_line_items_inserted_record},
    }
    return res


async def put_deal_line_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDealLineItemsId,
):
    id: str = raw_data.id
    deal_id: Union[int, float] = raw_data.deal_id
    price_list_id: Union[int, float] = raw_data.price_list_id
    quantity: Union[int, float] = raw_data.quantity
    margin_pct: float = raw_data.margin_pct
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DealLineItems)
    query = query.filter(and_(models.DealLineItems.id == id))
    deal_line_items_edited_record = query.first()

    if deal_line_items_edited_record:
        for key, value in {
            "id": id,
            "deal_id": deal_id,
            "quantity": quantity,
            "margin_pct": margin_pct,
            "created_at_dt": created_at_dt,
            "price_list_id": price_list_id,
        }.items():
            setattr(deal_line_items_edited_record, key, value)

        db.commit()

        db.refresh(deal_line_items_edited_record)

        deal_line_items_edited_record = (
            deal_line_items_edited_record.to_dict()
            if hasattr(deal_line_items_edited_record, "to_dict")
            else vars(deal_line_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deal_line_items_edited_record": deal_line_items_edited_record},
    }
    return res


async def delete_deal_line_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DealLineItems)
    query = query.filter(and_(models.DealLineItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        deal_line_items_deleted = record_to_delete.to_dict()
    else:
        deal_line_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deal_line_items_deleted": deal_line_items_deleted},
    }
    return res


async def get_price_lists(
    request: Request,
    db: Session,
):

    query = db.query(models.PriceLists)

    price_lists_all = query.all()
    price_lists_all = (
        [new_data.to_dict() for new_data in price_lists_all]
        if price_lists_all
        else price_lists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"price_lists_all": price_lists_all},
    }
    return res


async def get_price_lists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PriceLists)
    query = query.filter(and_(models.PriceLists.id == id))

    price_lists_one = query.first()

    price_lists_one = (
        (
            price_lists_one.to_dict()
            if hasattr(price_lists_one, "to_dict")
            else vars(price_lists_one)
        )
        if price_lists_one
        else price_lists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"price_lists_one": price_lists_one},
    }
    return res


async def post_price_lists(
    request: Request,
    db: Session,
    raw_data: schemas.PostPriceLists,
):
    supplier_id: Union[int, float] = raw_data.supplier_id
    lane_origin: str = raw_data.lane_origin
    lane_destination: str = raw_data.lane_destination
    service_type: str = raw_data.service_type
    base_rate: float = raw_data.base_rate
    currency: str = raw_data.currency
    fuel_surcharge_pct: float = raw_data.fuel_surcharge_pct
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_to_dt: str = convert_to_datetime(raw_data.valid_to_dt)
    version: Union[int, float] = raw_data.version
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "version": version,
        "currency": currency,
        "base_rate": base_rate,
        "lane_origin": lane_origin,
        "supplier_id": supplier_id,
        "valid_to_dt": valid_to_dt,
        "service_type": service_type,
        "created_at_dt": created_at_dt,
        "valid_from_dt": valid_from_dt,
        "lane_destination": lane_destination,
        "fuel_surcharge_pct": fuel_surcharge_pct,
    }
    new_price_lists = models.PriceLists(**record_to_be_added)
    db.add(new_price_lists)
    db.commit()
    db.refresh(new_price_lists)
    price_lists_inserted_record = new_price_lists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"price_lists_inserted_record": price_lists_inserted_record},
    }
    return res


async def put_price_lists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPriceListsId,
):
    id: str = raw_data.id
    supplier_id: Union[int, float] = raw_data.supplier_id
    lane_origin: str = raw_data.lane_origin
    lane_destination: str = raw_data.lane_destination
    service_type: str = raw_data.service_type
    base_rate: float = raw_data.base_rate
    currency: str = raw_data.currency
    fuel_surcharge_pct: float = raw_data.fuel_surcharge_pct
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_to_dt: str = convert_to_datetime(raw_data.valid_to_dt)
    version: Union[int, float] = raw_data.version
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PriceLists)
    query = query.filter(and_(models.PriceLists.id == id))
    price_lists_edited_record = query.first()

    if price_lists_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "version": version,
            "currency": currency,
            "base_rate": base_rate,
            "lane_origin": lane_origin,
            "supplier_id": supplier_id,
            "valid_to_dt": valid_to_dt,
            "service_type": service_type,
            "created_at_dt": created_at_dt,
            "valid_from_dt": valid_from_dt,
            "lane_destination": lane_destination,
            "fuel_surcharge_pct": fuel_surcharge_pct,
        }.items():
            setattr(price_lists_edited_record, key, value)

        db.commit()

        db.refresh(price_lists_edited_record)

        price_lists_edited_record = (
            price_lists_edited_record.to_dict()
            if hasattr(price_lists_edited_record, "to_dict")
            else vars(price_lists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"price_lists_edited_record": price_lists_edited_record},
    }
    return res


async def get_suppliers(
    request: Request,
    db: Session,
):

    query = db.query(models.Suppliers)

    suppliers_all = query.all()
    suppliers_all = (
        [new_data.to_dict() for new_data in suppliers_all]
        if suppliers_all
        else suppliers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_all": suppliers_all},
    }
    return res


async def delete_price_lists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PriceLists)
    query = query.filter(and_(models.PriceLists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        price_lists_deleted = record_to_delete.to_dict()
    else:
        price_lists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"price_lists_deleted": price_lists_deleted},
    }
    return res


async def get_suppliers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))

    suppliers_one = query.first()

    suppliers_one = (
        (
            suppliers_one.to_dict()
            if hasattr(suppliers_one, "to_dict")
            else vars(suppliers_one)
        )
        if suppliers_one
        else suppliers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_one": suppliers_one},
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


async def post_suppliers(
    request: Request,
    db: Session,
    raw_data: schemas.PostSuppliers,
):
    name: str = raw_data.name
    contact_name: str = raw_data.contact_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    country: str = raw_data.country
    region: str = raw_data.region
    service_type: str = raw_data.service_type
    status: str = raw_data.status
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "notes": notes,
        "phone": phone,
        "region": region,
        "status": status,
        "country": country,
        "contact_name": contact_name,
        "service_type": service_type,
        "created_at_dt": created_at_dt,
    }
    new_suppliers = models.Suppliers(**record_to_be_added)
    db.add(new_suppliers)
    db.commit()
    db.refresh(new_suppliers)
    suppliers_inserted_record = new_suppliers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_inserted_record": suppliers_inserted_record},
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


async def put_suppliers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSuppliersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    contact_name: str = raw_data.contact_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    country: str = raw_data.country
    region: str = raw_data.region
    service_type: str = raw_data.service_type
    status: str = raw_data.status
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))
    suppliers_edited_record = query.first()

    if suppliers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "notes": notes,
            "phone": phone,
            "region": region,
            "status": status,
            "country": country,
            "contact_name": contact_name,
            "service_type": service_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(suppliers_edited_record, key, value)

        db.commit()

        db.refresh(suppliers_edited_record)

        suppliers_edited_record = (
            suppliers_edited_record.to_dict()
            if hasattr(suppliers_edited_record, "to_dict")
            else vars(suppliers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_edited_record": suppliers_edited_record},
    }
    return res


async def get_deals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Deals)
    query = query.filter(and_(models.Deals.id == id))

    deals_one = query.first()

    deals_one = (
        (deals_one.to_dict() if hasattr(deals_one, "to_dict") else vars(deals_one))
        if deals_one
        else deals_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deals_one": deals_one},
    }
    return res


async def post_deals(
    request: Request,
    db: Session,
    raw_data: schemas.PostDeals,
):
    customer_id: Union[int, float] = raw_data.customer_id
    title: str = raw_data.title
    stage: str = raw_data.stage
    deal_value: float = raw_data.deal_value
    currency: str = raw_data.currency
    expected_close_date_dt: str = convert_to_datetime(raw_data.expected_close_date_dt)
    quote_pdf_url: str = raw_data.quote_pdf_url
    margin_pct: float = raw_data.margin_pct
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "stage": stage,
        "title": title,
        "currency": currency,
        "deal_value": deal_value,
        "margin_pct": margin_pct,
        "customer_id": customer_id,
        "created_at_dt": created_at_dt,
        "quote_pdf_url": quote_pdf_url,
        "updated_at_dt": updated_at_dt,
        "expected_close_date_dt": expected_close_date_dt,
    }
    new_deals = models.Deals(**record_to_be_added)
    db.add(new_deals)
    db.commit()
    db.refresh(new_deals)
    deals_inserted_record = new_deals.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deals_inserted_record": deals_inserted_record},
    }
    return res


async def put_deals_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDealsId,
):
    id: str = raw_data.id
    customer_id: Union[int, float] = raw_data.customer_id
    title: str = raw_data.title
    stage: str = raw_data.stage
    deal_value: float = raw_data.deal_value
    currency: str = raw_data.currency
    expected_close_date_dt: str = convert_to_datetime(raw_data.expected_close_date_dt)
    quote_pdf_url: str = raw_data.quote_pdf_url
    margin_pct: float = raw_data.margin_pct
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Deals)
    query = query.filter(and_(models.Deals.id == id))
    deals_edited_record = query.first()

    if deals_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "stage": stage,
            "title": title,
            "currency": currency,
            "deal_value": deal_value,
            "margin_pct": margin_pct,
            "customer_id": customer_id,
            "created_at_dt": created_at_dt,
            "quote_pdf_url": quote_pdf_url,
            "updated_at_dt": updated_at_dt,
            "expected_close_date_dt": expected_close_date_dt,
        }.items():
            setattr(deals_edited_record, key, value)

        db.commit()

        db.refresh(deals_edited_record)

        deals_edited_record = (
            deals_edited_record.to_dict()
            if hasattr(deals_edited_record, "to_dict")
            else vars(deals_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deals_edited_record": deals_edited_record},
    }
    return res


async def delete_deals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Deals)
    query = query.filter(and_(models.Deals.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        deals_deleted = record_to_delete.to_dict()
    else:
        deals_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"deals_deleted": deals_deleted},
    }
    return res


async def post_customers(
    request: Request,
    db: Session,
    raw_data: schemas.PostCustomers,
):
    company_name: str = raw_data.company_name
    contact_name: str = raw_data.contact_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    industry: str = raw_data.industry
    country: str = raw_data.country
    assigned_rep: str = raw_data.assigned_rep
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "phone": phone,
        "status": status,
        "country": country,
        "industry": industry,
        "assigned_rep": assigned_rep,
        "company_name": company_name,
        "contact_name": contact_name,
        "created_at_dt": created_at_dt,
    }
    new_customers = models.Customers(**record_to_be_added)
    db.add(new_customers)
    db.commit()
    db.refresh(new_customers)
    customers_inserted_record = new_customers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_inserted_record": customers_inserted_record},
    }
    return res


async def put_customers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCustomersId,
):
    id: str = raw_data.id
    company_name: str = raw_data.company_name
    contact_name: str = raw_data.contact_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    industry: str = raw_data.industry
    country: str = raw_data.country
    assigned_rep: str = raw_data.assigned_rep
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))
    customers_edited_record = query.first()

    if customers_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "phone": phone,
            "status": status,
            "country": country,
            "industry": industry,
            "assigned_rep": assigned_rep,
            "company_name": company_name,
            "contact_name": contact_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(customers_edited_record, key, value)

        db.commit()

        db.refresh(customers_edited_record)

        customers_edited_record = (
            customers_edited_record.to_dict()
            if hasattr(customers_edited_record, "to_dict")
            else vars(customers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_edited_record": customers_edited_record},
    }
    return res


async def delete_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        customers_deleted = record_to_delete.to_dict()
    else:
        customers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_deleted": customers_deleted},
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


async def delete_suppliers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        suppliers_deleted = record_to_delete.to_dict()
    else:
        suppliers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_deleted": suppliers_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyc2NodWdoMjNAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiMGZiM2FmYjNmYTQ5NDBiYWJiM2ZmMmYzYjEzMTNhMzMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiUnVwaW5kZXIgU2luZ2hDaHVnaCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzMzOTc2NCwgImV4cGlyeV90aW1lIjogMTc4MzMzOTc2NH2yBlrbOOulg3Lqth2_4HwjL1xhcgTQ4IH69wXcW7z9WU6qb-UmLAvB7xiVjW6vrSf3JcgszoC3O9rUcPZZOwEJ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_86f426839ed94d8697ff83f347659c09",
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
            """FQVRS46hzDFbYyjAVwJwFHcx2YknevOhsN5bnw3NZhE=""",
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
