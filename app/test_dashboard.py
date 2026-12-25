import os
import unittest
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest


class Irrigation(unittest.TestCase):
    def setUp(self):
        os.environ["DASH_PASSWORD"] = "testing-local-only"
        self.app = AppTest.from_file("app.py", default_timeout=120)
        self.app.session_state["signed"] = True
        self.app.run()
        self.assertFalse(self.app.exception)

    def metrics(self):
        self.assertFalse(self.app.exception)
        return {m.label: m.value for m in self.app.metric}

    def test_sensor_fault_overrides_manual_on(self):
        self.app.radio[0].set_value("On").run()
        self.assertEqual(self.metrics()["Litres"], "5")
        self.app.checkbox[0].check().run()
        self.assertTrue(self.app.error)
        self.assertEqual(self.metrics()["Status"], "Sensor fault")
        self.assertNotIn("Litres", self.metrics())

    def test_crop_and_rain_scheduling(self):
        self.app.slider[2].set_value(12).run()
        self.assertEqual(self.metrics()["Status"], "Water")
        self.app.selectbox[0].select("Potato").run()
        self.assertEqual(self.metrics()["Target"], "18")
        self.app.number_input[0].set_value(6.0).run()
        self.assertEqual(self.metrics()["Status"], "Hold")
        self.app.radio[0].set_value("On").run()
        self.assertEqual(self.metrics()["Status"], "Water")
        self.app.radio[0].set_value("Off").run()
        self.assertEqual(self.metrics()["Litres"], "0")

    def test_forecast_response(self):
        response = Mock()
        response.json.return_value = {"daily": {"precipitation_sum": [8.5]}}
        with patch("requests.get", return_value=response):
            next(b for b in self.app.button if "forecast" in b.label).click().run()
        self.assertEqual(self.metrics()["Rain"], "8.5")
        self.assertEqual(self.metrics()["Status"], "Hold")

