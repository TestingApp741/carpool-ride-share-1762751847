import os
import threading
from typing import Optional


class EnvironmentConfig:
    """
    Singleton class to securely load, validate, and cache environment variables.
    Ensures thread-safe access and fail-fast initialization for critical configuration.
    Sensitive keys are never logged or exposed.
    """

    _instance = None
    _lock = threading.Lock()

    # Define required environment variables and optional ones with defaults here
    _required_vars = {
        "OPENAI_API_KEY",
        "DATABASE_URL",
        "FLASK_ENV",
        "SECRET_KEY",
    }

    _optional_vars_with_defaults = {
        "LOG_LEVEL": "INFO",
        "PAYMENT_GATEWAY_URL": None,
        "NOTIFICATION_SERVICE_URL": None,
    }

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._load_and_validate()
                    cls._instance = instance
        return cls._instance

    def _load_and_validate(self):
        """
        Load environment variables, validate presence of required keys,
        and cache them securely.
        """
        self._config = {}

        # Load required environment variables
        missing_vars = []
        for var in self._required_vars:
            value = os.getenv(var)
            if value is None or value.strip() == "":
                missing_vars.append(var)
            else:
                self._config[var] = value

        if missing_vars:
            raise EnvironmentError(
                f"Missing required environment variables: {', '.join(missing_vars)}"
            )

        # Load optional environment variables with defaults
        for var, default in self._optional_vars_with_defaults.items():
            value = os.getenv(var, default)
            self._config[var] = value

        # Additional format validations can be added here
        self._validate_formats()

    def _validate_formats(self):
        """
        Validate environment variable formats and constraints.
        Raises EnvironmentError if validation fails.
        """
        # Example: Validate FLASK_ENV is one of expected values
        flask_env = self._config.get("FLASK_ENV")
        if flask_env not in {"development", "production", "testing"}:
            raise EnvironmentError(
                f"Invalid FLASK_ENV value: {flask_env}. Must be one of "
                "'development', 'production', or 'testing'."
            )

        # Example: SECRET_KEY length check
        secret_key = self._config.get("SECRET_KEY")
        if secret_key and len(secret_key) < 32:
            raise EnvironmentError(
                "SECRET_KEY must be at least 32 characters long for security reasons."
            )

        # Additional validations can be added as needed

    def get(self, key: str) -> Optional[str]:
        """
        Thread-safe retrieval of environment variable value.
        Returns None if key is not present.
        """
        return self._config.get(key)

    def get_required(self, key: str) -> str:
        """
        Retrieve a required environment variable.
        Raises KeyError if the key is missing.
        """
        value = self._config.get(key)
        if value is None:
            raise KeyError(f"Required environment variable '{key}' is missing.")
        return value

    def get_openai_api_key(self) -> str:
        """
        Securely retrieve the OpenAI API key.
        Raises EnvironmentError if missing.
        """
        key = self._config.get("OPENAI_API_KEY")
        if not key:
            raise EnvironmentError("OPENAI_API_KEY is not set in environment variables.")
        return key

    def reload(self):
        """
        Reload environment variables and re-validate.
        Useful if environment variables change during runtime.
        """
        with self._lock:
            self._load_and_validate()


# Provide a module-level singleton instance for convenience
env_config = EnvironmentConfig()