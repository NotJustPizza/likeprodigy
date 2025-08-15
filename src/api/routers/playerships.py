from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi_pagination import Page
from tortoise.expressions import Q
from tortoise.functions import Count

from ..db.models.playership import Playership
from ..pydantic import PlayershipCreatePydantic as CreatePydantic
from ..pydantic import PlayershipOutPydantic as OutPydantic
from ..pydantic import PlayershipUpdatePydantic as UpdatePydantic
from ..resolvers import APIResolver
from ..dependencies import Auth

scope = "playerships"
router = APIRouter(prefix="/playerships", tags=[scope])
resolver = APIResolver(Playership, OutPydantic)


@router.get("/", response_model=Page[OutPydantic])
async def get(auth: Auth = Depends(Auth(scope=f"{scope}:read"))):
    return await resolver.get(
        auth.user_query,
        filter_subquery=Q(
            user_id=auth.token.sub,
            game__user_id=auth.token.sub,
            join_type="OR",
        ),
    )


@router.get("/{uuid}", response_model=OutPydantic)
async def retrieve(uuid: UUID, auth: Auth = Depends(Auth(scope=f"{scope}:read"))):
    return await resolver.retrieve(
        uuid,
        auth.user_query,
        model_perm_subqueries=[
            Count("uuid", _filter=Q(pk=uuid, user_id=auth.token.sub)),
            Count(
                "game__playerships",
                _filter=Q(
                    game__playerships__user_id=auth.token.sub,
                ),
            ),
        ],
    )


@router.post("/", response_model=OutPydantic, status_code=201)
async def create(
    data: CreatePydantic,
    auth: Auth = Depends(Auth(scope=f"{scope}:write")),
):
    return await resolver.create(
        data,
        auth.user_query,
        model_perm_subqueries=[
            Count(
                "game__playerships",
                _filter=Q(
                    game__playerships__is_host=True,
                    game__playerships__user_id=auth.token.sub,
                ),
            )
        ],
    )


@router.post("/{uuid}", response_model=OutPydantic)
async def update(
    uuid: UUID,
    data: UpdatePydantic,
    auth: Auth = Depends(Auth(scope=f"{scope}:write")),
):
    return await resolver.update(
        uuid,
        data,
        auth.user_query,
        model_perm_subqueries=[
            Count("uuid", _filter=Q(pk=uuid, user_id=auth.token.sub))
        ],
    )


@router.delete("/{uuid}", status_code=204)
async def delete(
    uuid: UUID,
    auth: Auth = Depends(Auth(scope=f"{scope}:write")),
):
    return await resolver.delete(
        uuid,
        auth.user_query,
        model_perm_subqueries=[
            Count("uuid", _filter=Q(pk=uuid, user_id=auth.token.sub)),
            Count(
                "game__playerships",
                _filter=Q(
                    game__playerships__is_host=True,
                    game__playerships__user_id=auth.token.sub,
                ),
            ),
        ],
    )
