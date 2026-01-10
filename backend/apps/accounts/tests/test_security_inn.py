from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.test import override_settings
from django.conf import settings
from apps.accounts.models import BusinessProfile

User = get_user_model()


class INNVerificationSecurityTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword123',
            email='test@example.com',
            user_type=User.UserType.GUEST
        )
        self.url = '/api/v1/auth/verify-inn/'

    @override_settings(DEBUG=True, MIDDLEWARE=[m for m in settings.MIDDLEWARE if m != 'debug_toolbar.middleware.DebugToolbarMiddleware'])
    def test_random_inn_rejected(self):
        """
        Security Test: Verify that random INNs are rejected.
        """
        self.client.force_authenticate(user=self.user)

        # Use a random INN that is NOT in the hardcoded list
        random_inn = '555555555'

        data = {'inn': random_inn}
        response = self.client.post(self.url, data)

        # Should be rejected now
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['error'], 'ИНН не найден в системе Soliq.uz')

        # User should NOT be upgraded
        self.user.refresh_from_db()
        self.assertNotEqual(self.user.user_type, User.UserType.BUSINESS)

        # No profile should be created (or at least not verified/linked if we look at db)
        # The view uses update_or_create only if mock_response is not None.
        self.assertFalse(BusinessProfile.objects.filter(user=self.user).exists())

    @override_settings(DEBUG=True, MIDDLEWARE=[m for m in settings.MIDDLEWARE if m != 'debug_toolbar.middleware.DebugToolbarMiddleware'])
    def test_valid_mock_inn_accepted(self):
        """
        Functional Test: Verify that the specific mock INNs still work.
        """
        self.client.force_authenticate(user=self.user)

        # Use a KNOWN mock INN
        valid_inn = '123456789'

        data = {'inn': valid_inn}
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Верификация успешна!')

        # User should be upgraded
        self.user.refresh_from_db()
        self.assertEqual(self.user.user_type, User.UserType.BUSINESS)

        # Profile should exist and be correct
        profile = BusinessProfile.objects.get(user=self.user)
        self.assertEqual(profile.inn, valid_inn)
        self.assertEqual(profile.company_name, 'ООО "АгроТех Ферма"')

    @override_settings(DEBUG=False)
    def test_mock_inn_rejected_in_production(self):
        """
        Security Test: Verify that mock INNs are REJECTED in Production.
        """
        self.client.force_authenticate(user=self.user)

        # Use a KNOWN mock INN
        valid_inn = '123456789'

        data = {'inn': valid_inn}
        response = self.client.post(self.url, data)

        # Should be 503 Service Unavailable
        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertEqual(response.data['error'], 'Сервис верификации временно недоступен.')
