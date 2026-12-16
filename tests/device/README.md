# Overte physical-device E2E harness

## Execution environments

This is a portable harness in a personal hobby fork. Its mock and host tests
run locally without a target. The maintainer's real hardware/device runs use a
[private Proxmox Jenkins laboratory](../../docs/portal/jenkins/index.md), which
is not a public service or a contributor prerequisite. The workstation device
laboratory was retired on October 19, 2026.

Adapter and runner commands below describe the protocol on a prepared test
agent, or a separately configured independent lab. They are not workstation
run instructions for the maintainer's devices. Inspect the actual Jenkins job,
agent, selected artifact, and private target binding before a hardware run;
retained workstation files are historical. Local source builds, mocked host
tests, and separately authorized manual IPA installation remain distinct.

The [final Android Phone manual-session delta review](adapters/android-phone/FINAL_SESSION_REVIEW.md)
adds private Snapshot settings-lease v2 for the new animated-URL cleanup key.
It preserves the distinction between manual product evidence and adapter
automation; source integration and physical adapter acceptance remain open.

The subsequent [Android Phone manual-parity review](adapters/android-phone/PARITY_FINDINGS_REVIEW.md)
adds stricter fixture/readiness checks and exposes an unfixed account-label
product regression. Historical source/host closure below is not a green result
for that later review branch or for the other session's product source.

The [Phone World Navigation adapter](adapters/android-phone/WORLD_NAVIGATION_FEATURE.md)
now connects the complete public triple and common v18 Journey. Host composition
and a partial native Qt6 check are verified; Android product compilation and
all device acceptance remain unverified.

The lifecycle policy, common CI flow, evidence contracts, stability campaign,
and portable suite frontier are documented in
[`CROSS_PLATFORM_OPERATIONS.md`](CROSS_PLATFORM_OPERATIONS.md).

This directory contains the platform-neutral orchestration layer for device
and desktop E2E tests. Scenarios contain no operating-system, packaging, or
transport details. The integrated desktop and shared Appium adapters translate
only their advertised versioned capabilities into transport operations.

## Architecture

```text
catalog module -> OverteSession -> adapter operation -> target automation
                                      |
                                      +-> in-client Overte probe

fixture server -> controlled serverless scene
domain fixture -> ephemeral domain + assignment-owned marker scene
runner         -> lock, timeout, cleanup, JSON, JUnit, private artifacts
matrix         -> selector-free policy evaluation
```

The runner reserves exactly one target for a complete run, applies module
timeouts to process groups, always calls idempotent cleanup, redacts private
selectors, and stores diagnostics outside the source tree. Exit code `0`
passes, `77` skips for a missing optional capability, `75` reports device-lab
infrastructure failure, and other non-zero codes report an application
assertion failure.

## Portable suites

