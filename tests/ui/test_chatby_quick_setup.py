"""Collect the BDD scenarios for ChatBy Quick Setup."""

from pytest_bdd import scenarios

from bdd.steps.chatby_portal_steps import *  # noqa: F401,F403
from bdd.steps.chatby_quick_setup_steps import *  # noqa: F401,F403
from bdd.steps.chatby_template_steps import *  # noqa: F401,F403


scenarios("bdd/features/chatby_quick_setup.feature")
