from httpx import AsyncClient, ASGITransport

from app.main import app


async def _create_authenticated_client(db_session, email: str) -> AsyncClient:
    """
    Cria um cliente autenticado com um e-mail específico, reaproveitando
    a mesma sessão de banco de teste (para os dois usuários coexistirem
    no mesmo teste, no mesmo banco).
    """
    async def override_get_db():
        yield db_session

    app.dependency_overrides[__import__("app.core.database", fromlist=["get_db"]).get_db] = override_get_db

    transport = ASGITransport(app=app)
    ac = AsyncClient(transport=transport, base_url="http://test")

    await ac.post(
        "/auth/register",
        json={"email": email, "password": "senha123", "full_name": "Usuário"},
    )
    login = await ac.post("/auth/login", json={"email": email, "password": "senha123"})
    token = login.json()["access_token"]
    ac.headers["Authorization"] = f"Bearer {token}"
    return ac


async def test_user_cannot_access_other_users_application(db_session):
    user_a = await _create_authenticated_client(db_session, "usuario_a@exemplo.com")
    user_b = await _create_authenticated_client(db_session, "usuario_b@exemplo.com")

    # Usuário A cria uma candidatura
    create_response = await user_a.post(
        "/applications/",
        json={"company_name": "Empresa Sigilosa", "role_title": "Cargo", "applied_at": "2026-07-01"},
    )
    application_id = create_response.json()["id"]

    # Usuário B tenta acessar a candidatura do usuário A pelo UUID exato
    get_response = await user_b.get(f"/applications/{application_id}")
    assert get_response.status_code == 404  # não 403 — a rota nem revela que existe

    # Usuário B tenta atualizar
    patch_response = await user_b.patch(
        f"/applications/{application_id}", json={"status": "interview"}
    )
    assert patch_response.status_code == 404

    # Usuário B tenta deletar
    delete_response = await user_b.delete(f"/applications/{application_id}")
    assert delete_response.status_code == 404

    # Confirma que a candidatura do usuário A continua intacta
    still_there = await user_a.get(f"/applications/{application_id}")
    assert still_there.status_code == 200


async def test_list_applications_only_shows_own_data(db_session):
    user_a = await _create_authenticated_client(db_session, "lista_a@exemplo.com")
    user_b = await _create_authenticated_client(db_session, "lista_b@exemplo.com")

    await user_a.post(
        "/applications/",
        json={"company_name": "Empresa A", "role_title": "Cargo", "applied_at": "2026-07-01"},
    )
    await user_b.post(
        "/applications/",
        json={"company_name": "Empresa B", "role_title": "Cargo", "applied_at": "2026-07-01"},
    )

    response_a = await user_a.get("/applications/")
    data_a = response_a.json()
    assert len(data_a) == 1
    assert data_a[0]["company_name"] == "Empresa A"

    response_b = await user_b.get("/applications/")
    data_b = response_b.json()
    assert len(data_b) == 1
    assert data_b[0]["company_name"] == "Empresa B"