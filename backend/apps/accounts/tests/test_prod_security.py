from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.test import override_settings

User = get_user_model()

@override_settings(DEBUG=False)
class ProductionSecurityTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='produser',
            password='testpassword123',
            email='prod@example.com',
            user_type=User.UserType.GUEST
        )
        self.url = '/api/v1/auth/verify-inn/'

    def test_mock_inn_disabled_in_production(self):
        """
        Security Test: Verify that mock INN verification is DISABLED in production.
        """
        self.client.force_authenticate(user=self.user)

        # Use the known mock INN that works in dev
        mock_inn = '123456789'

        data = {'inn': mock_inn}
        response = self.client.post(self.url, data)

        # In production, this should FAIL (501 Not Implemented or 403 Forbidden)
        # It should NOT return 200 OK
        self.assertNotEqual(response.status_code, status.HTTP_200_OK,
                           "Mock verification succeeded in production environment! (VULNERABILITY)")

        # Ideally it returns 501 since the real service isn't connected
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)

        # User should NOT be upgraded
        self.user.refresh_from_db()
        self.assertNotEqual(self.user.user_type, User.UserType.BUSINESS)
