@smoke_suite @workstation
Feature: Workstation desktop contract on Ubuntu
  Real assertions for the composed HuntedRaven7/Workstation image. These steps
  skip on Bluefin-family images and fail on Workstation when the contract is
  broken; they are not excuses for a permanent red suite.

  @workstation @identity
  Scenario: The booted image is Workstation on Ubuntu
    * Workstation is running on Ubuntu
    * Workstation test user and home are present

  @workstation @desktop_contract
  Scenario: Desktop packages and Yaru dconf defaults are installed
    * Workstation desktop and developer packages are installed
    * Workstation dconf defaults match the Yaru contract

  @workstation @first_boot
  Scenario: First-boot snaps completed without exhausting retries
    * Workstation first-boot snap state is complete

  @workstation @flatpak
  Scenario: The Flathub remote is configured
    * Workstation Flathub remote is configured
