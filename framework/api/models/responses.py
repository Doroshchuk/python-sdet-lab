from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BaseApiModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="ignore")


class BaseResponse(BaseApiModel):
    response_code: int = Field(alias="responseCode")


class MessageResponse(BaseResponse):
    message: str


class UserTypeEnum(StrEnum):
    WOMEN = "Women"
    MEN = "Men"
    KIDS = "Kids"


class UserType(BaseApiModel):
    user_type: UserTypeEnum = Field(alias="usertype")


class ProductCategory(BaseApiModel):
    user_type: UserType = Field(alias="usertype")
    category: str


class Product(BaseApiModel):
    id: int = Field(gt=0)
    name: str
    price: str
    brand: str
    category: ProductCategory


class ProductsResponse(BaseResponse):
    products: list[Product]


class ProductsReadinessResponse(BaseResponse):
    products: list[Any]


class UserDetails(BaseApiModel):
    name: str
    email: str
    title: str
    birth_day: str
    birth_month: str
    birth_year: str
    first_name: str
    last_name: str
    company: str
    address1: str
    address2: str
    country: str
    state: str
    city: str
    zipcode: str


class UserResponse(UserDetails):
    id: int = Field(gt=0)


class UserAccountResponse(BaseResponse):
    user: UserResponse
