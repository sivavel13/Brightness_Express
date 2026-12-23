"""Database connectivity, SQLAlchemy engine/session management, and schema initialization."""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Generator, Iterator, Set, Tuple
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "storefront.db"


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


_ENGINES: Dict[str, Tuple[Engine, sessionmaker]] = {}


def get_db_path() -> Path:
    """Return the configured SQLite database file path."""
    override = os.getenv("STOREFRONT_DB_PATH")
    return Path(override) if override else DEFAULT_DB_PATH


def get_database_url() -> str:
    """Return DATABASE_URL if set (e.g. PostgreSQL), else a SQLite URL for storefront.db."""
    env_url = os.getenv("DATABASE_URL")
    if env_url:
        return env_url
    return f"sqlite:///{get_db_path().as_posix()}"


def get_engine() -> Engine:
    """Return a cached SQLAlchemy engine with SQLite foreign-key enforcement enabled."""
    url = get_database_url()
    if url not in _ENGINES:
        connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
        engine = create_engine(url, connect_args=connect_args, pool_pre_ping=True)

        if url.startswith("sqlite"):
            @event.listens_for(engine, "connect")
            def _enable_sqlite_fk(dbapi_conn, _connection_record) -> None:
                cursor = dbapi_conn.cursor()
                cursor.execute("PRAGMA foreign_keys = ON")
                cursor.close()

        session_factory = sessionmaker(
            bind=engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
        )
        _ENGINES[url] = (engine, session_factory)
    return _ENGINES[url][0]


def get_session_factory() -> sessionmaker:
    """Return the sessionmaker bound to the active engine."""
    get_engine()
    return _ENGINES[get_database_url()][1]


def dispose_engines() -> None:
    """Dispose and clear all cached SQLAlchemy engines (closes SQLite file handles)."""
    for engine, _ in _ENGINES.values():
        engine.dispose()
    _ENGINES.clear()


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a SQLAlchemy Session."""
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def sa_session() -> Iterator[Session]:
    """Provide a transactional SQLAlchemy Session context."""
    db = get_session_factory()()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection configured with Row factory and foreign keys."""
    conn = sqlite3.connect(str(get_db_path()), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    """Provide a transactional SQLite connection context for existing catalogue/seed code."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _existing_columns(conn: sqlite3.Connection, table: str) -> Set[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return {row["name"] for row in rows}


def init_db() -> None:
    """Create all storefront tables (existing + customer/order ORM models) safely."""
    url = get_database_url()
    if url.startswith("sqlite"):
        with db_session() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS slides (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    text TEXT NOT NULL,
                    cta TEXT NOT NULL,
                    to_path TEXT NOT NULL,
                    image TEXT NOT NULL,
                    full_banner INTEGER NOT NULL DEFAULT 0,
                    alt TEXT NOT NULL DEFAULT '',
                    sort_order INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS categories (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    image TEXT NOT NULL,
                    sort_order INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS products (
                    id TEXT PRIMARY KEY,
                    product_code TEXT UNIQUE,
                    name TEXT NOT NULL,
                    brand TEXT NOT NULL DEFAULT '',
                    category_id TEXT NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
                    category_path TEXT NOT NULL DEFAULT '',
                    product_type TEXT NOT NULL DEFAULT '',
                    pack_size TEXT,
                    variant TEXT,
                    fragrance TEXT,
                    flavour TEXT,
                    colour TEXT,
                    shade TEXT,
                    image TEXT NOT NULL,
                    actual_price REAL,
                    selling_price REAL,
                    price REAL NOT NULL,
                    original_price REAL,
                    rating REAL,
                    offer_active INTEGER NOT NULL DEFAULT 0,
                    featured INTEGER NOT NULL DEFAULT 0,
                    description TEXT NOT NULL,
                    features_json TEXT NOT NULL DEFAULT '[]',
                    full_description_json TEXT NOT NULL DEFAULT '[]',
                    specifications_json TEXT NOT NULL DEFAULT '[]',
                    keywords TEXT NOT NULL DEFAULT '',
                    sort_order INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS newsletter_subscribers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

            # Additive migrations for databases created prior to Excel price-list columns.
            cols = _existing_columns(conn, "products")
            if "product_code" not in cols:
                conn.execute("ALTER TABLE products ADD COLUMN product_code TEXT")
            if "actual_price" not in cols:
                conn.execute("ALTER TABLE products ADD COLUMN actual_price REAL")
            if "selling_price" not in cols:
                conn.execute("ALTER TABLE products ADD COLUMN selling_price REAL")
            conn.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_products_code ON products(product_code)"
            )

    # Import ORM models so Base.metadata knows every table before create_all.
    from . import db_models  # noqa: F401

    Base.metadata.create_all(bind=get_engine())
