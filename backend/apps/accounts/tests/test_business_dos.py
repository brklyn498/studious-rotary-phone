from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

class BusinessProfileDoSTest(APITestCase):
    def test_concurrent_profile_access_dos(self):
        """
        Test that accessing the business profile endpoint by multiple users
        does NOT cause IntegrityError due to default empty INN.
        """
        # Create User 1
        user1 = User.objects.create_user(
            username='user1',
            password='password123',
            user_type=User.UserType.BUSINESS
        )

        # Create User 2
        user2 = User.objects.create_user(
            username='user2',
            password='password123',
            user_type=User.UserType.BUSINESS
        )

        # User 1 accesses profile
        self.client.force_authenticate(user=user1)
        response1 = self.client.get('/api/v1/users/me/business/')

        # New behavior: Returns 404 if profile doesn't exist (no implicit creation)
        self.assertEqual(response1.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(BusinessProfile.objects.filter(user=user1).exists())

        # User 2 accesses profile
        self.client.force_authenticate(user=user2)
        response2 = self.client.get('/api/v1/users/me/business/')

        # Should also be 404, not 500
        self.assertEqual(response2.status_code, status.HTTP_404_NOT_FOUND)
