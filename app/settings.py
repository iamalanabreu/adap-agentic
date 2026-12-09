"""
App Settings
============

Shared runtime objects for the platform.
"""

from os import getenv

from agno.db.base import BaseDb
from agno.learn import LearningMachine, LearningMode, UserMemoryConfig, UserProfileConfig
from agno.models.base import Model
from agno.models.openai import OpenAIResponses
from agno.models.utils import get_model


def default_model() -> OpenAIResponses:
    """Fresh model instance per agent — avoids shared-state footguns."""
    return OpenAIResponses(id="gpt-6.1-sol")


def manager_model() -> OpenAIResponses:
    """Model for OS Manager and Company Product Manager."""
    return OpenAIResponses(id="gpt-6.1-sol")


def adap_model() -> Model:
    """ADAP's model: ADAP_MODEL as "<provider>:<model id>" (e.g. "anthropic:claude-sonnet-5-5"), else the default.

    OpenAI-compatible gateways: "openai-chat:<model id>" with OPENAI_BASE_URL and OPENAI_API_KEY.
    """
    spec = getenv("ADAP_MODEL")
    return (get_model(spec) if spec else None) or default_model()


def create_learning(db: BaseDb) -> LearningMachine:
    """AgentOS's shared learning: each requester's profile and memories, written by the agent itself.

    Built here, apart from the registry, so tests can run it on an in-memory database.
    """
    return LearningMachine(
        db=db,
        name="shared-learning",
        user_profile=UserProfileConfig(mode=LearningMode.AGENTIC),
        user_memory=UserMemoryConfig(mode=LearningMode.AGENTIC),
    )
