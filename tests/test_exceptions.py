import tests.conftest
"""Tests for exception handling and business error raising."""

import unittest
from unittest.mock import patch, MagicMock
from regos_django import RegosClient
from regos_django.exceptions import RegosAPIError, RegosConfigurationError


class TestExceptions(unittest.TestCase):

    def test_missing_configuration_raises_error(self):
        with self.assertRaises(RegosConfigurationError):
            RegosClient(connected_integration_id="")

    @patch("httpx.AsyncClient.post")
    def test_business_error_raises_regos_api_error(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        # Business error with ok=False
        mock_response.content = b'{"ok": false, "error": 1002, "description": "Item not found"}'
        mock_post.return_value = mock_response

        client = RegosClient(connected_integration_id="test_key_123")
        with self.assertRaises(RegosAPIError) as ctx:
            client.references.item.get({"limit": 1})

        err = ctx.exception
        self.assertEqual(err.code, 1002)
        self.assertEqual(err.description, "Item not found")


if __name__ == "__main__":
    unittest.main()
