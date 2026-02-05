from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from apps.accounts.models import BusinessProfile

User = get_user_model()

class BusinessProfileDoSTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        self.client = APIClient()

    def test_duplicate_empty_inn_dos(self):
        """
        Test that accessing BusinessProfileView for two users without profiles
        does NOT cause an IntegrityError due to duplicate empty INNs.
        """
        # User 1 accesses their business profile (should not exist)
        self.client.force_authenticate(user=self.user1)
        response1 = self.client.get('/api/v1/users/me/business/')

        # Should be 404 because profile doesn't exist yet
        self.assertEqual(response1.status_code, status.HTTP_404_NOT_FOUND)

        # User 2 accesses their business profile (should not exist)
        self.client.force_authenticate(user=self.user2)
        response2 = self.client.get('/api/v1/users/me/business/')

        # Should be 404 because profile doesn't exist yet
        self.assertEqual(response2.status_code, status.HTTP_404_NOT_FOUND)

        # No IntegrityError should be raised, and no profiles should be created with empty INN
        self.assertEqual(BusinessProfile.objects.count(), 0)
