import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "nexus-os"))
from core import service_coordinator


class FakeResponse:
    def __init__(self, status):
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False


def stepping_clock(step=1.0):
    """A monotonic clock that advances by *step* on every call."""
    state = {"now": 0.0}

    def clock():
        state["now"] += step
        return state["now"]

    return clock


class ContractTests(unittest.TestCase):
    def test_default_services_and_endpoints(self):
        self.assertEqual(
            service_coordinator.SERVICES,
            ("nexus-server.service", "nexus-avatar.service"),
        )
        self.assertEqual(
            service_coordinator.HEALTH_ENDPOINTS,
            ("http://127.0.0.1:8765/health", "http://127.0.0.1:8766/health"),
        )
        self.assertEqual(service_coordinator.UI_URL, "http://127.0.0.1:8766/")


class StartServicesTests(unittest.TestCase):
    def test_starts_every_service_in_order(self):
        commands = []

        def run(command, **kwargs):
            commands.append(command)
            return SimpleNamespace(returncode=0, stdout="", stderr="")

        self.assertEqual(service_coordinator.start_services(run=run), (0, None))
        self.assertEqual(
            commands,
            [
                ["systemctl", "start", "nexus-server.service"],
                ["systemctl", "start", "nexus-avatar.service"],
            ],
        )

    def test_stops_at_first_failure(self):
        commands = []

        def run(command, **kwargs):
            commands.append(command)
            code = 5 if len(commands) == 1 else 0
            return SimpleNamespace(returncode=code, stdout="", stderr="unit failed\n")

        exit_code, message = service_coordinator.start_services(run=run)
        self.assertEqual(exit_code, 5)
        self.assertEqual(message, "Failed to start nexus-server.service: unit failed")
        self.assertEqual(len(commands), 1)

    def test_uses_stdout_when_stderr_is_empty(self):
        def run(command, **kwargs):
            return SimpleNamespace(returncode=3, stdout="output detail", stderr="")

        _, message = service_coordinator.start_services(run=run)
        self.assertEqual(
            message, "Failed to start nexus-server.service: output detail"
        )

    def test_requests_captured_text_output(self):
        seen = {}

        def run(command, **kwargs):
            seen.update(kwargs)
            return SimpleNamespace(returncode=0, stdout="", stderr="")

        service_coordinator.start_services(run=run)
        self.assertFalse(seen["check"])
        self.assertTrue(seen["capture_output"])
        self.assertTrue(seen["text"])


class WaitForEndpointTests(unittest.TestCase):
    URL = "http://127.0.0.1:8765/health"

    def test_returns_true_on_first_healthy_response(self):
        calls = []

        def opener(url, timeout):
            calls.append((url, timeout))
            return FakeResponse(200)

        healthy = service_coordinator.wait_for_endpoint(
            self.URL,
            timeout=5,
            opener=opener,
            sleep=lambda seconds: None,
            clock=stepping_clock(),
        )
        self.assertTrue(healthy)
        self.assertEqual(calls, [(self.URL, 1)])

    def test_retries_after_connection_errors(self):
        attempts = {"count": 0}

        def opener(url, timeout):
            attempts["count"] += 1
            if attempts["count"] < 3:
                raise OSError("connection refused")
            return FakeResponse(200)

        sleeps = []
        healthy = service_coordinator.wait_for_endpoint(
            self.URL,
            timeout=60,
            opener=opener,
            sleep=sleeps.append,
            clock=stepping_clock(step=0.0),
        )
        self.assertTrue(healthy)
        self.assertEqual(attempts["count"], 3)
        self.assertEqual(sleeps, [0.25, 0.25])

    def test_gives_up_after_timeout(self):
        def opener(url, timeout):
            raise OSError("connection refused")

        sleeps = []
        healthy = service_coordinator.wait_for_endpoint(
            self.URL,
            timeout=5,
            opener=opener,
            sleep=sleeps.append,
            clock=stepping_clock(),
        )
        self.assertFalse(healthy)
        self.assertGreaterEqual(len(sleeps), 1)

    def test_retries_non_200_responses_without_extra_sleep(self):
        statuses = iter([503, 200])
        sleeps = []
        healthy = service_coordinator.wait_for_endpoint(
            self.URL,
            timeout=10,
            opener=lambda url, timeout: FakeResponse(next(statuses)),
            sleep=sleeps.append,
            clock=stepping_clock(),
        )
        self.assertTrue(healthy)
        self.assertEqual(sleeps, [])


if __name__ == "__main__":
    unittest.main()
