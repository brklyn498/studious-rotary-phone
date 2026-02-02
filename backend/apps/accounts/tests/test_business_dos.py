from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.db.utils import IntegrityError
from apps.accounts.models import BusinessProfile

User = get_user_model()

class BusinessProfileDoSTest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password', user_type='business')
        self.user2 = User.objects.create_user(username='user2', password='password', user_type='business')
        self.url = '/api/v1/users/me/business/'

    def test_concurrent_empty_inn_creation_dos_fixed(self):
        """
        Test that accessing the business profile endpoint without a profile
        now returns 404 (Not Found) instead of trying to create an empty one.
        This prevents the DoS vulnerability where multiple users collide on empty INN.
        """
        # User 1 accesses the endpoint
        self.client.force_authenticate(user=self.user1)
        response1 = self.client.get(self.url)

        # Expect 404 because profile doesn't exist and we stopped auto-creating it
        self.assertEqual(response1.status_code, status.HTTP_404_NOT_FOUND)

        # User 2 accesses the endpoint
        self.client.force_authenticate(user=self.user2)
        response2 = self.client.get(self.url)

        # Expect 404 for User 2 as well
        self.assertEqual(response2.status_code, status.HTTP_404_NOT_FOUND)

        # Verify no profiles were created with empty INN
        self.assertFalse(BusinessProfile.objects.filter(inn='').exists())
