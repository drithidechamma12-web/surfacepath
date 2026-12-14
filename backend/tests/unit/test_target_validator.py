"""Unit tests: authorized target validation."""

import pytest

from backend.app.core.exceptions import AppError
from backend.app.services.target_validator import validate_target


@pytest.mark.unit
@pytest.mark.backend
@pytest.mark.parametrize(
    "target",
    ["127.0.0.1", "192.168.1.0/24", "10.0.0.5", "172.16.0.1"],
)
def test_allows_private_targets(target: str) -> None:
    assert validate_target(target, private_only=True) == target


@pytest.mark.unit
@pytest.mark.backend
@pytest.mark.parametrize("target", ["8.8.8.8", "1.1.1.1", "8.8.8.0/24"])
def test_rejects_public_targets(target: str) -> None:
    with pytest.raises(AppError) as exc:
        validate_target(target, private_only=True)
    assert exc.value.status_code == 400


@pytest.mark.unit
@pytest.mark.backend
def test_rejects_invalid_target() -> None:
    with pytest.raises(AppError):
        validate_target("not-an-ip", private_only=True)


@pytest.mark.unit
@pytest.mark.backend
def test_rejects_oversized_range() -> None:
    with pytest.raises(AppError):
        validate_target("10.0.0.0/16", private_only=True)


@pytest.mark.unit
@pytest.mark.backend
def test_allows_public_when_policy_disabled() -> None:
    assert validate_target("8.8.8.8", private_only=False) == "8.8.8.8"
