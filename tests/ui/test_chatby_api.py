from pytest_bdd import scenarios

from bdd.steps.api_steps import *  # noqa: F401,F403
from bdd.steps.chatby_api_steps import *  # noqa: F401,F403


scenarios("bdd/features/chatby_api.feature")
