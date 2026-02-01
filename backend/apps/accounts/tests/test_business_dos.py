from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

class BusinessProfileDoS(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username='usera',
            password='password123',
            email='usera@example.com'
        )
        self.user_b = User.objects.create_user(
            username='userb',
            password='password123',
            email='userb@example.com'
        )
        self.url = '/api/v1/users/me/business/'

    def test_concurrent_empty_profiles_dos(self):
        """
        Security Test: Ensure requests for missing business profiles
        return 404 instead of creating invalid profiles that cause DoS.
        """
        # 1. User A request
        self.client.force_authenticate(user=self.user_a)
        response_a = self.client.get(self.url)

        # Expect 404 Not Found (Correct Secure Behavior)
        self.assertEqual(response_a.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(BusinessProfile.objects.filter(user=self.user_a).exists())

        # 2. User B request
        self.client.force_authenticate(user=self.user_b)
        response_b = self.client.get(self.url)

        # Expect 404 Not Found (Correct Secure Behavior)
        # Definitely NOT 500
        self.assertEqual(response_b.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(BusinessProfile.objects.filter(user=self.user_b).exists())

        # Verify no garbage profiles exist
        self.assertEqual(BusinessProfile.objects.count(), 0)
