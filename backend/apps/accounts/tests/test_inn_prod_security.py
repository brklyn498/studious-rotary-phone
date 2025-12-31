from rest_framework.test import APITestCase, override_settings
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

@override_settings(DEBUG=False)
class INNVerificationProductionSecurityTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='prodhacker',
            password='password123',
            email='hacker@example.com',
            user_type=User.UserType.GUEST
        )
        self.url = '/api/v1/auth/verify-inn/'

    def test_mock_inn_blocked_in_production(self):
        """
        Security Test: In production (DEBUG=False), mock INNs should NOT be accepted.
        The system should either try the real API (fail) or return 503.
        It definitely should NOT return the mock data.
        """
        self.client.force_authenticate(user=self.user)

        # Use the KNOWN mock INN that works in dev
        mock_inn = '123456789'

        data = {'inn': mock_inn}
        response = self.client.post(self.url, data)

        # In a secure system, this should fail in production because mock data is disabled
        # Currently, we expect this to FAIL (i.e. it returns 200 OK because of the vulnerability)

        # If the vulnerability exists, status code will be 200
        if response.status_code == status.HTTP_200_OK:
            self.fail("SECURITY VULNERABILITY: Mock INN verification is active in production mode!")

        # We expect 503 Service Unavailable as per the fix
        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertEqual(response.data['error'], 'Soliq.uz API verification is not configured in production yet.')
