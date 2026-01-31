from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

class RegistrationIntegrityTest(APITestCase):
    def test_duplicate_inn_registration_fails_gracefully(self):
        """
        Test that registering with an INN that is already in use returns 400,
        not 500 IntegrityError.
        """
        # 1. Create first user with INN
        user1_data = {
            'username': 'user1',
            'email': 'user1@example.com',
            'password': 'password123',
            'password_confirm': 'password123',
            'user_type': 'business',
            'company_name': 'Company 1',
            'inn': '111111111'
        }
        response = self.client.post('/api/v1/auth/register/', user1_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Verify user1 has profile
        self.assertTrue(BusinessProfile.objects.filter(inn='111111111').exists())

        # 2. Try to register user2 with SAME INN
        user2_data = {
            'username': 'user2',
            'email': 'user2@example.com',
            'password': 'password123',
            'password_confirm': 'password123',
            'user_type': 'business',
            'company_name': 'Company 2',
            'inn': '111111111' # Duplicate
        }
        response = self.client.post('/api/v1/auth/register/', user2_data)

        # 3. Assert we get 400 Bad Request (Validation Error)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('inn', response.data)
