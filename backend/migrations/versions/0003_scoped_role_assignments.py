"""Add scope constraints to direct role assignments and group memberships."""
from alembic import op
import sqlalchemy as sa

revision = "0003_scoped_assignments"
down_revision = "0002_role_groups_bundles"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "user_role_assignments",
        sa.Column("scope_json", sa.Text(), nullable=False, server_default=sa.text("'{}'")),
    )
    op.add_column(
        "user_group_memberships",
        sa.Column("scope_json", sa.Text(), nullable=False, server_default=sa.text("'{}'")),
    )


def downgrade() -> None:
    op.drop_column("user_group_memberships", "scope_json")
    op.drop_column("user_role_assignments", "scope_json")
