from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Customers(BaseModel):
    company_name: str
    contact_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    industry: Optional[str]=None
    country: Optional[str]=None
    assigned_rep: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCustomers(BaseModel):
    company_name: str
    contact_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    industry: Optional[str]=None
    country: Optional[str]=None
    assigned_rep: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DealLineItems(BaseModel):
    deal_id: Optional[Union[int, float]]=None
    price_list_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    margin_pct: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadDealLineItems(BaseModel):
    deal_id: Optional[Union[int, float]]=None
    price_list_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    margin_pct: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Deals(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    title: str
    stage: Optional[str]=None
    deal_value: Optional[float]=None
    currency: Optional[str]=None
    expected_close_date_dt: Optional[Any]=None
    quote_pdf_url: Optional[str]=None
    margin_pct: Optional[float]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDeals(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    title: str
    stage: Optional[str]=None
    deal_value: Optional[float]=None
    currency: Optional[str]=None
    expected_close_date_dt: Optional[Any]=None
    quote_pdf_url: Optional[str]=None
    margin_pct: Optional[float]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PriceLists(BaseModel):
    supplier_id: Optional[Union[int, float]]=None
    lane_origin: Optional[str]=None
    lane_destination: Optional[str]=None
    service_type: Optional[str]=None
    base_rate: Optional[float]=None
    currency: Optional[str]=None
    fuel_surcharge_pct: Optional[float]=None
    valid_from_dt: Optional[Any]=None
    valid_to_dt: Optional[Any]=None
    version: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPriceLists(BaseModel):
    supplier_id: Optional[Union[int, float]]=None
    lane_origin: Optional[str]=None
    lane_destination: Optional[str]=None
    service_type: Optional[str]=None
    base_rate: Optional[float]=None
    currency: Optional[str]=None
    fuel_surcharge_pct: Optional[float]=None
    valid_from_dt: Optional[Any]=None
    valid_to_dt: Optional[Any]=None
    version: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Suppliers(BaseModel):
    name: str
    contact_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    country: Optional[str]=None
    region: Optional[str]=None
    service_type: Optional[str]=None
    status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSuppliers(BaseModel):
    name: str
    contact_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    country: Optional[str]=None
    region: Optional[str]=None
    service_type: Optional[str]=None
    status: Optional[str]=None
    notes: Optional[str]=None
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




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDealLineItems(BaseModel):
    deal_id: Optional[int]=None
    price_list_id: Optional[int]=None
    quantity: Optional[int]=None
    margin_pct: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDealLineItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    deal_id: Optional[int]=None
    price_list_id: Optional[int]=None
    quantity: Optional[int]=None
    margin_pct: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPriceLists(BaseModel):
    supplier_id: Optional[int]=None
    lane_origin: Optional[str]=None
    lane_destination: Optional[str]=None
    service_type: Optional[str]=None
    base_rate: Optional[Any]=None
    currency: Optional[str]=None
    fuel_surcharge_pct: Optional[Any]=None
    valid_from_dt: Optional[str]=None
    valid_to_dt: Optional[str]=None
    version: Optional[int]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPriceListsId(BaseModel):
    id: str = Field(..., max_length=100)
    supplier_id: Optional[int]=None
    lane_origin: Optional[str]=None
    lane_destination: Optional[str]=None
    service_type: Optional[str]=None
    base_rate: Optional[Any]=None
    currency: Optional[str]=None
    fuel_surcharge_pct: Optional[Any]=None
    valid_from_dt: Optional[str]=None
    valid_to_dt: Optional[str]=None
    version: Optional[int]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSuppliers(BaseModel):
    name: str = Field(..., max_length=255)
    contact_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    country: Optional[str]=None
    region: Optional[str]=None
    service_type: Optional[str]=None
    status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSuppliersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    contact_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    country: Optional[str]=None
    region: Optional[str]=None
    service_type: Optional[str]=None
    status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDeals(BaseModel):
    customer_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    stage: Optional[str]=None
    deal_value: Optional[Any]=None
    currency: Optional[str]=None
    expected_close_date_dt: Optional[str]=None
    quote_pdf_url: Optional[str]=None
    margin_pct: Optional[Any]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDealsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    stage: Optional[str]=None
    deal_value: Optional[Any]=None
    currency: Optional[str]=None
    expected_close_date_dt: Optional[str]=None
    quote_pdf_url: Optional[str]=None
    margin_pct: Optional[Any]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCustomers(BaseModel):
    company_name: str = Field(..., max_length=255)
    contact_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    industry: Optional[str]=None
    country: Optional[str]=None
    assigned_rep: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCustomersId(BaseModel):
    id: str = Field(..., max_length=100)
    company_name: str = Field(..., max_length=255)
    contact_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    industry: Optional[str]=None
    country: Optional[str]=None
    assigned_rep: Optional[str]=None
    status: Optional[str]=None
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



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCustomersIdQueryParams(BaseModel):
    """Query parameter validation for get_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDealLineItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_deal_line_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDealLineItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_deal_line_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPriceListsIdQueryParams(BaseModel):
    """Query parameter validation for get_price_lists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePriceListsIdQueryParams(BaseModel):
    """Query parameter validation for delete_price_lists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSuppliersIdQueryParams(BaseModel):
    """Query parameter validation for get_suppliers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDealsIdQueryParams(BaseModel):
    """Query parameter validation for get_deals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDealsIdQueryParams(BaseModel):
    """Query parameter validation for delete_deals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCustomersIdQueryParams(BaseModel):
    """Query parameter validation for delete_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSuppliersIdQueryParams(BaseModel):
    """Query parameter validation for delete_suppliers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
