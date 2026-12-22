"""Collect the BDD scenarios for ChatBy plans and usage."""

from pytest_bdd import scenarios

from bdd.steps.chatby_portal_steps import *  # noqa: F401,F403
from bdd.steps.chatby_template_steps import *  # noqa: F401,F403
from bdd.steps.chatby_plan_steps import *  # noqa: F401,F403


scenarios("bdd/features/chatby_plans.feature")
