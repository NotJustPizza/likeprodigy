from typing import List

from pytest import mark

from src.api.models import User

from ..asserts import (
    assert_object_matches_json,
    assert_object_was_deleted,
    assert_objects_matches_jsons,
)
from ..utils import ApiTestClient

pytestmark = mark.anyio
scope = "users"


@mark.parametrize(
    "auth_client", [{"scope": "global"}, {"scope": f"{scope}:read"}], indirect=True
)
@mark.parametrize(
    "auth_context, expected_total",
    [[{"admin": True}, 6], [{"admin": False}, 1]],
    indirect=["auth_context"],
)
async def test_get(auth_client: ApiTestClient, users: List[User], expected_total: int):
    items = auth_client.api_get("/users", expected_total)
    await assert_objects_matches_jsons(users, items)


@mark.parametrize(
    "auth_client", [{"scope": "global"}, {"scope": f"{scope}:read"}], indirect=True
)
async def test_retrieve(auth_client: ApiTestClient, auth_user: User):
    item = auth_client.api_retrieve("/users", auth_user.uuid)
    await assert_object_matches_json(auth_user, item)


@mark.parametrize(
    "auth_client", [{"scope": "global"}, {"scope": f"{scope}:write"}], indirect=True
)
@mark.parametrize("auth_context", [{"admin": True}], indirect=True)
async def test_create(auth_client: ApiTestClient):
    data = {"email": "seba@foolsgame.com", "password": "abcd1234"}
    item = auth_client.api_create("/users", data)
    user = await User.get(email=data["email"])
    await assert_object_matches_json(user, item)
    # Check if password was replaced by hash in database
    assert user.password.startswith("$argon2id$v=19$m=65536,t=3,p=4$")


@mark.parametrize(
    "auth_client", [{"scope": "global"}, {"scope": f"{scope}:write"}], indirect=True
)
async def test_update(auth_client: ApiTestClient, auth_user: User):
    data = {"email": "miko@foolsgame.com"}
    item = auth_client.api_update("/users", auth_user.uuid, data)
    await assert_object_matches_json(auth_user, item, refresh=True)
    await assert_object_matches_json(auth_user, data)


@mark.parametrize(
    "auth_client", [{"scope": "global"}, {"scope": f"{scope}:write"}], indirect=True
)
async def test_delete(auth_client: ApiTestClient, auth_user: User):
    auth_client.api_delete("/users", auth_user.uuid)
    await assert_object_was_deleted(auth_user)
