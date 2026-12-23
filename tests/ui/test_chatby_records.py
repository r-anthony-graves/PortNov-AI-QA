"""Collect the BDD scenarios for ChatBy contacts, dialog export and local times."""

from pytest_bdd import scenarios

from bdd.steps.chatby_portal_steps import *  # noqa: F401,F403
from bdd.steps.chatby_template_steps import *  # noqa: F401,F403
from bdd.steps.chatby_plan_steps import *  # noqa: F401,F403
from bdd.steps.chatby_session_steps import *  # noqa: F401,F403
from bdd.steps.chatby_record_steps import *  # noqa: F401,F403


scenarios("bdd/features/chatby_records.feature")
