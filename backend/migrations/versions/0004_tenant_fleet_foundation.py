"""Create tenant, organisation, fleet and configuration foundations."""

from alembic import op
import sqlalchemy as sa

revision = "0004_tenant_fleet_foundation"
down_revision = "0003_scoped_assignments"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tenants",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(80), nullable=False, unique=True),
        sa.Column("legal_name", sa.String(240), nullable=False),
        sa.Column("display_name", sa.String(160), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="active"),
        sa.Column("default_locale", sa.String(16), nullable=False, server_default="en"),
        sa.Column("timezone_name", sa.String(64), nullable=False, server_default="UTC"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_tenants_slug", "tenants", ["slug"])

    op.create_table(
        "tenant_memberships",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user_accounts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="active"),
        sa.Column("joined_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("tenant_id", "user_id", name="uq_tenant_membership_user"),
    )
    op.create_index("ix_tenant_memberships_tenant_id", "tenant_memberships", ["tenant_id"])
    op.create_index("ix_tenant_memberships_user_id", "tenant_memberships", ["user_id"])

    op.create_table(
        "organization_units",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("parent_id", sa.Integer(), sa.ForeignKey("organization_units.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("code", sa.String(80), nullable=False),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("unit_type", sa.String(40), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("tenant_id", "code", name="uq_org_unit_tenant_code"),
    )
    op.create_index("ix_organization_units_tenant_id", "organization_units", ["tenant_id"])
    op.create_index("ix_organization_units_parent_id", "organization_units", ["parent_id"])

    op.create_table(
        "stations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("organization_unit_id", sa.Integer(), sa.ForeignKey("organization_units.id", ondelete="SET NULL"), nullable=True),
        sa.Column("code", sa.String(16), nullable=False),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("airport_icao", sa.String(4), nullable=True),
        sa.Column("airport_iata", sa.String(3), nullable=True),
        sa.Column("timezone_name", sa.String(64), nullable=False, server_default="UTC"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("tenant_id", "code", name="uq_station_tenant_code"),
    )
    op.create_index("ix_stations_tenant_id", "stations", ["tenant_id"])
    op.create_index("ix_stations_organization_unit_id", "stations", ["organization_unit_id"])

    op.create_table(
        "aircraft_types",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("manufacturer", sa.String(100), nullable=False),
        sa.Column("type_code", sa.String(40), nullable=False),
        sa.Column("display_name", sa.String(160), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("tenant_id", "type_code", name="uq_aircraft_type_tenant_code"),
    )
    op.create_index("ix_aircraft_types_tenant_id", "aircraft_types", ["tenant_id"])

    op.create_table(
        "aircraft",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("aircraft_type_id", sa.Integer(), sa.ForeignKey("aircraft_types.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("home_station_id", sa.Integer(), sa.ForeignKey("stations.id", ondelete="SET NULL"), nullable=True),
        sa.Column("msn", sa.String(32), nullable=False),
        sa.Column("fleet_code", sa.String(40), nullable=False),
        sa.Column("registration", sa.String(16), nullable=True),
        sa.Column("status", sa.String(24), nullable=False, server_default="active"),
        sa.UniqueConstraint("tenant_id", "msn", name="uq_aircraft_tenant_msn"),
        sa.UniqueConstraint("tenant_id", "fleet_code", name="uq_aircraft_tenant_fleet_code"),
    )
    op.create_index("ix_aircraft_tenant_id", "aircraft", ["tenant_id"])
    op.create_index("ix_aircraft_aircraft_type_id", "aircraft", ["aircraft_type_id"])
    op.create_index("ix_aircraft_home_station_id", "aircraft", ["home_station_id"])
    op.create_index("ix_aircraft_registration", "aircraft", ["registration"])

    op.create_table(
        "aircraft_configurations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("aircraft_id", sa.Integer(), sa.ForeignKey("aircraft.id", ondelete="CASCADE"), nullable=False),
        sa.Column("revision", sa.String(40), nullable=False),
        sa.Column("configuration_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("effective_from", sa.DateTime(timezone=True), nullable=True),
        sa.Column("effective_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(24), nullable=False, server_default="draft"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("aircraft_id", "revision", name="uq_aircraft_configuration_revision"),
    )
    op.create_index("ix_aircraft_configurations_aircraft_id", "aircraft_configurations", ["aircraft_id"])

    op.create_table(
        "compliance_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("profile_code", sa.String(80), nullable=False),
        sa.Column("jurisdiction_code", sa.String(16), nullable=False),
        sa.Column("authority_name", sa.String(120), nullable=False),
        sa.Column("framework_code", sa.String(80), nullable=False),
        sa.Column("version", sa.String(40), nullable=False),
        sa.Column("rules_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("tenant_id", "profile_code", name="uq_compliance_profile_tenant_code"),
    )
    op.create_index("ix_compliance_profiles_tenant_id", "compliance_profiles", ["tenant_id"])

    op.create_table(
        "integration_connections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("connection_code", sa.String(80), nullable=False),
        sa.Column("display_name", sa.String(160), nullable=False),
        sa.Column("adapter_key", sa.String(100), nullable=False),
        sa.Column("endpoint_url", sa.String(500), nullable=True),
        sa.Column("secret_reference", sa.String(500), nullable=True),
        sa.Column("settings_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.UniqueConstraint("tenant_id", "connection_code", name="uq_integration_tenant_code"),
    )
    op.create_index("ix_integration_connections_tenant_id", "integration_connections", ["tenant_id"])


def downgrade() -> None:
    op.drop_table("integration_connections")
    op.drop_table("compliance_profiles")
    op.drop_table("aircraft_configurations")
    op.drop_table("aircraft")
    op.drop_table("aircraft_types")
    op.drop_table("stations")
    op.drop_table("organization_units")
    op.drop_table("tenant_memberships")
    op.drop_table("tenants")
