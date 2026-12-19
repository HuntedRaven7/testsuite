# smoke test suite

Core GNOME Shell smoke tests — runs on every Bluefin image variant. The
`composefs` fork also carries `workstation_desktop.feature`, whose steps assert
the Ubuntu/Workstation desktop contract (packages, Yaru/dconf defaults, first-boot
snap marker/state and the Flathub remote) when the image under test is
`ghcr.io/huntedraven7/workstation:*`; they skip on Bluefin images. Consumers
select the fork with `test_repository: HuntedRaven7/testsuite` and
`test_ref: composefs` in the reusable `e2e.yml` call. Port upstream test
changes here rather than patching suite definitions in the consumer repo.

Expected failed units for Workstation come from
`tests/shared/workstation_expectations.py` and apply only inside the GPU-less
CI VM; every other failed unit remains a failure.

## Run via GitHub Action

```yaml
uses: projectbluefin/testsuite/.github/workflows/e2e.yml@v1
with:
  image: ghcr.io/ublue-os/bluefin:latest
  suites: smoke
```

## Related skills

- Skill router: `docs/SKILL.md`
- `test-authoring/gnome/SKILL.md`
