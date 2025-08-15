from typing import List

from pytest import mark

from src.api.models import Playership, User

from ..asserts import (
    assert_object_matches_json,
    assert_object_was_deleted,
    assert_objects_matches_jsons,
)
from ..utils import ApiTestClient

pytestmark = mark.anyio
scope = "playerships"


@mark.parametrize(
    "auth_client",
    [{"scope": "global"}, {"scope": f"{scope}:read"}],
    indirect=True,
)
@mark.parametrize(
    "auth_context, expected_total",
    [[{"admin": True}, 12], [{"admin": False}, 10]],
    indirect=["auth_context"],
)
async def test_get(
    auth_client: ApiTestClient, playerships: List[Playership], expected_total: int
):
    items = auth_client.api_get("/playerships", expected_total)
    await assert_objects_matches_jsons(playerships, items)


@mark.parametrize(
    "auth_client",
    [{"scope": "global"}, {"scope": f"{scope}:read"}],
    indirect=True,
)
async def test_retrieve(auth_client: ApiTestClient, playerships: List[Playership]):
    playership = playerships[0]
    item = auth_client.api_retrieve("/playerships", playership.uuid)
    await assert_object_matches_json(playership, item)


@mark.parametrize(
    "auth_client",
    [{"scope": "global"}, {"scope": f"{scope}:write"}],
    indirect=True,
)
async def test_create(auth_client: ApiTestClient, users: List[User]):
    data = {
        "is_admin": True,
        "user_id": str(users[-1].uuid),
    }
    item = auth_client.api_create("/playerships", data)
    playership = await Playership.get(**data)
    await assert_object_matches_json(playership, item)
    await assert_object_matches_json(playership, data)


@mark.parametrize(
    "auth_client",
    [{"scope": "global"}, {"scope": f"{scope}:write"}],
    indirect=True,
)
async def test_update(auth_client: ApiTestClient, playerships: List[Playership]):
    playership = playerships[0]
    data = {
        "is_admin": False,
    }
    item = auth_client.api_update("/playerships", playership.uuid, data)
    await assert_object_matches_json(playership, item, refresh=True)
    await assert_object_matches_json(playership, data)


@mark.parametrize(
    "auth_client",
    [{"scope": "global"}, {"scope": "playerships:write"}],
    indirect=True,
)
async def test_delete(auth_client: ApiTestClient, playerships: List[Playership]):
    playership = playerships[0]
    auth_client.api_delete("/playerships", playership.uuid)
    await assert_object_was_deleted(playership)
