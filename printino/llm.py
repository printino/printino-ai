import os

from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel

MODEL_ENV_VARS = (
    ("BEDROCK_MODEL", "bedrock_converse"),
    ("GEMINI_MODEL", "google_genai"),
)


def use_aws_keys_without_profile() -> None:
    if not os.getenv("AWS_PROFILE", "").strip():
        os.environ.pop("AWS_PROFILE", None)


def get_chat_model() -> BaseChatModel:
    for env_var, provider in MODEL_ENV_VARS:
        model = os.getenv(env_var, "").strip()
        if model:
            if provider == "bedrock_converse":
                use_aws_keys_without_profile()
            return init_chat_model(model, model_provider=provider, temperature=0, max_retries=3)

    names = " or ".join(name for name, _ in MODEL_ENV_VARS)
    raise RuntimeError(f"No model configured: set {names} (see .env.example).")
