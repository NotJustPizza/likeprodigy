from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi_pagination import Page
from fastapi_pagination.api import create_page, resolve_params
from fastapi_pagination.ext.tortoise import paginate

from ..db.models.user import User as User
from ..pydantic import UserCreatePydantic as CreatePydantic
from ..pydantic import UserOutPydantic as OutPydantic
from ..pydantic import UserUpdatePydantic as UpdatePydantic
from ..exceptions import PermissionException
from ..dependencies import Auth

scope = "users"
router = APIRouter(prefix="/users", tags=[scope])


@router.get("/", response_model=Page[OutPydantic])
async def get(auth: Auth = Depends(Auth(scope=f"{scope}:read"))):
    user = await auth.user_query
    if user.is_admin:
        return await paginate(User, prefetch_related=True)
    else:
        # Workaround for paginate() not supporting passing model instance
        await user.fetch_related("games")
        return create_page([user], total=1, params=resolve_params())


@router.get("/{uuid}", response_model=OutPydantic)
async def retrieve(uuid: UUID, auth: Auth = Depends(Auth(scope=f"{scope}:read"))):
    auth_user = await auth.user_query
    if auth_user.uuid == uuid:
        user = auth_user
    elif auth_user.is_admin:
        user = await User.get(pk=uuid)
    else:
        raise PermissionException()
    return await OutPydantic.from_tortoise_orm(user)


@router.post("/", response_model=OutPydantic, status_code=201)
async def create(
    data: CreatePydantic, auth: Auth = Depends(Auth(scope=f"{scope}:write"))
):
    auth_user = await auth.user_query
    if not auth_user.is_admin:
        raise PermissionException()
    user = await User.create(**data.dict(exclude_unset=True))
    return await OutPydantic.from_tortoise_orm(user)


@router.post("/{uuid}", response_model=OutPydantic)
async def update(
    uuid: UUID,
    data: UpdatePydantic,
    auth: Auth = Depends(Auth(scope=f"{scope}:write")),
):
    auth_user = await auth.user_query
    if auth_user.uuid == uuid:
        user = auth_user
    elif auth_user.is_admin:
        user = await User.get(pk=uuid)
    else:
        raise PermissionException()
    for key, value in data.dict(exclude_unset=True).items():
        setattr(user, key, value)
    await user.save()
    return await OutPydantic.from_tortoise_orm(user)


@router.delete("/{uuid}", status_code=204)
async def delete(
    uuid: UUID,
    auth: Auth = Depends(Auth(scope=f"{scope}:write")),
):
    auth_user = await auth.user_query.only("uuid", "is_admin")
    if auth_user.uuid == uuid:
        user = auth_user
    elif auth_user.is_admin:
        user = User.get(pk=uuid).only("uuid")
    else:
        raise PermissionException()
    await user.delete()