The fourteen-area [feature journeys](FEATURE_JOURNEYS.md) compose the existing
modules with missing feature workflows. See the [coverage matrix](FEATURE_COVERAGE.md)
and [adapter handoff](FEATURE_ADAPTER_HANDOFF.md): shared logic is implemented;
all fourteen complete Phone catalog compositions have source/host evidence,
including Snapshots with actual unchanged SDK26 whole27 and SDK29 whole23 runs
on identical twelve-file runtime inputs. The current
[Phone source matrix](adapters/android-phone/SOURCE_STATUS.md) separates these
states and lists every mandatory foundation and private prerequisite. Required
missing capabilities keep the aggregate suite red. Shared v18 cleanup requires
complete measurement retirement after actual fixture closure; see
[the lifecycle contract](FEATURE_JOURNEYS.md#contract-v18-complete-per-feature-retirement).
Partial Qt/Java/JNI/compiler checks cover their documented boundaries only;
complete Android compilation and all device acceptance remain unverified.
The optional [controlled HTTPS account provider](feature_journeys/ACCOUNT_PROVIDER.md)
supplies real password/refresh grants and protected profile requests for owned
test accounts. The Phone Authentication adapter joins actual native/UI/protected
request observations with that fixture; hardware qualification is still pending.

- `smoke`: stable process launch and foreground state.
- `asset-smoke`: one launch followed by controlled local texture delivery,
  ready resource state, uniquely tagged Image-entity use, and stable
  process/foreground evidence. Phone source/host composition is implemented; hardware
  acceptance remains unverified. See [`ASSET_LOAD_E2E.md`](ASSET_LOAD_E2E.md).
- `sound-smoke`: controlled WAV request, decode readiness, and observable
  in-client injector lifecycle; see [`SOUND_E2E.md`](SOUND_E2E.md).
- `web-video-parity`: normal world/tablet Web entry followed by independent
  native capture analysis of play/pause/seek/resumed video pixels. Implemented modules are
  hardware-free tested; Phone source composition is implemented and device
  acceptance remains unverified. See [`WEB_VIDEO_E2E.md`](WEB_VIDEO_E2E.md).
- `snapshot-output-parity`: normal SNAP controls followed by fresh original
  PNG/JPEG/GIF/panorama/cubemap file decoding. Phone source composition is implemented;
  complete native build and device acceptance remain unverified. See [`SNAPSHOT_E2E.md`](SNAPSHOT_E2E.md).
- `scripts-management-parity`: normal Running Scripts URL load/restart/stop
  controls and independent execution/companion/failed-load observations. Phone source
  composition is implemented; complete native build and device acceptance remain unverified. See
  [`SCRIPTS_MANAGEMENT_E2E.md`](SCRIPTS_MANAGEMENT_E2E.md).
- `create-management-parity`: normal avatar Cube create/edit/history/delete and
  parent-child JSON import with fresh read-only entity observations. Phone source
  composition is implemented; complete native build and device acceptance remain unverified. See
  [`CREATE_MANAGEMENT_E2E.md`](CREATE_MANAGEMENT_E2E.md).
- `places-navigation-parity`: normal Go To and Back/Forward with independently
  observed controlled scene addresses, grounded avatar arrivals and advancing
  presentation. Phone source composition is implemented; complete native build and device acceptance remain unverified.
  See [`PLACES_NAVIGATION_E2E.md`](PLACES_NAVIGATION_E2E.md).
- `e2e-core`: launch, controlled scene and grounded spawn, signed look in four
  directions, body-relative movement in four directions, neutral input,
  collision, jump, flight, tablet transitions and input isolation, and scene
  reload.
- `e2e-recovery`: controlled scene reload followed by a stop/relaunch cycle
  that must produce a new stable process identity.
- `tablet-e2e`: one-process semantic tablet navigation and ready-state
  observation against an external product policy; see
  [`TABLET_E2E.md`](TABLET_E2E.md).
- `domain-smoke`: launch, enter an ephemeral controlled domain, and verify its
  exact identity and assignment-owned content without restarting Interface.
- `domain-recovery`: leave the controlled domain for the local fixture and
  re-enter it with stable content and process identity.
- `interaction-smoke`: prove that one semantic primary action produces exactly
  one event on the controlled interaction target; see
  [`INTERACTION_E2E.md`](INTERACTION_E2E.md).
- `text-input-smoke`, `scripted-entity-smoke`, `multi-user-smoke`,
  `network-fault-recovery`, `audio-controls`, `settings-persistence`,
  `lifecycle-under-load`, and `render-health`: extended common contracts
  documented in [`PORTABLE_EXTENDED_E2E.md`](PORTABLE_EXTENDED_E2E.md).
- `vertical-locomotion`: one jump with observed ascent and landing, followed by
  bounded flight with observed active ascent. Adapters lacking either input
  capability skip only the corresponding module unless `--require-complete`
  is selected.
- `accessibility`: Appium native-tree audit against explicitly configured
  stable QML accessibility labels.
- `stability`: idle process/foreground health on every target, with strict
  battery, memory, and thermal samples when the adapter advertises telemetry.
- `lifecycle-stability`: repeated background/activation cycles with a stable
  process identity on Android and iOS.

Enable long suites only after the short suites are reliable on the target.

The Pico laboratory enables `OVERTE_E2E_REQUIRE_FIXTURE_SCREENSHOT=1`.
Its scene prerequisite requires authored entity markers, grounded spawn,
five fresh stable samples, advancing native OpenXR submissions, and an actual
Android screenshot showing fixture geometry in both eye interiors. Gray floor,
magenta collision wall, and orange interaction-target pixels supplement the
semantic checks; a visible skybox alone cannot pass. Keep the headset facing
the fixture's initial forward view during this prerequisite. The module saves
`screenshot.png` and `fixture-image-observation.json` (including the image
checksum) even when semantic scene readiness fails. If this prerequisite
fails, the runner records subsequent modules as blocked skips and fails the
run; those modules do not count as executed or passed.

Modules that assert in-client effects use `OverteSession` and verify those
effects through fresh schema-v2 `probe.snapshot` samples. A successful input
command alone is never enough to pass a behavior.

These suites are fully specified and hardware-free tested. Advertisement by a
real adapter remains a separate capability decision, and the empty evidence
registry means no production suite is currently documented as physically
accepted.

## Adapter protocol

An adapter manifest uses schema version 1:

```json
{
  "schemaVersion": 1,
  "id": "android-phone-adb",
  "command": ["adapter.py", "--kind", "phone"]
}
```

The executable receives one command and writes exactly one JSON value:

```text
adapter discover
adapter describe --target TARGET
adapter invoke --target TARGET --operation OPERATION --arguments JSON
adapter cleanup --target TARGET
```

`discover` returns `selector`, `displayName`, `platform`, `physical`, and a
sorted `capabilities` list. Selectors are private transport identifiers and
must never appear in descriptions or persisted output. Supported names and
operation results are versioned in [`capabilities.json`](capabilities.json).
Machine-readable catalog, manifest, and probe schemas are in [`schemas/`](schemas/).

The common input and lifecycle contract is deliberately small:

- `input.jump` accepts `{}` and returns at least `{"performed": true}`.
- `input.fly` accepts only `{"durationSeconds": NUMBER}`, bounded from `0.1`
  through `10.0`, and returns at least `{"performed": true}`.
- `input.look` accepts bounded non-zero horizontal and vertical components;
  positive values mean right and up.
- `input.move` accepts one of `forward`, `backward`, `left`, or `right` and a
  duration from `0.1` through `10.0` seconds.
- `input.primary` accepts `{}` and reports a performed native action; the probe,
  not that response, proves delivery to the controlled entity.
- `text.focus`, `text.type`, `text.snapshot`, and `text.dismiss` expose only the
  repository-owned fixed-text contract.
- `probe.snapshot` accepts an optional positive `afterSampleSequence` cursor;
  the returned v2 sample must advance beyond it.
- `app.stop` accepts `{}` and confirms `{"stopped": true}`.

No shared module knows controller buttons, native events, or input routes.

The semantic tablet extension adds `tablet.snapshot` and `tablet.activate`.
Its version 1 taxonomy, exact request/response formats, policy separation and
product-adapter handoff are documented in [`TABLET_E2E.md`](TABLET_E2E.md).
The runner deliberately does not expose the selected policy path to adapter
processes.

[`adapters/mock/`](adapters/mock/) is a deterministic state machine for the established portable suites. New
feature extensions additionally use direct boundary-model counterexamples;
the stock mock does not advertise their product capabilities. The integrated
[`adapters/desktop_oculix/`](adapters/desktop_oculix/) and
[`adapters/appium/`](adapters/appium/) implementations advertise smaller,
truthful capability sets. The Phone-owned wrapper supplies its explicitly enabled feature composition;
shared transport capabilities alone do not establish product qualification. Real target configuration must remain outside
the checkout; never commit device identifiers, account paths, signing data, or
CI credentials.

## Controlled fixture and probe

[`fixture/scene.json`](fixture/scene.json) contains six local primitive
entities, including a deterministic collision wall and scripted interaction
target, and no external assets. Validate the fixture without opening a
long-running listener:

```bash
python3 tests/device/fixture/serve.py --check
```

The Android debug E2E APK embeds the same scene and probe and can use
`OVERTE_E2E_SCENE_URL=overte-e2e://fixture/scene`; its shell-protected launcher
maps that logical request to the fixed local asset. Release APKs contain neither
the launcher nor the two E2E assets.

The server exposes the repository-owned probe at `/overte_e2e_probe.js` and the
pinned texture plus per-request telemetry used by `asset-smoke`, together with
the deterministic sound described in [`SOUND_E2E.md`](SOUND_E2E.md). The
in-client [`probe/overte_e2e_probe.js`](probe/overte_e2e_probe.js) records
application focus, scene readiness and markers, collision geometry, avatar
position, velocity and body yaw, `inAir`, `flying`, `flyingEnabled`, camera
orientation, tablet state, controlled asset resource/entity evidence, sound
resource and injector state, world-interaction and entity-script state,
controlled peer replication, monotonic sample sequence, and build identity
through Interface's existing test-script result API. It records no audio
samples. Product adapters own the exact launch and result transport used to
load it. The fixture exposes a same-origin `/e2e-client-command.json` channel;
controlled adapters POST strict commands there and verify the exact response.
The probe accepts only versioned HTTP scene, domain navigation, controlled
local Image-entity, fixture sound-channel, and bounded allowlisted semantic
input-hold commands. The probe routes those holds through temporary Controller
actions, without requiring synthetic-key permissions or directly changing
avatar state. Every held input is released on its timer or probe shutdown. A
probe without the controlled HTTP route stops polling the channel.

The tablet observation combines `tabletShown` with the application-level
`HMD.showTablet` state because `tabletShown` is intentionally unused when a
desktop target presents the tablet in toolbar mode.
Semantic world-input routes remain neutral while that tablet state is active,
matching the focus boundary applied to physical desktop keyboard input; the
ContextMenu route remains available so the same bounded command can close it.

[`fixture/domain.py`](fixture/domain.py) owns the complementary ephemeral
domain-server and assignment-client stack. The `domain-smoke` assertion waits
for the exact `/id` UUID, host, all repository-owned domain markers, stable
entity samples, foreground state, and unchanged process identity. See
[`fixture/DOMAIN.md`](fixture/DOMAIN.md) for the local run and environment
handoff.

## Running

List the common suite against the deterministic adapter:

```bash
python3 tests/device/run.py \
  --adapter-manifest tests/device/adapters/android/phone.json \
  --catalog tests/device/catalog.json --suite e2e-core --list
```

Run representative suites in one ephemeral directory:

```bash
run_root="$(mktemp -d)"
OVERTE_MOCK_E2E_STATE="$run_root/vertical-state.json" \
python3 tests/device/run.py \
  --adapter-manifest tests/device/adapters/mock/adapter.json \
  --catalog tests/device/catalog.json --suite vertical-locomotion \
  --output-dir "$run_root/vertical" --allow-virtual --require-complete

OVERTE_MOCK_E2E_STATE="$run_root/tablet-state.json" \
OVERTE_MOCK_TABLET_UI_PROFILE=flat python3 tests/device/run.py \
  --adapter-manifest tests/device/adapters/mock/adapter.json \
  --catalog tests/device/catalog.json --suite tablet-e2e \
  --tablet-policy tests/device/policies/mock-flat-touch.json \
  --output-dir "$run_root/tablet" --allow-virtual --require-complete
```

The following physical command is an internal Proxmox lab-job invocation,
not permission to run a workstation device test. Trigger and inspect the job
through the official `overte-jenkins` wrapper and retain results outside the checkout:

```bash
python3 tests/device/run.py \
  --adapter-manifest tests/device/adapters/android/phone.json \
  --catalog tests/device/catalog.json --suite smoke \
  --output-dir /tmp/overte-device-run
```

Jenkins runs suites with `--require-complete`, so a target that lacks any
capability required by the selected suite is an infrastructure error instead of
a misleading partial pass. Keep that flag on authorized physical acceptance jobs as well.

Use `--target` only when discovery yields multiple targets. The value is never
persisted, but shell tracing must still be disabled around it in CI.

Verify the device-free implementation through the project entry point:

```bash
python3 tests/device/run_control_plane_tests.py --profile quick
python3 tests/run-project-tests.py --suite documentation
```

Inspect the reusable adapter verifier without selecting or contacting a target:

```bash
python3 tests/device/verify_adapter.py --help
```

See [`E2E_STRATEGY.md`](E2E_STRATEGY.md) for rollout, target ownership, Jenkins,
tooling decisions, and the hardware acceptance matrix.
Exact open-source tool versions, artifact checksums, and the offline validation
workflow are in [`TOOLCHAIN.md`](TOOLCHAIN.md) and
[`toolchain.lock.json`](toolchain.lock.json).

The optional [synthetic voice roundtrip](VOICE_ROUNDTRIP.md) uses the same runner,
adapters, owned fixtures and PCM assertions for Phone, iPad and Pico test builds.

### Rendered-world evidence for Pico movement

Pico look, move, jump, flight and collision require actual screenshot bytes,
fresh native/render frames, native window focus and a stable application
process. The first image must contain the complete authored fixture; subsequent
images must retain authored world geometry. Acknowledged input and movement in
an empty scene cannot establish acceptance. Look and move retain both images
for every direction, for 22 movement images across the full suite.

Voice recordings retain exact private PCM/digest bindings for delayed delivery
diagnostics. Device capture is bounded to 6–10 seconds; PC capture is bounded
to 5.34–30 seconds. Fresh challenges, all-symbol checks and muted negative
controls remain mandatory. See [the voice contract](VOICE_ROUNDTRIP.md).

Native product ownership tests belong in the product test profile. Shared
self-tests exercise portable protocol and observation seams without requiring
Android product sources on the platform-neutral branch.

## Current Android Phone closure, 2026-10-23

All **14/14** common v18 areas have Phone source composition and scoped host
journey evidence. Snapshot now joins the other thirteen areas: the unchanged
original SDK26–28 whole module passed **27/27**, and the unchanged original
SDK29+ whole module passed **23/23**, both on source
`7be78768fa023ea88eada5ddfabd1189ff9d665f` and the same twelve actual runtime files.
Their actual before/after runtime-map SHA-256 is
`c3759c9aeba00d8483ff8df2a98b100df2de3a4cc7a4c12c844e6616ac0e347a`.
The strict closed-proof qualifier passed with `sourceComplete=14`; the machine
matrix is taken from its output, rather than reconstructed from expected pins.
The other thirteen areas retain their documented scoped evidence; they were
not all rerun by the final Snapshot qualification.

This is source/test-logic closure with explicit synthetic native/Android seams.
It does not claim a complete registered-suite run, a complete Android native/APK
build, real Android OS behavior or physical acceptance. Required capabilities,
private controls, original evidence and source admission still fail closed;
turning on a flag alone cannot supply them. Pico and iOS have separate sessions
and receive no qualification from this Phone result.

Future physical acceptance must run through the Proxmox Jenkins laboratory
using the official `overte-jenkins` wrapper. Workstation Jenkins, local Appium
servers and direct local device-test runners must not be started. Host/mock
examples remain device-free; this closure ran no physical laboratory job.
A complete APK build remains unperformed at the user's request.

See [the source evidence record](adapters/android-phone/SOURCE_STATUS.md#evidence-scope-and-history)
for exact whole-run, historical failure and component-pin scopes.
