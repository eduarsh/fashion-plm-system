"""Alembic environment configuration."""
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app import db
from app.config import Config
from app.models import *  # noqa: F401, F403

# this is the Alembic Config object
config = context.config

# Interpret the config file for Python logging.
# Skip fileConfig if config file doesn't have proper sections
if config.config_file_name is not None:
    try:
        fileConfig(config.config_file_name)
    except (KeyError, Exception):
        pass  # Use default logging

# Set SQLAlchemy URL from Flask config
flask_config = Config()
config.set_main_option('sqlalchemy.url', flask_config.SQLALCHEMY_DATABASE_URI)

# add your model's MetaData object here for 'autogenerate' support
target_metadata = db.metadata

# other values from the config, defined by the needs of env.py
config.set_main_option('compare_type', 'True')


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

