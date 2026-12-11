
from sqlalchemy.orm import Session

from app.repositories import client_repo
from app.services.client_service import register_client
from app.models.clients import ClientType


def seed_demo_client(db: Session):
    client_id = "demo-client"

    # Check whether the client already exists
    existing_client = client_repo.get_by_client_id(db, client_id)

    if existing_client:
        print("Demo client already exists. Skipping registration.")
        return

    # Register the client if it doesn't exist
    client,_ = register_client(
        db=db,
        client_name="MyTask",
        redirect_uris=["http://localhost:3000/callback"],
        client_type=ClientType.PUBLIC,
        allowed_scopes=["openid", "profile", "email"],
        allowed_grants=["authorization_code", "refresh_token"],
        client_id=client_id,
    )

    print(f"Successfully registered client: {client.client_id}")


def seed_confidential_client(db: Session):
    
    client_id = "sample-backend"

    # Check whether the client already exists
    existing_client = client_repo.get_by_client_id(db, client_id)
    
    if existing_client:
        print("Sample backend already exists. Skipping registration.")
        return

    # Register the client if it doesn't exist
    client,client_secret= register_client(
        db=db,
        client_name="Sample Backend",
        redirect_uris=["http://localhost:3000/callback"],
        client_type=ClientType.CONFIDENTIAL,
        allowed_scopes=["openid", "profile", "email"],
        allowed_grants=["authorization_code", "refresh_token"],
        client_id=client_id,
    )

    print(f"Successfully registered client: {client.client_id}")
    print(f"Client secret: {client_secret}")


def main():
    from app.db.session import SessionLocal

    db = SessionLocal()

    try:
        seed_demo_client(db)
        seed_confidential_client(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
