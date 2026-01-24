from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()


class BusinessProfileDoSProtectionTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword123',
            email='test@example.com',
            user_type=User.UserType.GUEST
        )
        self.url = '/api/v1/users/me/business/'

    def test_no_profile_returns_404_instead_of_creating_empty(self):
        """
        Test that accessing the business profile endpoint without a profile
        returns 404 instead of securely creating an empty profile (which caused DoS).
        """
        self.client.force_authenticate(user=self.user)

        # Accessing business profile
        response = self.client.get(self.url)

        # Should return 404 Not Found
        # Note: Before fix, this returns 200 and creates a profile with empty INN
        if response.status_code == status.HTTP_200_OK:
            # Check if it created the bad profile
            profile = BusinessProfile.objects.filter(user=self.user).first()
            if profile and profile.inn == '':
                self.fail("VULNERABILITY: Endpoint created a BusinessProfile with empty INN, exposing DoS risk.")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # Ensure no profile was created
        self.assertFalse(BusinessProfile.objects.filter(user=self.user).exists())

    def test_dos_prevention(self):
        """
        Simulate multiple users to ensure no IntegrityError (DoS).
        """
        user_b = User.objects.create_user(username='user_b', password='password123')

        # User A (self.user) accesses
        self.client.force_authenticate(user=self.user)
        response_a = self.client.get(self.url)

        # User B accesses
        self.client.force_authenticate(user=user_b)
        response_b = self.client.get(self.url)

        # Both should be 404 (after fix) or at least not 500
        self.assertNotEqual(response_a.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertNotEqual(response_b.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
