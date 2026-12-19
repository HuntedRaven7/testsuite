"""Ubuntu/Workstation expectations for the composed image under test.

These are real assertions for Workstation, not exemptions for a mismatched
Bluefin suite. The failed-unit set is derived from the composed image: NVIDIA
services come from the akmods userspace/modules layer and cannot initialise in
a GPU-less QEMU VM, while the remaining units depend on hardware or network
the disposable guest does not provide. Every other failed unit stays a failure.
"""
from __future__ import annotations

from .image_family import image_under_test, is_workstation_image

# The harness provisions this desktop/harness account inside the guest.
DESKTOP_USER = "bluefin-test"
DESKTOP_HOME = f"/var/home/{DESKTOP_USER}"

# Packages owned by the enabled desktop, developer, snaps and vpn features.
EXPECTED_APT_PACKAGES = (
    "gnome-shell",
    "gnome-session",
    "gnome-terminal",
    "yaru-theme-gtk",
    "yaru-theme-icon",
    "snapd",
    "flatpak",
    "git",
    "jq",
    "tailscale",
)

# dconf values from Workstation's files/config/dconf/99-workstation.
EXPECTED_DCONF = {
    "/org/gnome/desktop/interface/color-scheme": "'prefer-dark'",
    "/org/gnome/desktop/interface/cursor-theme": "'Yaru'",
    "/org/gnome/desktop/interface/gtk-theme": "'Yaru-dark'",
    "/org/gnome/desktop/wm/preferences/button-layout": "'appmenu:minimize,maximize,close'",
    "/org/gnome/shell/show-battery-percentage": "true",
    "/org/gnome/nautilus/preferences/show-hidden-files": "true",
}

SNAP_MARKER = "/var/lib/base/snaps-firstboot.done"
SNAP_STATE = "/var/lib/base/snaps-firstboot.state"
FLATHUB_REMOTE = "flathub"

# Narrow, hardware/network-driven units that the composed Workstation image
# can never run green in the CI VM. systemd-modules-load is handled separately
# with journal evidence in system_health_steps.py.
EXPECTED_FAILED_UNITS_IN_VM = frozenset(
    {
        "nvidia-persistenced.service",
        "nvidia-cdi-refresh.path",
        "nvidia-cdi-refresh.service",
        "systemd-oomd.service",
        "geoclue.service",
        "fwupd-refresh.service",
    }
)


def is_workstation(context=None) -> bool:
    """Whether the image under test is Workstation (env or behave userdata)."""
    return is_workstation_image(image_under_test(context))


def expected_failed_units_in_vm(image: str = "", in_vm: bool = False) -> frozenset[str]:
    """Units this composed image may legitimately fail inside a QEMU VM."""
    if not in_vm or not is_workstation_image(image or image_under_test()):
        return frozenset()
    return EXPECTED_FAILED_UNITS_IN_VM
