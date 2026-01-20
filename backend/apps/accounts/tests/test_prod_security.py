from django.test import override_settings
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

class ProductionSecurityTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='prodtestuser',
            password='testpassword123',
            email='prodtest@example.com',
            user_type=User.UserType.GUEST
        )
        self.url = '/api/v1/auth/verify-inn/'

    @override_settings(DEBUG=False)
    def test_mock_verification_disabled_in_production(self):
        """
        Security Test: Verify that mock INN verification is disabled when DEBUG=False.
        Attempts to use the mock INN should result in 501 Not Implemented
        (or at least not success) in production environment.
        """
        self.client.force_authenticate(user=self.user)

        # Use the KNOWN mock INN that works in dev
        valid_inn = '123456789'
        data = {'inn': valid_inn}

        # In production, this should NOT return 200 OK
        # It should ideally return 501 Not Implemented because the real API isn't there
        response = self.client.post(self.url, data)

        # Assert that it fails securely
        self.assertNotEqual(response.status_code, status.HTTP_200_OK,
                           "Security Vulnerability: Mock verification allowed in production mode!")

        # We expect 501 since the feature is effectively disabled
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)

        # User should NOT be upgraded
        self.user.refresh_from_db()
        self.assertNotEqual(self.user.user_type, User.UserType.BUSINESS)
