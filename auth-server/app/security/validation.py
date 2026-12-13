from app.models.clients import Client

def is_redirect_uri_registered(client: Client, uri: str | None) -> bool:
    if not uri:
        return False
    for registered_uri in client.redirect_uris:
        if registered_uri.redirect_uri == uri:
            return True

    return False

def parse_scope(scope:str)->list[str]:
    l=scope.split() #split() without an argument splits on any whitespace.
                #automatically ignores repeated spaces and leading/trailing whitespace.
    s=set(l)
    return list(s)

def scopes_allowed(client: Client, requested: list[str]) -> bool:
    client_set=set(client.allowed_scopes)
    requested_set=set(requested)
    return requested_set.issubset(client_set)