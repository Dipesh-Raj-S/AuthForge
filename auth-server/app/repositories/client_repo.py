from sqlalchemy.sql import select
from app.models.clients import Client
from app.models.client_redirect_uri import ClientRedirectUri
from uuid import UUID
from sqlalchemy.orm import Session

def get_by_client_id(db:Session,client_id:str):
    statement=select(Client).where(Client.client_id==client_id)
    return db.scalar(statement)

def create_client(db:Session,client_id:str,client_name:str,client_type,client_hash:str | None,allowed_scopes:list[str],allowed_grants:list[str])->Client:

    client=Client(client_id=client_id,client_name=client_name,client_type=client_type,client_secret_hash=client_hash,allowed_scopes=allowed_scopes,allowed_grants=allowed_grants,is_active=True)
    db.add(client)
    db.flush() # Send INSERT to PostgreSQL and obtain generated UUID
    return client

def add_uri(db:Session,client_id:UUID,redirect_uri:str):
    clientredircturi=ClientRedirectUri(client_id=client_id,redirect_uri=redirect_uri)
    db.add(clientredircturi)
    db.flush()
    return clientredircturi