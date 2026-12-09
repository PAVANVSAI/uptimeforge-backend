import pytest
from sqlalchemy import inspect, select
from sqlalchemy.orm import configure_mappers

import app.models 
from app.db.database import Base, SessionLocal, engine
from app.models import (
    HealthCheck,
    Incident,
    MonitoredAPI,
    Notification,
    User,
)

MODELS = [User, MonitoredAPI, HealthCheck, Incident, Notification]


def test_model_registration_and_exports():
  """Verifies app.models imports and __all__ exports all five models."""
  expected_models = {"User", "MonitoredAPI", "HealthCheck", "Incident", "Notification"}
  exported = set(app.models.__all__)
  assert expected_models.issubset(exported), f"Missing models in __all__: {expected_models - exported}"


def test_configure_mappers_and_relationships():
  """Step 2: Configure mappers and verify relationship pairings & Base sharing."""
  configure_mappers()

  for model in MODELS:
    assert model.metadata is Base.metadata, f"{model.__name__} does not share Base.metadata"
    mapper = inspect(model)
    for rel in mapper.relationships:
      target_mapper = rel.mapper
      assert rel.back_populates in target_mapper.relationships, (
          f"Missing back_populates '{rel.back_populates}' on target "
          f"model {target_mapper.class_.__name__} for {model.__name__}.{rel.key}"
      )


def test_database_schema_mapping():
  """Step 3: Inspect PostgreSQL schema 'utf' and verify alignment."""
  inspector = inspect(engine)
  db_tables = set(inspector.get_table_names(schema="utf"))

  for model in MODELS:
    table_name = model.__tablename__
    assert table_name in db_tables, f"Table 'utf.{table_name}' not found in database!"

    db_cols = {c["name"]: c for c in inspector.get_columns(table_name, schema="utf")}
    orm_cols = {c.name: c for c in model.__table__.columns}

    missing_cols = set(orm_cols.keys()) - set(db_cols.keys())
    assert not missing_cols, f"Columns missing in DB for table {table_name}: {missing_cols}"

    # Verify Primary Key & Identity constraints
    db_pk = inspector.get_pk_constraint(table_name, schema="utf")["constrained_columns"]
    orm_pk = [c.name for c in model.__table__.primary_key.columns]
    assert db_pk == orm_pk, f"Primary key mismatch on {table_name}: DB={db_pk} vs ORM={orm_pk}"

    for pk_col in orm_pk:
      assert db_cols[pk_col].get("identity") is not None, f"Column {table_name}.{pk_col} is not an IDENTITY column"


def test_live_database_queries():
  """Step 4: Execute a SELECT against each of the five models using SessionLocal."""
  with SessionLocal() as session:
    for model in MODELS:
      stmt = select(model).limit(1)
      result = session.execute(stmt).scalars().first()
      # Will be None if table is empty, or an instance if data exists — both indicate a successful query execution
      assert result is None or isinstance(result, model)