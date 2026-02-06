
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from apps.accounts.models import User, BusinessProfile

class BusinessProfileDoSProtectionTest(TestCase):
    """
    Test suite to ensure BusinessProfileView does not succumb to DoS vulnerabilities
    related to default unique values.
    """

    def setUp(self):
        self.client = APIClient()
        self.user_a = User.objects.create_user(
            username='user_a',
            password='testpassword123',
            user_type=User.UserType.BUSINESS
        )
        self.user_b = User.objects.create_user(
            username='user_b',
            password='testpassword123',
            user_type=User.UserType.BUSINESS
        )
        self.url = '/api/v1/users/me/business/'

    def test_concurrent_access_no_profile(self):
        """
        Ensure that multiple users accessing the business profile endpoint
        without having a profile do not cause IntegrityErrors (DoS).
        They should both get 404.
        """
        # User A requests profile
        self.client.force_authenticate(user=self.user_a)
        response_a = self.client.get(self.url)

        self.assertEqual(response_a.status_code, status.HTTP_404_NOT_FOUND)

        # User B requests profile
        self.client.force_authenticate(user=self.user_b)
        response_b = self.client.get(self.url)

        self.assertEqual(response_b.status_code, status.HTTP_404_NOT_FOUND)

        # Verify no profiles were created with empty INNs
        self.assertEqual(BusinessProfile.objects.count(), 0)

    def test_access_existing_profile(self):
        """
        Ensure users with valid profiles can access them.
        """
        # Create a valid profile for User A
        BusinessProfile.objects.create(
            user=self.user_a,
            inn='123456789',
            company_name='Test Company',
            legal_address='Test Address'
        )

        self.client.force_authenticate(user=self.user_a)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['inn'], '123456789')
