"""Collect the BDD scenarios for ChatBy calendars."""

from pytest_bdd import scenarios

from bdd.steps.chatby_portal_steps import *  # noqa: F401,F403
from bdd.steps.chatby_calendar_steps import *  # noqa: F401,F403
from bdd.steps.chatby_template_steps import *  # noqa: F401,F403
from bdd.steps.chatby_template_calendar_steps import *  # noqa: F401,F403


scenarios("bdd/features/chatby_calendars.feature")
