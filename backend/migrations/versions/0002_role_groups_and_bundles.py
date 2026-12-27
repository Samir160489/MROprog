"""Add configurable permission bundles and nested role groups."""
from alembic import op
import sqlalchemy as sa

revision = "0002_role_groups_bundles"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("permission_bundles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(100), nullable=False, unique=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.create_index("ix_permission_bundles_code", "permission_bundles", ["code"])

    op.create_table("bundle_permissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("bundle_id", sa.Integer(), sa.ForeignKey("permission_bundles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("permission_id", sa.Integer(), sa.ForeignKey("permissions.id", ondelete="CASCADE"), nullable=False))
    op.create_index("ix_bundle_permissions_bundle_id", "bundle_permissions", ["bundle_id"])
    op.create_index("ix_bundle_permissions_permission_id", "bundle_permissions", ["permission_id"])

    op.create_table("role_bundles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("role_id", sa.Integer(), sa.ForeignKey("roles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("bundle_id", sa.Integer(), sa.ForeignKey("permission_bundles.id", ondelete="CASCADE"), nullable=False))
    op.create_index("ix_role_bundles_role_id", "role_bundles", ["role_id"])
    op.create_index("ix_role_bundles_bundle_id", "role_bundles", ["bundle_id"])

    op.create_table("role_groups",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(100), nullable=False, unique=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("parent_id", sa.Integer(), sa.ForeignKey("role_groups.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.create_index("ix_role_groups_code", "role_groups", ["code"])
    op.create_index("ix_role_groups_parent_id", "role_groups", ["parent_id"])

    op.create_table("role_group_roles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("group_id", sa.Integer(), sa.ForeignKey("role_groups.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role_id", sa.Integer(), sa.ForeignKey("roles.id", ondelete="CASCADE"), nullable=False))
    op.create_index("ix_role_group_roles_group_id", "role_group_roles", ["group_id"])
    op.create_index("ix_role_group_roles_role_id", "role_group_roles", ["role_id"])

    op.create_table("user_group_memberships",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user_accounts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("group_id", sa.Integer(), sa.ForeignKey("role_groups.id", ondelete="CASCADE"), nullable=False),
        sa.Column("valid_from", sa.DateTime(timezone=True), nullable=True),
        sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.create_index("ix_user_group_memberships_user_id", "user_group_memberships", ["user_id"])
    op.create_index("ix_user_group_memberships_group_id", "user_group_memberships", ["group_id"])


def downgrade() -> None:
    op.drop_table("user_group_memberships")
    op.drop_table("role_group_roles")
    op.drop_table("role_groups")
    op.drop_table("role_bundles")
    op.drop_table("bundle_permissions")
    op.drop_table("permission_bundles")
