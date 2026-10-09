import tests.conftest
"""Tests for asynchronous AsyncRegosClient."""

import unittest
from unittest.mock import patch, MagicMock
from regos_django import AsyncRegosClient
from regos_django.schemas import models


class TestAsyncRegosClient(unittest.IsolatedAsyncioTestCase):

    @patch("httpx.AsyncClient.post")
    async def test_item_get_async(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b'{"ok": true, "result": [{"id": 2, "name": "Async Item"}], "total": 1}'
        mock_post.return_value = mock_response

        client = AsyncRegosClient(connected_integration_id="test_key_123")
        res = await client.references.item.get({"limit": 5})

        self.assertIsInstance(res, models.ItemRegosOffsettedArrayResult)
        self.assertTrue(res.ok)
        self.assertEqual(res.result[0].name, "Async Item")
        await client.aclose()


if __name__ == "__main__":
    unittest.main()
