
from app.db.session import SessionLocal
from app.repositories.client_repo import get_by_client_id
from app.security.validation import is_redirect_uri_registered


def main():
    db = SessionLocal()

    try:
        client = get_by_client_id(db, "demo-client")

        assert client is not None, "Demo client not found"

        # Test 1: Exact registered URI
        result1 = is_redirect_uri_registered(
            client,
            "http://localhost:3000/callback"
        )
        print("Exact URI:", result1)

        # Test 2: Added attacker path
        result2 = is_redirect_uri_registered(
            client,
            "http://localhost:3000/callback/attacker"
        )
        print("Attacker URI:", result2)

        # Test 3: Different port
        result3 = is_redirect_uri_registered(
            client,
            "http://localhost:4000/callback"
        )
        print("Different port:", result3)

        # Test 4: None
        result4 = is_redirect_uri_registered(client, None)
        print("None URI:", result4)

        assert result1 is True
        assert result2 is False
        assert result3 is False
        assert result4 is False

        print("\nAll validation tests passed!")

    finally:
        db.close()


if __name__ == "__main__":
    main()
