from .actions import router as actions_router
from .playerships import router as playerships_router
from .users import router as users_router

resource_routers = (
    playerships_router,
    users_router,
)
routers = (actions_router,) + resource_routers
