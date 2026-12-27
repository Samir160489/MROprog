from getpass import getpass

from sqlalchemy import select, or_

from .audit import record_audit_event
from .database import SessionLocal
from .models import Permission, Role, RolePermission, UserAccount, UserRoleAssignment
from .security import hash_password


def main() -> None:
    username = input("Administrator username: ").strip()
    email = input("Administrator email: ").strip().lower()
    password = getpass("Password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")
    if password != confirmation:
        raise SystemExit("Passwords do not match")
    password_hash = hash_password(password)

    with SessionLocal() as db:
        existing = db.scalar(select(UserAccount).where(
            or_(UserAccount.username == username, UserAccount.email == email)
        ))
        if existing:
            raise SystemExit("Username or email already exists")

        user = UserAccount(username=username, email=email, password_hash=password_hash)
        db.add(user)
        db.flush()

        role = db.scalar(select(Role).where(Role.code == "security-administrator"))
        if role is None:
            role = Role(
                code="security-administrator",
                name="Security Administrator",
                description="Technical administration of identity and access controls only.",
            )
            db.add(role)
            db.flush()

        permission = db.scalar(select(Permission).where(Permission.code == "iam.manage"))
        if permission is None:
            permission = Permission(code="iam.manage", module="iam", resource="access-control", action="manage")
            db.add(permission)
            db.flush()

        link = db.scalar(select(RolePermission).where(
            RolePermission.role_id == role.id,
            RolePermission.permission_id == permission.id,
        ))
        if link is None:
            db.add(RolePermission(role_id=role.id, permission_id=permission.id, effect="allow", scope_json="{}"))

        db.add(UserRoleAssignment(
            user_id=user.id, role_id=role.id, assigned_by=user.id,
            reason="Initial secure bootstrap", approval_reference="BOOTSTRAP",
            is_active=True,
        ))
        record_audit_event(
            db, actor_user_id=user.id, event_type="iam.bootstrap",
            resource_type="user", resource_id=str(user.id),
            details={"role": "security-administrator"},
        )
        db.commit()
    print("Security administrator account created. No maintenance approval privileges were granted.")


if __name__ == "__main__":
    main()
