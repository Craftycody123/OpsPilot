def test_tenant_cannot_access_another_tenants_incidents(client):
    # Register Organization A
    register_a=client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Acme Corporation",
            "organization_slug": "acme",
            "full_name": "Acme Admin",
            "email": "admin@acme.com",
            "password": "StrongPassword123!",
        },
    )
    assert register_a.status_code == 201
    # Register Organization B
    register_b=client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Globex Corporation",
            "organization_slug": "globex",
            "full_name": "Globex Admin",
            "email": "admin@globex.com",
            "password": "StrongPassword123!",
        },
    )
    assert register_b.status_code == 201

    # Login as Organization A
    response_a = client.post(
        "/api/v1/auth/login",
        json={
            "organization_slug": "acme",
            "email": "admin@acme.com",
            "password": "StrongPassword123!",
        },
    )

    token_a = response_a.json()["access_token"]
    assert response_a.status_code == 200
    # Login as Organization B
    response_b = client.post(
        "/api/v1/auth/login",
        json={
            "organization_slug": "globex",
            "email": "admin@globex.com",
            "password": "StrongPassword123!",
        },
    )

    token_b = response_b.json()["access_token"]
    assert response_b.status_code == 200
    # Create an incident for Organization A
    create_a=client.post(
        "/api/v1/incidents",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "title": "Acme Database Failure",
            "description": "Acme database is unavailable.",
        },
    )
    assert create_a.status_code == 201

    # Create an incident for Organization B
    create_b=client.post(
        "/api/v1/incidents",
        headers={"Authorization": f"Bearer {token_b}"},
        json={
            "title": "Globex Server Failure",
            "description": "Globex server is unavailable.",
        },
    )
    assert create_b.status_code == 201

    # Fetch incidents as Organization A
    response = client.get(
        "/api/v1/incidents",
        headers={"Authorization": f"Bearer {token_a}"},
    )

    assert response.status_code == 200

    incidents = response.json()

    assert len(incidents) == 1
    assert incidents[0]["title"] == "Acme Database Failure"

def test_get_incidents_requires_authentication(client):
    response = client.get("/api/v1/incidents")

    assert response.status_code == 401

def test_get_incidents_rejects_invalid_token(client):
    response = client.get(
        "/api/v1/incidents",
        headers={
            "Authorization": "Bearer invalid.token.value"
        },
    )

    assert response.status_code == 401