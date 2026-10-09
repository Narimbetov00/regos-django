import tests.conftest
"""Tests for synchronous RegosClient."""

import unittest
from unittest.mock import patch, MagicMock
from regos_django import RegosClient, regos_client
from regos_django.schemas import models


class TestSyncRegosClient(unittest.TestCase):

    @patch("httpx.AsyncClient.post")
    def test_item_get_sync(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b'{"ok": true, "result": [{"id": 1, "name": "Test Item", "code": "001"}], "total": 1}'
        mock_post.return_value = mock_response

        client = RegosClient(connected_integration_id="test_key_123")
        res = client.references.item.get({"limit": 10})

        self.assertIsInstance(res, models.ItemRegosOffsettedArrayResult)
        self.assertTrue(res.ok)
        self.assertEqual(len(res.result), 1)
        self.assertEqual(res.result[0].name, "Test Item")

    @patch("httpx.AsyncClient.post")
    def test_doc_order_delivery_add_full(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b'{"ok": true, "result": {"new_id": 999}}'
        mock_post.return_value = mock_response

        client = RegosClient(connected_integration_id="test_key_123")
        res = client.docs.doc_order_delivery.add_full({
            "retail_customer_id": 12,
            "items": [{"item_id": 1, "quantity": 2, "price": 10000}],
        })

        self.assertTrue(res.ok)
        self.assertEqual(res.result.new_id, 999)

    @patch("httpx.AsyncClient.post")
    def test_batch_run_sync(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b'{"ok": true, "result": {"responses": [{"ok": true, "result": []}]}}'
        mock_post.return_value = mock_response

        client = RegosClient(connected_integration_id="test_key_123")
        res = client.batch.run({"operations": [{"path": "Item/Get", "data": {"limit": 1}}]})

        self.assertTrue(res.ok)

    @patch("httpx.AsyncClient.post")
    def test_lazy_regos_client_proxy(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b'{"ok": true, "result": [{"id": 42, "name": "Proxy Item"}], "total": 1}'
        mock_post.return_value = mock_response

        res = regos_client.references.item.get({"limit": 1})
        self.assertTrue(res.ok)
        self.assertEqual(res.result[0].id, 42)


if __name__ == "__main__":
    unittest.main()
