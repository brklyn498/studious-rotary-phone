from django.test import override_settings
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

@override_settings(DEBUG=False)
class ProductionSecurityTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='prod_test_user',
            password='password123',
            user_type=User.UserType.GUEST
        )
        self.url = '/api/v1/auth/verify-inn/'

    def test_mock_verification_disabled_in_production(self):
        """
        Security: Mock verification must be disabled when DEBUG=False.
        Attempts to use mock INNs should result in 501 Not Implemented
        or similar error, not successful verification.
        """
        self.client.force_authenticate(user=self.user)

        # Use a KNOWN mock INN that works in DEV
        valid_inn = '123456789'
        data = {'inn': valid_inn}

        response = self.client.post(self.url, data)

        # In production, this should fail.
        # We expect 501 Not Implemented because the real service isn't there
        # and the mock should be disabled.
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)
        self.assertEqual(response.data.get('error'), 'Сервис верификации недоступен в production режиме')
