from pytest_bdd import scenarios

from bdd.steps.api_steps import *  # noqa: F401,F403
from bdd.steps.image_ai_steps import *  # noqa: F401,F403


scenarios("bdd/features/license_plate_api.feature")
