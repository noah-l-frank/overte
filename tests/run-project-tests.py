#!/usr/bin/env python3
"""Layered, hardware-independent Overte project test runner."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import argparse
from contextlib import contextmanager
import ctypes
import json
import os
import re
import signal
import stat
import subprocess
import sys
import time
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Suite:
    name: str
    layer: str
    command: tuple[str, ...]
    timeout_seconds: int | None = None


# The unchanged 113-group collector measured 269.360s at 7b4a338736. Give this
# composite its own bounded budget rather than inheriting a single-test limit.
CONTROL_PLANE_QUICK_MINIMUM_SECONDS = 360
PHONE_RUNTIME_ALIAS = "phone-e2e-runtime-regressions"
PHONE_RUNTIME_DRIVER = "android/phone/tests/phone-e2e-runtime-regressions.py"
PHONE_RUNTIME_REGISTRY = "android/phone/tests/phone-runtime-groups.json"


SUITES = (
    Suite("dependency-releases", "quick", (sys.executable, "tools/dependency-releases/test.py")),
    Suite("test-evidence", "quick", (sys.executable, "tools/test-evidence/test.py")),
    Suite("producer-proof", "quick", (sys.executable, "tools/test-evidence/producer-test.py")),
    Suite("host-producer-preparation", "quick", (sys.executable, "tests/host-producer-preparation-test.py")),
    Suite("producer-api", "quick", (sys.executable, "tools/test-evidence/producer-api-test.py")),
    Suite("attested-runtime", "quick", (sys.executable, "tools/test-evidence/attested-test.py")),
    Suite("project-runner", "quick", (sys.executable, "tests/project-suite-self-test.py")),
    Suite("python-test-runner", "quick", (sys.executable, "tests/unittest-runner-test.py")),
    Suite("host-selection", "quick", (sys.executable, "tests/host-selection-test.py")),
    Suite("repository-checks", "quick", (sys.executable, "tests/repository-checks-test.py")),
    Suite("android-ci", "quick", (sys.executable, "tests/android-ci-test.py")),
    Suite("android-orchestration", "quick", (sys.executable, "tests/android-orchestration-test.py")),
    Suite("android-owner-transfer", "quick", (sys.executable, "tests/android-owner-transfer-test.py")),
    Suite("android-build-inputs", "quick", (sys.executable, "tests/android-build-inputs-test.py")),
    Suite("codeql-selection", "quick", (sys.executable, "tests/codeql-selection-test.py")),
    Suite("browser-cpu-selection", "quick", (sys.executable, "tests/browser-cpu-selection-test.py")),
    Suite("ios-build-qualification", "quick", (sys.executable, "tests/ios-build-qualification-test.py")),
    Suite("ios-input-selection", "quick", (sys.executable, "tests/ios-input-selection-test.py")),
    Suite("repository-policy", "quick", (sys.executable, "tests/repository-policy-test.py")),
    Suite("policy-consistency", "quick", (sys.executable, "tools/repository-policy/check.py")),
    Suite("documentation-contracts", "quick", (sys.executable, "tests/documentation-test.py")),
    Suite("repository-doctor", "quick", (sys.executable, "tests/repository-health-test.py")),
    Suite("repository-maintenance", "quick", (sys.executable, "tests/repository-maintenance-test.py")),
    Suite("branch-policy", "quick", (sys.executable, "tests/branch-policy-test.py")),
    Suite("branch-name-guard", "quick", (sys.executable, "tests/branch-name-guard-test.py")),
    Suite("branch-cleanup", "quick", (sys.executable, "tests/branch-cleanup-test.py")),
    Suite("sync-test-reuse", "quick", (sys.executable, "tools/sync-test-reuse/test.py")),
    Suite("workflow-action-pins", "quick", (sys.executable, "tests/workflow-action-pin-test.py")),
    Suite("release-bundle", "quick", (sys.executable, "tools/release/tests/release-bundle-test.py")),
    Suite("workflow-contracts", "quick", (sys.executable, "tests/workflow-contract-test.py")),
    Suite("repository-health", "quick", (sys.executable, "tests/project-health-test.py")),
    Suite("issue-intake", "quick", (sys.executable, "tests/issue-intake-test.py")),
    Suite("project-coverage", "quick", (sys.executable, "tests/project-coverage-test.py")),
    Suite("codeql-remediation", "quick", ("node", "--test", "tests/codeql-remediation-test.js")),
    Suite("javascript-behavior", "quick", ("node", "tests/mocha/test/testVirtualBaton.js")),
    Suite("device-e2e-contracts", "quick", (
        sys.executable, "tests/device/run_control_plane_tests.py", "--profile", "quick",
        "--junit", "build/test-results/device-e2e-contracts.xml")),
    Suite("device-control-plane-full", "host", (
        sys.executable, "-I", "-S", "-B", "tests/device/run_control_plane_tests.py", "--profile", "full", "--require-qml",
        "--junit", "build/test-results/device-e2e-control-plane.xml")),
    Suite("documentation", "quick", (
        sys.executable, "tests/check-documentation.py", "--all")),
    Suite("safe-landing-lifecycle", "host", (
        sys.executable, "tests/safe-landing/test_safe_landing_lifecycle.py")),
    Suite("embedded-web-policy", "host", (
        sys.executable, "tests/device/contracts/web/test_embedded_web_policy.py")),
    Suite("embedded-web-qml", "host", (
        sys.executable, "tests/device/contracts/web/test_embedded_web_qml.py")),
    Suite("web-entity-visibility", "host", (
        sys.executable, "tests/device/contracts/web/test_web_entity_visibility.py")),
    Suite("places-native-qml", "host", (
        sys.executable, "tests/device/contracts/places/test_places_qml.py")),
    Suite("account-auth-dispatch", "host", (
        sys.executable, "tests/device/contracts/lifecycle/test_account_auth_dispatch.py")),
    Suite("lod-preferences", "host", (
        sys.executable, "tests/device/contracts/lifecycle/test_lod_preferences.py")),
    Suite("goto-dialog-script", "host", (
        sys.executable, "tests/device/contracts/lifecycle/test_goto_dialog_script.py")),
    Suite("recorded-voice-native", "host", (
        sys.executable, "tests/device/contracts/audio/test_recorded_voice_test.py")),
    Suite("recorded-voice-qml", "host", (
        sys.executable, "tests/device/contracts/audio/test_recorded_voice_qml.py")),
    Suite("snapshot-native", "host", (
        sys.executable, "tests/device/contracts/snapshot/test_snapshot_native.py")),
    Suite("snapshot-qml", "host", (
        sys.executable, "tests/device/contracts/snapshot/test_snapshot_qml.py")),
    Suite("document-tree-native", "host", (
        sys.executable, "tests/device/contracts/script_assets/test_document_tree_abi.py")),
    Suite("obj-material-native", "host", (
        sys.executable, "tests/device/contracts/script_assets/test_obj_material_bundle.py")),
    Suite("native-smoke", "quick", (
        sys.executable, "tests/device/contracts/world-entry/test_phone_spawn_gate.py")),
    Suite("native-ci-policy", "quick", (sys.executable, "tests/native-ci-test.py")),
    Suite("native-registration", "quick", (sys.executable, "tests/native-registration-test.py")),
    Suite("device-result-schema", "quick", (
        sys.executable, "tests/run-unittest-suite.py", "tests/device/schema")),
    Suite("device-jenkins", "quick", (
        sys.executable, "tests/run-unittest-suite.py", "tests/device/jenkins")),
    Suite("desktop-input-protocol", "quick", (
        sys.executable, "tests/run-unittest-suite.py", "tests/device/adapters/desktop_oculix",
        "--pattern", "test_wayland_libei_client.py")),
    Suite("performance-contracts", "quick", (
        sys.executable, "tests/run-unittest-suite.py", "tests/performance/schema")),
    Suite("server-console-behavior", "quick", (
        "node", "--test", "server-console/test/open-url.test.js", "server-console/test/file-tail.test.js",
        "server-console/test/notification-compat.test.js")),
    Suite("source-layout", "quick", (sys.executable, "tests/source-layout-test.py")),
    Suite("shared-script-behavior", "host", ("node", "--test", *tuple(
        str(path.relative_to(ROOT)) for path in sorted((ROOT / "tests/javascript/test").glob("*.test.js"))))),
    Suite("native-owner-lifecycle", "host", (
        sys.executable, "tests/producer-owner-lifecycle-test.py")),
    Suite("native-ctest", "native", ("bash", "tests/project-native-test.sh")),
)

def phone_runtime_suites(entrypoint: str, root: Path = ROOT) -> tuple[Suite, ...]:
    """Read committed metadata only; listing must not import or execute tests."""
    if entrypoint != PHONE_RUNTIME_DRIVER:
        raise ValueError("unexpected Phone runtime driver")
    root = Path(root)
    if not root.is_absolute() or root.resolve() != root or not root.is_dir():
        raise ValueError("unsafe Phone runtime source root")
    path = root / PHONE_RUNTIME_REGISTRY
    if path.resolve() != path or path.is_symlink():
        raise ValueError("unsafe Phone runtime group registry")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= 1024 * 1024:
            raise ValueError("unbounded Phone runtime group registry")
        raw = stream.read(1024 * 1024 + 1)
        after = os.fstat(stream.fileno())
    signature = lambda value: (value.st_dev, value.st_ino, value.st_size,
                               value.st_mtime_ns, value.st_ctime_ns)
    if signature(before) != signature(after) or signature(after) != signature(path.lstat()) or len(raw) != before.st_size:
        raise ValueError("changed Phone runtime group registry")
    def unique(pairs):
        value = {}
        for name, item in pairs:
            if name in value:
                raise ValueError("duplicate Phone runtime registry key")
            value[name] = item
        return value
    registry = json.loads(raw, object_pairs_hook=unique)
    if (type(registry) is not dict or set(registry) != {
            "schemaVersion", "jobs", "groups", "modes", "extendedGroups"}
            or type(registry["schemaVersion"]) is not int or registry["schemaVersion"] != 1
            or type(registry["jobs"]) is not int or registry["jobs"] != 4
            or type(registry["groups"]) is not list or not 0 < len(registry["groups"]) <= 128
            or type(registry["modes"]) is not dict
            or set(registry["modes"]) != {"default", "execute"}):
        raise ValueError("invalid Phone runtime group registry")
    groups = {}
    for row in registry["groups"]:
        if (type(row) is not dict or set(row) != {"id", "files", "timeoutSeconds"}
                or type(row["id"]) is not str or not re.fullmatch(r"[a-z][a-z0-9-]{0,79}", row["id"])
                or row["id"] in groups or type(row["timeoutSeconds"]) is not int
                or row["timeoutSeconds"] <= 0
                or type(row["files"]) is not list or not 0 < len(row["files"]) <= 512
                or any(type(name) is not str for name in row["files"])
                or len(set(row["files"])) != len(row["files"])):
            raise ValueError("invalid Phone runtime group")
        for name in row["files"]:
            relative = Path(name)
            if (relative.is_absolute() or not relative.parts or ".." in relative.parts
                    or relative.as_posix() != name or not (root / relative).is_file()
                    or not (root / relative).resolve().is_relative_to(root)):
                raise ValueError("unsafe Phone runtime group source")
        groups[row["id"]] = row
    for identifiers in [*registry["modes"].values(), registry["extendedGroups"]]:
        if (type(identifiers) is not list or any(type(name) is not str or name not in groups for name in identifiers)
                or len(set(identifiers)) != len(identifiers)):
            raise ValueError("invalid Phone runtime group mode")
    if not registry["modes"]["default"]:
        raise ValueError("empty default Phone runtime group selection")
    selected = [groups[name] for name in registry["modes"]["default"]]
    if any(row["timeoutSeconds"] > 900 for row in selected):
        raise ValueError("default Phone runtime group budget exceeds bound")
    files = [name for row in selected for name in row["files"]]
    if len(files) != len(set(files)):
        raise ValueError("duplicate default Phone runtime coverage")
    return tuple(Suite("phone-runtime-" + row["id"], "quick", (
        sys.executable, entrypoint, "--group", row["id"], "--jobs", str(registry["jobs"])),
        row["timeoutSeconds"]) for row in selected)


def platform_suites() -> tuple[Suite, ...]:
    """Load explicit branch-owned suites; malformed or missing entries fail closed."""
    profile = json.loads((ROOT / "tests/platform-profile.json").read_text(encoding="utf-8"))
    if set(profile) != {"schema", "platform", "suites"} or profile["schema"] != 1:
        raise ValueError("invalid platform test profile")
    if profile["platform"] not in {"shared", "android"} or not isinstance(profile["suites"], list):
        raise ValueError("invalid platform test profile")
    if profile["platform"] == "shared" and profile["suites"]:
        raise ValueError("shared profile cannot own product suites")
    if profile["platform"] == "android" and not profile["suites"]:
        raise ValueError("Android profile must retain its product suites")
    names = {suite.name for suite in SUITES}
    suites = []
    for entry in profile["suites"]:
        if set(entry) != {"name", "entrypoint", "interpreter"}:
            raise ValueError("invalid platform suite")
        name, path, interpreter = entry["name"], entry["entrypoint"], entry["interpreter"]
        if not isinstance(name, str) or not name or name in names:
            raise ValueError("duplicate or invalid platform suite name")
        relative = Path(path)
        if relative.is_absolute() or ".." in relative.parts or not (ROOT / relative).is_file():
            raise ValueError("missing or unsafe platform suite entrypoint")
        if not (ROOT / relative).resolve().is_relative_to(ROOT.resolve()):
            raise ValueError("platform suite escapes checkout")
        if interpreter not in {"python", "bash"}:
            raise ValueError("invalid platform suite interpreter")
        names.add(name)
        if name == PHONE_RUNTIME_ALIAS:
            if interpreter != "python":
                raise ValueError("invalid Phone runtime interpreter")
            if path != PHONE_RUNTIME_DRIVER:
                raise ValueError("unexpected Phone runtime driver")
            # Parent sync reaches the previous single-command Phone driver
            # before its grouped registry. Preserve that command until then.
            metadata = ROOT / PHONE_RUNTIME_REGISTRY
            if not metadata.exists() and not metadata.is_symlink():
                suites.append(Suite(name, "quick", (sys.executable, path)))
                continue
            grouped = phone_runtime_suites(path, root=ROOT)
            if any(suite.name in names for suite in grouped):
                raise ValueError("duplicate Phone runtime suite name")
            names.update(suite.name for suite in grouped)
            suites.extend(grouped)
            continue
        suites.append(Suite(name, "quick", (sys.executable if interpreter == "python" else "bash", path)))
    return tuple(suites)


PLATFORM_SUITES = platform_suites()
SUITES += PLATFORM_SUITES

SUITE_ALIASES = {"device-control-plane": ("device-e2e-contracts",)}
_phone_groups = tuple(suite.name for suite in PLATFORM_SUITES
                      if suite.command[1:2] == (PHONE_RUNTIME_DRIVER,) and "--group" in suite.command)
if _phone_groups:
    SUITE_ALIASES[PHONE_RUNTIME_ALIAS] = _phone_groups


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("quick", "host", "full"), default="quick",
                        help="quick is dependency-light; host includes complete portable contracts; "
                             "full adds a configured native build to quick")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--suite", action="append", default=[])
    parser.add_argument("--platform-only", action="store_true",
                        help="run declared product suites when reusing shared parent qualification")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--host-timeout", type=int, default=900,
                        help="total timeout for the complete host control-plane suite (default: 900 seconds)")
    parser.add_argument("--junit", type=Path)
    parser.add_argument("--fail-fast", action="store_true")
    parser.add_argument("--native-build-dir", type=Path)
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if not 1 <= args.host_timeout <= 1800:
        parser.error("--host-timeout must be from 1 through 1800")
    if args.platform_only and args.suite:
        parser.error("--platform-only cannot be combined with --suite")
    return args


def select(args: argparse.Namespace) -> list[Suite]:
    if args.platform_only:
        return list(PLATFORM_SUITES)
    requested = set(args.suite)
    known = {suite.name for suite in SUITES}
    unknown = sorted(requested - known - set(SUITE_ALIASES))
    if unknown:
        raise ValueError("unknown suites: " + ", ".join(unknown))
    names = {expanded for name in requested for expanded in SUITE_ALIASES.get(name, (name,))}
    if names:
        return [suite for suite in SUITES if suite.name in names]
    if args.profile == "host":
        # The full control plane includes all quick device checks and the same
        # phone-spawn production regression; do not execute those subsets twice.
        return [suite for suite in SUITES if suite.layer in {"quick", "host"}
                and suite.name not in {"device-e2e-contracts", "native-smoke"}]
    layers = {"quick"} if args.profile == "quick" else {"quick", "native"}
    # Preserve the full native profile's existing script coverage after moving
    # the Qt-dependent group out of the dependency-light quick profile.
    return [suite for suite in SUITES if suite.layer in layers
            or args.profile == "full" and suite.name == "shared-script-behavior"]


def write_junit(path: Path, results: list[dict[str, object]], elapsed: float) -> None:
    failures = sum(item["status"] == "failed" for item in results)
    root = ET.Element("testsuite", name="overte-project", tests=str(len(results)),
                      failures=str(failures), skipped="0", time=f"{elapsed:.3f}")
    for item in results:
        case = ET.SubElement(root, "testcase", name=str(item["name"]),
                             classname="overte.project", time=f"{item['time']:.3f}")
        if item["status"] == "failed":
            failure = ET.SubElement(case, "failure", message=str(item["message"]))
            failure.text = str(item["output"])
        ET.SubElement(case, "system-out").text = str(item["output"])
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


@contextmanager
def command_owner():
    """Adopt escaped descendants even when a nested scheduler is force-killed."""
    if not sys.platform.startswith("linux"):
        yield lambda running=None: None
        return
    # Keep each CLI self-contained for its existing sparse/bootstrap checkouts.
    children = Path(f"/proc/self/task/{os.getpid()}/children")
    # These standalone CLIs must own every child created in this scope. An
    # existing child could later exit and hand us unrelated grandchildren; a
    # concurrent thread could create unrelated children after any snapshot.
    tasks = {task.name for task in Path("/proc/self/task").iterdir()}
    if tasks != {str(os.getpid())} or children.read_text().split():
        raise RuntimeError("command ownership requires a child-free single-threaded process")
    libc = ctypes.CDLL(None, use_errno=True)
    previous = ctypes.c_int()
    if libc.prctl(37, ctypes.byref(previous), 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "cannot read child-subreaper state")
    if libc.prctl(36, 1, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "cannot set child-subreaper state")

    def reap(running=None):
        if running is not None:
            # Nested cleanup tests can orphan an already terminated worker
            # while their immediate suite is still running. Reap only adopted
            # children; Popen retains ownership of the active suite's status.
            for pid in map(int, children.read_text().split()):
                if pid != running:
                    try:
                        os.waitpid(pid, os.WNOHANG)
                    except ChildProcessError:
                        pass
            return
        # The immediate Popen child must already be waited for. The checked
        # standalone scope owns all remaining adopted children.
        deadline = time.monotonic() + 1
        while True:
            owned = [int(pid) for pid in children.read_text().split()]
            if not owned:
                return
            for pid in owned:
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            for pid in owned:
                try:
                    os.waitpid(pid, os.WNOHANG)
                except ChildProcessError:
                    pass
            if time.monotonic() >= deadline:
                raise RuntimeError("owned command descendants did not terminate within cleanup deadline")
            time.sleep(0.01)

    try:
        yield reap
    finally:
        try:
            reap()
        finally:
            if libc.prctl(36, previous.value, 0, 0, 0) != 0:
                raise OSError(ctypes.get_errno(), "cannot restore child-subreaper state")


def stop_process(process: subprocess.Popen, reap) -> str:
    """Let nested schedulers clean their workers before forcing the suite down."""
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        output, _ = process.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        # Escaped descendants may still hold stdout open after scheduler death.
        reap()
        output, _ = process.communicate()
    return output


def run_command(command: list[str], timeout: int, cancelled: list[int]) -> tuple[int, str, str]:
    with command_owner() as reap:
        return run_owned_command(command, timeout, cancelled, reap)


def run_owned_command(command, timeout, cancelled, reap):
    if cancelled:
        return 128 + cancelled[0], "", f"interrupted by signal {cancelled[0]}"
    # Signal handlers only set a flag. Cancellation cannot interrupt Popen before
    # its process is registered here for cleanup, even while the child starts.
    process = subprocess.Popen(command, cwd=ROOT, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               start_new_session=True)
    deadline = time.monotonic() + timeout
    try:
        while True:
            if cancelled:
                return (128 + cancelled[0], stop_process(process, reap),
                        f"interrupted by signal {cancelled[0]}")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return 1, stop_process(process, reap), f"timeout after {timeout}s"
            try:
                output, _ = process.communicate(timeout=min(0.1, remaining))
                if cancelled:
                    return (128 + cancelled[0], stop_process(process, reap),
                            f"interrupted by signal {cancelled[0]}")
                return process.returncode, output, ""
            except subprocess.TimeoutExpired:
                reap(process.pid)
                continue
    except BaseException:
        stop_process(process, reap)
        raise


def run_suites(args: argparse.Namespace, suites: list[Suite], cancelled: list[int],
               result_callback=None) -> int:

    results = []
    overall_started = time.monotonic()
    for suite in suites:
        command = list(suite.command)
        timeout = args.timeout
        if suite.name == "device-e2e-contracts":
            timeout = max(timeout, CONTROL_PLANE_QUICK_MINIMUM_SECONDS)
        elif suite.timeout_seconds is not None:
            timeout = suite.timeout_seconds
        if suite.name == "device-control-plane-full" or suite.name.startswith("device-control-plane-full-candidate-"):
            timeout = args.host_timeout
            command.extend(("--timeout-seconds", str(timeout)))
        if suite.name == "native-ctest" and args.native_build_dir:
            command.append(str(args.native_build_dir))
        print(f"RUNNING {suite.name}", flush=True)
        started = time.monotonic()
        returncode, output, message = run_command(command, timeout, cancelled)
        duration = time.monotonic() - started
        status = "passed" if returncode == 0 else "failed"
        message = message or ("" if returncode == 0 else f"exit code {returncode}")
        print(f"{status.upper():7} {suite.name:<24} {duration:7.3f}s", flush=True)
        if status == "failed":
            print(output.rstrip(), file=sys.stderr)
        result = dict(name=suite.name, status=status, message=message, output=output, time=duration)
        results.append(result)
        if result_callback is not None:
            result_callback(result)
        if cancelled or (status == "failed" and args.fail_fast):
            break

    elapsed = time.monotonic() - overall_started
    if args.junit:
        write_junit(args.junit, results, elapsed)
        print(f"JUnit: {args.junit}", flush=True)
    passed = sum(item["status"] == "passed" for item in results)
    failed = sum(item["status"] == "failed" for item in results)
    print(f"Overte project suite: {passed} passed, {failed} failed ({elapsed:.2f}s)", flush=True)
    return 128 + cancelled[0] if cancelled else 1 if failed else 0


def main() -> int:
    args = arguments()
    try:
        suites = select(args)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if args.list:
        for suite in suites:
            print(f"{suite.name:<24} {suite.layer}")
        return 0
    cancelled = []

    def interrupted(signum, _frame):
        if not cancelled:
            cancelled.append(signum)

    previous = {signum: signal.signal(signum, interrupted)
                for signum in (signal.SIGINT, signal.SIGTERM)}
    try:
        return run_suites(args, suites, cancelled)
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


if __name__ == "__main__":
    raise SystemExit(main())
