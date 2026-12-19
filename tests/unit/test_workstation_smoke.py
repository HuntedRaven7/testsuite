"""Tests for the Ubuntu/Workstation smoke adaptation in the composefs fork."""

from unittest.mock import patch

import pytest

from tests.shared import workstation_expectations as expectations
from tests.shared.image_family import is_workstation_image
from tests.smoke.features.steps import workstation_steps


class TestWorkstationImageFamily:
    @pytest.mark.parametrize(
        "ref",
        [
            "ghcr.io/huntedraven7/workstation:testing",
            "ghcr.io/huntedraven7/workstation:testing-0123456789abcdef",
            "ghcr.io/huntedraven7/workstation@sha256:abc",
        ],
    )
    def test_recognises_sha_tagged_workstation_images(self, ref):
        assert is_workstation_image(ref) is True

    def test_does_not_claim_bluefin_images(self):
        assert is_workstation_image("ghcr.io/ublue-os/bluefin:latest") is False


class TestExpectedFailedUnits:
    def test_only_vm_workstation_units_are_excused(self):
        units = expectations.expected_failed_units_in_vm(
            "ghcr.io/huntedraven7/workstation:testing-sha", in_vm=True
        )
        assert "nvidia-persistenced.service" in units
        assert "geoclue.service" in units
        assert "gdm.service" not in units  # a failed display manager is still a failure

    def test_no_exemptions_off_vm_or_on_bluefin(self):
        assert not expectations.expected_failed_units_in_vm("workstation", in_vm=False)
        assert not expectations.expected_failed_units_in_vm("bluefin", in_vm=True)


class TestWorkstationSteps:
    def test_non_workstation_images_skip_instead_of_claiming_a_pass(self):
        context = object()
        with patch.object(workstation_steps, "image_under_test", return_value="bluefin"), \
             patch.object(workstation_steps, "_skip_scenario") as skip, \
             patch.object(workstation_steps, "_run_host") as run_host:
            workstation_steps.workstation_is_running_on_ubuntu(context)
        skip.assert_called_once()
        run_host.assert_not_called()

    def test_identity_asserts_ubuntu_and_workstation_config(self):
        with patch.object(workstation_steps, "image_under_test", return_value="workstation"), \
             patch.object(workstation_steps, "_run_host", return_value=("", 0, "")) as run_host:
            workstation_steps.workstation_is_running_on_ubuntu(object())
        command = run_host.call_args.args[0]
        assert "^ID=ubuntu$" in command
        assert "/usr/share/workstation/config/features.toml" in command

    def test_first_boot_check_requires_marker_and_complete_state(self):
        with patch.object(workstation_steps, "image_under_test", return_value="workstation"), \
             patch.object(workstation_steps, "_run_host", return_value=("", 0, "")) as run_host:
            workstation_steps.workstation_first_boot_snap_state_is_complete(object())
        command = run_host.call_args.args[0]
        assert expectations.SNAP_MARKER in command
        assert expectations.SNAP_STATE in command
        assert "^status=complete$" in command
        assert "exhausted" in command

    def test_dconf_check_covers_yaru_defaults(self):
        with patch.object(workstation_steps, "image_under_test", return_value="workstation"), \
             patch.object(workstation_steps, "_run_host", return_value=("", 0, "")) as run_host:
            workstation_steps.workstation_dconf_defaults_match(object())
        command = run_host.call_args.args[0]
        assert "/org/gnome/desktop/interface/gtk-theme" in command
        assert "Yaru-dark" in command

    def test_failed_command_fails_the_scenario(self):
        with patch.object(workstation_steps, "image_under_test", return_value="workstation"), \
             patch.object(workstation_steps, "_run_host", return_value=("missing:git", 1, "")), \
             pytest.raises(AssertionError, match="missing:git"):
            workstation_steps.workstation_packages_are_installed(object())

    def test_flathub_check_uses_system_remote_list(self):
        with patch.object(workstation_steps, "image_under_test", return_value="workstation"), \
             patch.object(workstation_steps, "_run_host", return_value=("", 0, "")) as run_host:
            workstation_steps.workstation_flathub_remote_is_configured(object())
        assert "flatpak remote-list --system" in run_host.call_args.args[0]
