"""Concurrency and revocation tests, including real multi-connection PostgreSQL checks."""
import asyncio
from concurrent.futures import ThreadPoolExecutor

import pytest
from asgiref.sync import sync_to_async
from django.db import IntegrityError, connection, connections

from agos_services.apps.channels.models import MCPClient, ToolPermission
from agos_services.apps.mcp_server.middleware import (
    AuthenticationRequiredError,
    PermissionDeniedError,
    PrivilegeGate,
)


@pytest.mark.django_db(transaction=True)
@pytest.mark.asyncio
async def test_concurrent_async_privilege_gate_and_revocation():
    allowed_client = await sync_to_async(MCPClient.objects.create)(name="Concurrent Allowed")
    denied_client = await sync_to_async(MCPClient.objects.create)(name="Concurrent Denied")
    await sync_to_async(ToolPermission.objects.create)(
        client=allowed_client,
        tool_name="example.concurrent.read",
        allowed=True,
    )
    await sync_to_async(ToolPermission.objects.create)(
        client=denied_client,
        tool_name="example.concurrent.read",
        allowed=False,
    )

    async def check_allowed():
        authed = await PrivilegeGate.authenticate_token(str(allowed_client.token))
        return await PrivilegeGate.verify_tool_permission(authed, "example.concurrent.read")

    async def check_denied():
        authed = await PrivilegeGate.authenticate_token(str(denied_client.token))
        try:
            await PrivilegeGate.verify_tool_permission(authed, "example.concurrent.read")
        except PermissionDeniedError:
            return "denied"
        return "unexpected-allow"

    results = await asyncio.gather(
        *(check_allowed() for _ in range(5)),
        *(check_denied() for _ in range(5)),
    )
    assert results[:5] == [True] * 5
    assert results[5:] == ["denied"] * 5

    # Revoke active status and verify concurrent re-authentication fails closed.
    allowed_client.is_active = False
    await sync_to_async(allowed_client.save)(update_fields=["is_active"])

    async def check_revoked():
        try:
            await PrivilegeGate.authenticate_token(str(allowed_client.token))
        except AuthenticationRequiredError:
            return "revoked"
        return "unexpected-auth"

    revoked_results = await asyncio.gather(*(check_revoked() for _ in range(5)))
    assert revoked_results == ["revoked"] * 5


@pytest.mark.django_db(transaction=True)
def test_postgresql_concurrent_tool_permission_uniqueness_and_revocation():
    if connection.vendor != "postgresql":
        pytest.skip("Multi-connection concurrency test requires PostgreSQL")

    client = MCPClient.objects.create(name="PG Concurrent Client")

    def try_create_grant(_index: int) -> str:
        connections.close_all()
        try:
            ToolPermission.objects.create(
                client_id=client.pk,
                tool_name="example.pg.exclusive",
                allowed=True,
            )
            return "created"
        except IntegrityError:
            return "conflict"
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=6) as pool:
        outcomes = list(pool.map(try_create_grant, range(6)))

    assert outcomes.count("created") == 1
    assert outcomes.count("conflict") == 5
    assert ToolPermission.objects.filter(
        client=client, tool_name="example.pg.exclusive", allowed=True
    ).count() == 1

    # Revoke grant and verify concurrent multi-connection readers observe denial.
    ToolPermission.objects.filter(
        client=client, tool_name="example.pg.exclusive"
    ).update(allowed=False)

    def check_grant(_index: int) -> bool:
        connections.close_all()
        try:
            refreshed = MCPClient.objects.get(pk=client.pk)
            return refreshed.has_permission_for_tool("example.pg.exclusive")
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=6) as pool:
        read_results = list(pool.map(check_grant, range(6)))

    assert read_results == [False] * 6
