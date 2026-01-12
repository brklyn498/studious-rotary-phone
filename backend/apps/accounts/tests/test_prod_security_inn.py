from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.test import override_settings

User = get_user_model()

class INNVerificationProductionSecurityTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='prodhacker',
            password='testpassword123',
            email='hacker@example.com',
            user_type=User.UserType.GUEST
        )
        self.url = '/api/v1/auth/verify-inn/'

    @override_settings(DEBUG=False)
    def test_mock_inn_rejected_in_production(self):
        """
        Security Test: Verify that even known mock INNs are rejected when DEBUG=False.
        This simulates a production environment where the mock logic should be disabled.
        """
        self.client.force_authenticate(user=self.user)

        # Use a KNOWN mock INN that works in dev
        valid_inn = '123456789'

        data = {'inn': valid_inn}
        response = self.client.post(self.url, data)

        # If the vulnerability exists, this will return 200 OK
        # We want it to fail (e.g., 501 Not Implemented or 403 Forbidden or 400 Bad Request)
        # For now, let's assert it returns 501 because the real API is not implemented

        if response.status_code == status.HTTP_200_OK:
            self.fail("Security Vulnerability: Mock verification logic is active in production (DEBUG=False)!")

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
