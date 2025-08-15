from typing import List

from pytest import fixture

from src.api.enums import Rank, Suit
from src.api.models import Card, Game, Playership, User

from .utils import populate_objects


@fixture(scope="function", name="users", autouse=True)
async def populate_users(auth_user: User) -> List[User]:
    users = [auth_user]
    users += await populate_objects(
        [
            {"email": "john@example.com"},
            {"email": "chad@example.com"},
            {"email": "sarah@example.com"},
            {"email": "mike@example.com"},
            {"email": "dane@example.com"},
        ],
        User,
    )
    return users


@fixture(scope="function", name="games", autouse=True)
async def populate_games() -> List[Game]:
    return await populate_objects(
        [{"name": "MyGame"}, {"name": "YourGame"}, {"name": "OtherGame"}], Game
    )


@fixture(scope="function", name="playerships", autouse=True)
async def populate_playerships(
    games: List[Game], users: List[User]
) -> List[Playership]:
    # We need at least 6 users to have enough to assign
    assert len(users) >= 6
    playerships = []

    # We assign every user to 2 games
    for index, user in enumerate(users):
        # user[0] -> game[0:2]
        # user[1] -> game[0:2]
        # user[2] -> game[1:3]
        # ...
        for game in games[index // 2 : index // 2 + 2]:
            playership = await Playership.create(
                user_id=user.uuid,
                game_id=game.uuid,
                is_host=index // 2,
            )
            playerships.append(playership)
    return playerships


@fixture(scope="function", name="cards", autouse=True)
async def populate_cards(games: List[Game]) -> List[Card]:
    data = []
    for game in games:
        for suit in Suit:
            for rank in Rank:
                data.append(
                    {"game_id": game.uuid, "suit": suit.value, "rank": rank.value}
                )
    return await populate_objects(data, Card)
