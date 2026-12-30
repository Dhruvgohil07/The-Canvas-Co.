"""Create account, session, permission, and throttle records."""

from alembic import op

revision = "0001_identity"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE accounts (
            id uuid PRIMARY KEY,
            email text NOT NULL UNIQUE CHECK (email = lower(btrim(email))),
            password_hash text NOT NULL,
            mobile text UNIQUE,
            email_verified_at timestamptz,
            mobile_verified_at timestamptz,
            status text NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'disabled')),
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE sessions (
            id uuid PRIMARY KEY,
            account_id uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
            token_digest bytea NOT NULL UNIQUE,
            expires_at timestamptz NOT NULL,
            revoked_at timestamptz
        )
    """)
    op.execute("CREATE INDEX sessions_expires_at_idx ON sessions (expires_at)")
    op.execute("""
        CREATE TABLE staff_permissions (
            account_id uuid NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
            permission text NOT NULL CHECK (
                permission IN ('seller_review', 'shipping_fees', 'fulfillment', 'support', 'refunds')
            ),
            PRIMARY KEY (account_id, permission)
        )
    """)
    op.execute("""
        CREATE TABLE identity_throttles (
            bucket text NOT NULL,
            window_start bigint NOT NULL,
            attempts integer NOT NULL CHECK (attempts > 0),
            PRIMARY KEY (window_start, bucket)
        )
    """)


def downgrade():
    op.execute("DROP TABLE identity_throttles, staff_permissions, sessions, accounts")
