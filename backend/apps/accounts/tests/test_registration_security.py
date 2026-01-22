from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

class RegistrationSecurityTest(APITestCase):
    def setUp(self):
        self.register_url = '/api/v1/auth/register/'

        # Create an existing business user
        self.existing_user = User.objects.create_user(
            username='existing_biz',
            password='password123',
            email='biz@example.com',
            user_type=User.UserType.BUSINESS,
            phone='+998901234567'
        )
        self.existing_inn = '123456789'
        BusinessProfile.objects.create(
            user=self.existing_user,
            inn=self.existing_inn,
            company_name='Existing Corp',
            legal_address='Street 1'
        )

    def test_duplicate_inn_registration_fails_gracefully(self):
        """
        Security Test: Registering with an existing INN should return 400, not 500.
        """
        data = {
            'username': 'new_biz_user',
            'password': 'password123',
            'password_confirm': 'password123',
            'user_type': User.UserType.BUSINESS,
            'company_name': 'New Corp',
            'inn': self.existing_inn, # Duplicate INN
            'email': 'new@example.com',
            'phone': '+998909876543'
        }

        # This will raise IntegrityError and result in 500 if not handled
        response = self.client.post(self.register_url, data)

        # We expect 400 Bad Request with a specific error message
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('inn', response.data)
        self.assertEqual(str(response.data['inn'][0]), 'Пользователь с таким ИНН уже существует.')
