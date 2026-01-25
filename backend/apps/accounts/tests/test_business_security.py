from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()


class BusinessSecurityTests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        self.profile_url = '/api/v1/users/me/business/'
        self.register_url = '/api/v1/auth/register/'

    def test_business_profile_dos_prevention(self):
        """
        Verify that accessing BusinessProfileView without a profile
        does NOT create an invalid profile and returns 404.
        """
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # Ensure no profile created
        self.assertFalse(BusinessProfile.objects.filter(user=self.user1).exists())

        # Check second user
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(BusinessProfile.objects.filter(user=self.user2).exists())

    def test_registration_duplicate_inn_validation(self):
        """
        Verify that registering with a duplicate INN returns a 400 error,
        not a 500 integrity error.
        """
        # Register User A
        data1 = {
            'username': 'biz1',
            'password': 'password123',
            'password_confirm': 'password123',
            'user_type': 'business',
            'inn': '123456789',
            'company_name': 'Biz One'
        }
        response1 = self.client.post(self.register_url, data1)
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)

        # Register User B with same INN
        data2 = {
            'username': 'biz2',
            'password': 'password123',
            'password_confirm': 'password123',
            'user_type': 'business',
            'inn': '123456789', # Same INN
            'company_name': 'Biz Two'
        }
        response2 = self.client.post(self.register_url, data2)

        # Should be 400 Bad Request
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('inn', response2.data)
        self.assertEqual(str(response2.data['inn'][0]), 'Пользователь с таким ИНН уже зарегистрирован.')
