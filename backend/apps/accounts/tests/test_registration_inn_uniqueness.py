from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

class INNUniquenessTests(APITestCase):
    def setUp(self):
        self.register_url = '/api/v1/auth/register/'
        self.user1_data = {
            'username': 'user1',
            'email': 'user1@example.com',
            'phone': '+998901234567',
            'password': 'password123',
            'password_confirm': 'password123',
            'user_type': 'business',
            'company_name': 'Company 1',
            'inn': '123456789',
        }
        self.user2_data = {
            'username': 'user2',
            'email': 'user2@example.com',
            'phone': '+998909876543',
            'password': 'password123',
            'password_confirm': 'password123',
            'user_type': 'business',
            'company_name': 'Company 2',
            'inn': '123456789',  # Same INN
        }

    def test_duplicate_inn_registration_fails_gracefully(self):
        # Register first user
        response = self.client.post(self.register_url, self.user1_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(BusinessProfile.objects.filter(inn='123456789').exists())

        # Register second user with same INN
        response = self.client.post(self.register_url, self.user2_data)

        # Should fail with 400 Bad Request, not 500 Internal Server Error
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('inn', response.data)
        self.assertEqual(str(response.data['inn'][0]), 'Этот ИНН уже зарегистрирован.')
