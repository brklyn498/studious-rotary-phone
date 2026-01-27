from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

class BusinessProfileDoSTest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            password='testpassword123',
            user_type=User.UserType.BUSINESS
        )
        self.user2 = User.objects.create_user(
            username='user2',
            password='testpassword123',
            user_type=User.UserType.BUSINESS
        )
        self.url = '/api/v1/users/me/business/'

    def test_concurrent_empty_profiles_dos_prevention(self):
        """
        Test that multiple unverified users accessing the business profile endpoint
        get 404 Not Found instead of causing IntegrityError DoS.
        """
        # User 1 accesses profile -> should get 404 (not verified yet)
        self.client.force_authenticate(user=self.user1)
        response1 = self.client.get(self.url)
        self.assertEqual(response1.status_code, status.HTTP_404_NOT_FOUND)

        # Verify user1 has NO profile
        self.assertFalse(BusinessProfile.objects.filter(user=self.user1).exists())

        # User 2 accesses profile -> should get 404
        self.client.force_authenticate(user=self.user2)
        response2 = self.client.get(self.url)
        self.assertEqual(response2.status_code, status.HTTP_404_NOT_FOUND)

        # Verify user2 has NO profile
        self.assertFalse(BusinessProfile.objects.filter(user=self.user2).exists())
