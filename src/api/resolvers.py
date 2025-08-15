from typing import Dict, List, Type
from uuid import UUID

from fastapi_pagination.bases import AbstractPage
from fastapi_pagination.ext.tortoise import paginate
from tortoise.contrib.pydantic import PydanticModel as PydanticBaseModel
from tortoise.expressions import Q
from tortoise.functions import Count
from tortoise.models import Model as TortoiseBaseModel
from tortoise.queryset import QuerySetSingle

from .db.models import User
from .auth import check_user_perms


class APIResolver:
    """This class handles fetching and parsing models from orm"""

    TortoiseModel: Type[TortoiseBaseModel]
    PydanticOutModel: Type[PydanticBaseModel]

    def __init__(
        self,
        tortoise_model: Type[TortoiseBaseModel],
        pydantic_out_model: Type[PydanticBaseModel],
    ):
        self.TortoiseModel = tortoise_model
        self.PydanticOutModel = pydantic_out_model

    async def get(
        self, user_query: QuerySetSingle[User], filter_subquery: Q
    ) -> AbstractPage:
        user = await user_query.only("is_admin")
        if user.is_admin:
            query = self.TortoiseModel.all()
        else:
            query = self.TortoiseModel.filter(filter_subquery)
        return await paginate(query, prefetch_related=True)

    async def retrieve(
        self,
        uuid: UUID,
        user_query: QuerySetSingle[User],
        model_perm_subqueries: List[Count],
    ) -> PydanticBaseModel:
        await check_user_perms(user_query, model_perm_subqueries)
        instance = await self.TortoiseModel.get(pk=uuid)
        return await self.PydanticOutModel.from_tortoise_orm(instance)

    async def create(
        self,
        data: PydanticBaseModel,
        user_query: QuerySetSingle[User],
        model_perm_subqueries: List[Count],
    ) -> PydanticBaseModel:
        await check_user_perms(user_query, model_perm_subqueries)
        instance = await self.TortoiseModel.create(**data.dict(exclude_unset=True))
        return await self.PydanticOutModel.from_tortoise_orm(instance)

    async def update(
        self,
        uuid: UUID,
        data: PydanticBaseModel,
        user_query: QuerySetSingle[User],
        model_perm_subqueries: List[Count],
        field_perm_subqueries: Dict[str, Count] | None = None,
    ) -> PydanticBaseModel:
        data = data.dict(exclude_unset=True)
        await check_user_perms(user_query, model_perm_subqueries, field_perm_subqueries)
        instance = await self.TortoiseModel.get(pk=uuid)
        for field, value in data.items():
            setattr(instance, field, value)
        await instance.save()
        return await self.PydanticOutModel.from_tortoise_orm(instance)

    async def delete(
        self,
        uuid: UUID,
        user_query: QuerySetSingle[User],
        model_perm_subqueries: List[Count],
    ) -> None:
        await check_user_perms(user_query, model_perm_subqueries)
        instance = await self.TortoiseModel.get(pk=uuid).only("uuid")
        await instance.delete()
