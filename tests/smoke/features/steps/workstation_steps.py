"""Steps for the Ubuntu/Workstation desktop-contract smoke scenarios."""
from __future__ import annotations

import shlex

from behave import step
from tests.shared.image_family import image_under_test, is_workstation_image
from tests.shared.workstation_expectations import (
    DESKTOP_HOME,
    DESKTOP_USER,
    EXPECTED_APT_PACKAGES,
    EXPECTED_DCONF,
    FLATHUB_REMOTE,
    SNAP_MARKER,
    SNAP_STATE,
)
from tests.smoke.features.steps.system_health_steps import _run_host, _skip_scenario


def _workstation_only(context) -> bool:
    """Skip the scenario on non-Workstation images instead of faking a pass."""
    if is_workstation_image(image_under_test(context)):
        return True
    _skip_scenario(context, "not a Workstation image")
    return False


@step("Workstation is running on Ubuntu")
def workstation_is_running_on_ubuntu(context) -> None:
    if not _workstation_only(context):
        return
    command = (
        "grep -q '^ID=ubuntu$' /etc/os-release "
        "&& test -f /usr/share/workstation/config/features.toml"
    )
    output, rc, stderr = _run_host(command)
    assert rc == 0, f"not a Workstation Ubuntu image: {output or stderr}"


@step("Workstation test user and home are present")
def workstation_test_user_is_present(context) -> None:
    if not _workstation_only(context):
        return
    command = f"getent passwd {shlex.quote(DESKTOP_USER)} && test -d {shlex.quote(DESKTOP_HOME)}"
    output, rc, stderr = _run_host(command)
    assert rc == 0, f"Workstation user/home missing: {output or stderr}"


@step("Workstation desktop and developer packages are installed")
def workstation_packages_are_installed(context) -> None:
    if not _workstation_only(context):
        return
    packages = " ".join(shlex.quote(package) for package in EXPECTED_APT_PACKAGES)
    command = (
        "rc=0; for package in "
        + packages
        + "; do dpkg-query -W -f='${Status}' \"$package\" 2>/dev/null "
        "| grep -qx 'install ok installed' || { echo missing:$package; rc=1; }; done; exit $rc"
    )
    output, rc, _stderr = _run_host(command)
    assert rc == 0, f"Workstation packages are missing: {output}"


@step("Workstation dconf defaults match the Yaru contract")
def workstation_dconf_defaults_match(context) -> None:
    if not _workstation_only(context):
        return
    checks = []
    for key, expected in EXPECTED_DCONF.items():
        checks.append(
            f'[ "$(dconf read {shlex.quote(key)})" = {shlex.quote(expected)} ] '
            f'|| {{ echo "{key} was $(dconf read {shlex.quote(key)}), expected {expected}"; rc=1; }}'
        )
    command = "rc=0; " + "; ".join(checks) + "; exit $rc"
    output, rc, _stderr = _run_host(command)
    assert rc == 0, f"Workstation dconf defaults drifted: {output}"


@step("Workstation first-boot snap state is complete")
def workstation_first_boot_snap_state_is_complete(context) -> None:
    if not _workstation_only(context):
        return
    command = (
        f"test -e {shlex.quote(SNAP_MARKER)} && test -s {shlex.quote(SNAP_STATE)} "
        f"&& grep -q '^status=complete$' {shlex.quote(SNAP_STATE)} "
        f"&& ! grep -q '^status=exhausted$' {shlex.quote(SNAP_STATE)}"
    )
    output, rc, _stderr = _run_host(command)
    assert rc == 0, (
        f"first-boot snaps did not complete (marker {SNAP_MARKER}, state {SNAP_STATE}): {output}"
    )


@step("Workstation Flathub remote is configured")
def workstation_flathub_remote_is_configured(context) -> None:
    if not _workstation_only(context):
        return
    command = f"flatpak remote-list --system | grep -qx {shlex.quote(FLATHUB_REMOTE)}"
    output, rc, _stderr = _run_host(command)
    assert rc == 0, f"Flathub remote is not configured: {output}"
