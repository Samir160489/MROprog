from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session

from app.database import Base
from app import models  # noqa: F401


def test_tenant_fleet_schema_is_registered() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)

    expected = {
        "tenants",
        "tenant_memberships",
        "organization_units",
        "stations",
        "aircraft_types",
        "aircraft",
        "aircraft_configurations",
        "compliance_profiles",
        "integration_connections",
    }
    assert expected.issubset(set(inspector.get_table_names()))


def test_tenant_owned_codes_are_scoped_by_tenant() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        session.add_all([
            models.Tenant(slug="airline-a", legal_name="Airline A Ltd", display_name="Airline A"),
            models.Tenant(slug="airline-b", legal_name="Airline B Ltd", display_name="Airline B"),
        ])
        session.commit()
        tenant_a, tenant_b = session.query(models.Tenant).order_by(models.Tenant.id).all()
        session.add_all([
            models.OrganizationUnit(tenant_id=tenant_a.id, code="OPS", name="Operations", unit_type="department"),
            models.OrganizationUnit(tenant_id=tenant_b.id, code="OPS", name="Operations", unit_type="department"),
        ])
        session.commit()
        assert session.query(models.OrganizationUnit).count() == 2


def test_integration_secrets_are_references_not_plaintext_fields() -> None:
    columns = {column.name for column in models.IntegrationConnection.__table__.columns}
    assert "secret_reference" in columns
    assert "secret_value" not in columns
    assert "password" not in columns
