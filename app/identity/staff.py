"""Grant or revoke a staff permission from the operator shell."""

import argparse

import psycopg

from . import security, service


def change_permission(conn, action, email, permission):
    if action not in {"grant", "revoke"} or permission not in security.PERMISSIONS:
        raise ValueError("Choose a supported action and staff permission.")
    account = conn.execute(
        "SELECT id, email_verified_at, status FROM accounts WHERE email = %s FOR UPDATE",
        (service.normalize_email(email),),
    ).fetchone()
    if account is None:
        raise ValueError("Account not found.")
    if action == "grant":
        if account["email_verified_at"] is None or account["status"] != "active":
            raise ValueError("Staff access requires an active account with a verified email.")
        conn.execute(
            "INSERT INTO staff_permissions VALUES (%s, %s) ON CONFLICT DO NOTHING",
            (account["id"], permission),
        )
    else:
        conn.execute(
            "DELETE FROM staff_permissions WHERE account_id = %s AND permission = %s",
            (account["id"], permission),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("grant", "revoke"))
    parser.add_argument("email")
    parser.add_argument("permission", choices=security.PERMISSIONS)
    args = parser.parse_args()
    try:
        with service.connect() as conn:
            change_permission(conn, args.action, args.email, args.permission)
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    except psycopg.Error:
        parser.exit(1, "Could not update the staff permission. Check database configuration.\n")
    print("Staff permission updated.")


if __name__ == "__main__":
    main()
