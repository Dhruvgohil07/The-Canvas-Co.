"""Exercise migrations on a disposable schema."""

from alembic import op

revision = "test_probe"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE TABLE migration_probe (id integer PRIMARY KEY)")
    if op.get_context().config.attributes.get("fail_test_revision"):
        op.execute("SELECT 1 / 0")


def downgrade() -> None:
    op.execute("DROP TABLE migration_probe")
