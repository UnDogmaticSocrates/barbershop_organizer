
"""Configuración del motor de base de datos SQLite."""

import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL


def get_database_path() -> Path:
    """
    Obtiene la ruta de almacenamiento de la base de datos.

    Utiliza LOCALAPPDATA para mantener los datos separados
    de la carpeta donde se instala el programa.
    """

    local_app_data = os.environ.get("LOCALAPPDATA")

    if not local_app_data:
        raise RuntimeError(
            "No se encontró la variable de entorno LOCALAPPDATA."
        )

    database_directory = (
        Path(local_app_data)
        / "AdministradorBarberia"
        / "database"
    )

    database_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    return database_directory / "barberia.db"


# Ruta física de la base de datos.
DATABASE_PATH = get_database_path()


# URL de conexión SQLite.
DATABASE_URL = URL.create(
    drivername="sqlite",
    database=str(DATABASE_PATH)
)


# Creación del motor SQLAlchemy.
engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={
        "timeout": 5
    }
)


@event.listens_for(engine, "first_connect")
def configure_database_mode(
    dbapi_connection,
    connection_record
):
    """
    Configura WAL una sola vez al establecer
    la primera conexión del motor.
    """

    cursor = dbapi_connection.cursor()

    cursor.execute("PRAGMA journal_mode=WAL")
    journal_mode = cursor.fetchone()[0]

    cursor.close()

    if journal_mode.lower() != "wal":
        raise RuntimeError(
            f"No fue posible activar WAL. Modo actual: {journal_mode}"
        )


@event.listens_for(engine, "connect")
def configure_connection(
    dbapi_connection,
    connection_record
):
    """
    Configura las opciones de seguridad y concurrencia
    en cada conexión SQLite.
    """

    cursor = dbapi_connection.cursor()

    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA synchronous=FULL")
    cursor.execute("PRAGMA busy_timeout=5000")

    cursor.close()
