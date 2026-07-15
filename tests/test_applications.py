from httpx import AsyncClient


async def test_create_application(auth_client: AsyncClient):
    response = await auth_client.post(
        "/applications/",
        json={
            "company_name": "Nubank",
            "role_title": "Estagiário Backend",
            "job_url": "https://exemplo.com/vaga",
            "notes": "Teste automatizado",
            "applied_at": "2026-07-10",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["company_name"] == "Nubank"
    assert data["status"] == "applied"  # toda candidatura nasce como "applied"


async def test_create_application_without_auth_fails(client: AsyncClient):
    """Sem token, a rota deve rejeitar — mesmo com dados válidos."""
    response = await client.post(
        "/applications/",
        json={
            "company_name": "Nubank",
            "role_title": "Estagiário Backend",
            "applied_at": "2026-07-10",
        },
    )
    assert response.status_code == 403  # HTTPBearer rejeita sem token


async def test_list_applications(auth_client: AsyncClient):
    await auth_client.post(
        "/applications/",
        json={"company_name": "iFood", "role_title": "Dev Jr", "applied_at": "2026-07-01"},
    )
    await auth_client.post(
        "/applications/",
        json={"company_name": "Nubank", "role_title": "Estagiário", "applied_at": "2026-07-05"},
    )

    response = await auth_client.get("/applications/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


async def test_filter_by_company_name(auth_client: AsyncClient):
    await auth_client.post(
        "/applications/",
        json={"company_name": "Nubank", "role_title": "Estagiário", "applied_at": "2026-07-05"},
    )
    await auth_client.post(
        "/applications/",
        json={"company_name": "iFood", "role_title": "Dev Jr", "applied_at": "2026-07-01"},
    )

    response = await auth_client.get("/applications/", params={"company_name": "nuban"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["company_name"] == "Nubank"


async def test_filter_by_status(auth_client: AsyncClient):
    create_response = await auth_client.post(
        "/applications/",
        json={"company_name": "Nubank", "role_title": "Estagiário", "applied_at": "2026-07-05"},
    )
    application_id = create_response.json()["id"]

    await auth_client.patch(f"/applications/{application_id}", json={"status": "interview"})
    await auth_client.post(
        "/applications/",
        json={"company_name": "iFood", "role_title": "Dev Jr", "applied_at": "2026-07-01"},
    )

    response = await auth_client.get("/applications/", params={"status": "interview"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["company_name"] == "Nubank"


async def test_update_application_partial(auth_client: AsyncClient):
    create_response = await auth_client.post(
        "/applications/",
        json={
            "company_name": "Nubank",
            "role_title": "Estagiário",
            "notes": "Nota original",
            "applied_at": "2026-07-05",
        },
    )
    application_id = create_response.json()["id"]

    update_response = await auth_client.patch(
        f"/applications/{application_id}", json={"status": "interview"}
    )
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["status"] == "interview"
    # Campos não enviados no PATCH devem permanecer intactos
    assert data["company_name"] == "Nubank"
    assert data["notes"] == "Nota original"


async def test_update_records_status_history(auth_client: AsyncClient):
    create_response = await auth_client.post(
        "/applications/",
        json={"company_name": "Nubank", "role_title": "Estagiário", "applied_at": "2026-07-05"},
    )
    application_id = create_response.json()["id"]

    await auth_client.patch(f"/applications/{application_id}", json={"status": "interview"})
    await auth_client.patch(f"/applications/{application_id}", json={"status": "offer"})

    stats_response = await auth_client.get("/applications/stats/summary")
    assert stats_response.status_code == 200
    # Se o histórico foi registrado corretamente, a candidatura conta
    # na taxa de conversão para "interview" (ela passou por lá a caminho da oferta)
    assert stats_response.json()["conversion_rate_to_interview"] == 100.0


async def test_delete_application(auth_client: AsyncClient):
    create_response = await auth_client.post(
        "/applications/",
        json={"company_name": "Nubank", "role_title": "Estagiário", "applied_at": "2026-07-05"},
    )
    application_id = create_response.json()["id"]

    delete_response = await auth_client.delete(f"/applications/{application_id}")
    assert delete_response.status_code == 204

    get_response = await auth_client.get(f"/applications/{application_id}")
    assert get_response.status_code == 404


async def test_get_nonexistent_application_returns_404(auth_client: AsyncClient):
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = await auth_client.get(f"/applications/{fake_id}")
    assert response.status_code == 404