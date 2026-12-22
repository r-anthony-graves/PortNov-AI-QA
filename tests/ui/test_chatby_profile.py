"""Collect the BDD scenarios for the ChatBy profile."""

from pytest_bdd import scenarios

from bdd.steps.chatby_portal_steps import *  # noqa: F401,F403


scenarios("bdd/features/chatby_profile.feature")
