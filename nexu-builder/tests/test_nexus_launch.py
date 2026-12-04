import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "nexus-os"))
import nexus_launch


class LaunchEntryTests(unittest.TestCase):
    def test_requires_systemctl(self):
        with mock.patch.object(nexus_launch.shutil, "which", return_value=None):
            self.assertEqual(nexus_launch.main([]), 1)

    def test_no_open_returns_after_successful_start(self):
        with (
            mock.patch.object(nexus_launch.shutil, "which", return_value="/bin/systemctl"),
            mock.patch.object(
                nexus_launch, "start_services", return_value=(0, None)
            ) as start,
            mock.patch.object(nexus_launch, "wait_for_endpoint") as wait,
            mock.patch.object(nexus_launch.webbrowser, "open") as browser,
        ):
            self.assertEqual(nexus_launch.main(["--no-open"]), 0)
        start.assert_called_once_with()
        wait.assert_not_called()
        browser.assert_not_called()

    def test_opens_browser_after_health_checks(self):
        with (
            mock.patch.object(nexus_launch.shutil, "which", return_value="/bin/systemctl"),
            mock.patch.object(nexus_launch, "start_services", return_value=(0, None)),
            mock.patch.object(
                nexus_launch, "wait_for_endpoint", return_value=True
            ) as wait,
            mock.patch.object(
                nexus_launch.webbrowser, "open", return_value=True
            ) as browser,
        ):
            self.assertEqual(nexus_launch.main([]), 0)
        self.assertEqual(wait.call_count, len(nexus_launch.HEALTH_ENDPOINTS))
        browser.assert_called_once_with(nexus_launch.UI_URL)

    def test_returns_service_exit_code_on_start_failure(self):
        with (
            mock.patch.object(nexus_launch.shutil, "which", return_value="/bin/systemctl"),
            mock.patch.object(
                nexus_launch,
                "start_services",
                return_value=(5, "Failed to start nexus-server.service: boom"),
            ),
        ):
            self.assertEqual(nexus_launch.main([]), 5)

    def test_fails_when_services_never_become_healthy(self):
        with (
            mock.patch.object(nexus_launch.shutil, "which", return_value="/bin/systemctl"),
            mock.patch.object(nexus_launch, "start_services", return_value=(0, None)),
            mock.patch.object(nexus_launch, "wait_for_endpoint", return_value=False),
        ):
            self.assertEqual(nexus_launch.main([]), 1)

    def test_fails_when_browser_cannot_open(self):
        with (
            mock.patch.object(nexus_launch.shutil, "which", return_value="/bin/systemctl"),
            mock.patch.object(nexus_launch, "start_services", return_value=(0, None)),
            mock.patch.object(nexus_launch, "wait_for_endpoint", return_value=True),
            mock.patch.object(nexus_launch.webbrowser, "open", return_value=False),
        ):
            self.assertEqual(nexus_launch.main([]), 1)

    def test_unknown_arguments_still_exit(self):
        with self.assertRaises(SystemExit):
            nexus_launch.main(["--bogus"])


if __name__ == "__main__":
    unittest.main()
