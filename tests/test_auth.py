import pytest
from httpx import AsyncClient


async def test_register_success(client: AsyncClient):
    response = await client.post(
        "/auth/register",
        json={
            "email": "teste@exemplo.com",
            "password": "senha123",
            "full_name": "Usuário Teste",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "teste@exemplo.com"
    assert data["full_name"] == "Usuário Teste"
    # Ponto de segurança: a senha (hash) NUNCA deve vazar na resposta
    assert "hashed_password" not in data
    assert "password" not in data


async def test_register_duplicate_email_fails(client: AsyncClient):
    payload = {
        "email": "duplicado@exemplo.com",
        "password": "senha123",
        "full_name": "Primeiro",
    }
    # Primeiro registro deve funcionar
    first = await client.post("/auth/register", json=payload)
    assert first.status_code == 201

    # Segundo registro com o mesmo e-mail deve ser rejeitado
    second = await client.post("/auth/register", json=payload)
    assert second.status_code == 400


async def test_login_success(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={"email": "login@exemplo.com", "password": "senha123", "full_name": "Login Teste"},
    )

    response = await client.post(
        "/auth/login",
        json={"email": "login@exemplo.com", "password": "senha123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


async def test_login_wrong_password_fails(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={"email": "senhaerrada@exemplo.com", "password": "senhacerta", "full_name": "Teste"},
    )

    response = await client.post(
        "/auth/login",
        json={"email": "senhaerrada@exemplo.com", "password": "senhaerrada"},
    )
    assert response.status_code == 401


async def test_login_nonexistent_user_fails(client: AsyncClient):
    response = await client.post(
        "/auth/login",
        json={"email": "naoexiste@exemplo.com", "password": "qualquer"},
    )
    assert response.status_code == 401