"""Collect the BDD scenarios that create a ChatBy chat template."""

from pytest_bdd import scenarios

from bdd.steps.chatby_portal_steps import *  # noqa: F401,F403
from bdd.steps.chatby_template_steps import *  # noqa: F401,F403
from bdd.steps.chatby_plan_steps import *  # noqa: F401,F403
from bdd.steps.chatby_session_steps import *  # noqa: F401,F403
from bdd.steps.chatby_quick_setup_steps import *  # noqa: F401,F403
# Imported last, because its edit_path fixture replaces the one for the existing template.
from bdd.steps.chatby_new_template_steps import *  # noqa: F401,F403


scenarios("bdd/features/chatby_new_template.feature")
