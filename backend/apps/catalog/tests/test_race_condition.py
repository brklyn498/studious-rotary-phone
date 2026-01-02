"""
Tests for product view count race condition fix.
"""

from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from apps.catalog.models import Product, Category, Brand

class ProductViewCountTest(APITestCase):
    """
    Test case to verify view count increment logic.
    Note: We cannot reliably test race conditions with SQLite (database locked errors),
    so we verify the logic correctness (increment happens) and rely on
    code review for the F() expression usage (which is standard Django practice).
    """

    def setUp(self):
        self.category = Category.objects.create(
            name_ru='Тракторы',
            slug='tractors'
        )
        self.brand = Brand.objects.create(
            name='YTO',
            slug='yto',
            country='China'
        )
        self.product = Product.objects.create(
            sku='YTO-X904',
            slug='yto-x904',
            name_ru='Трактор YTO X904',
            category=self.category,
            brand=self.brand,
            base_price_usd=25000.00,
            view_count=0
        )
        self.url = reverse('product-detail', kwargs={'slug': self.product.slug})

    def test_view_count_increment(self):
        """Test that view count increments correctly."""
        # First request
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.product.refresh_from_db()
        self.assertEqual(self.product.view_count, 1)

        # Second request
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.product.refresh_from_db()
        self.assertEqual(self.product.view_count, 2)
