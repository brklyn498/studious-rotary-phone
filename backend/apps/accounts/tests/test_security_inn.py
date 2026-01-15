from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.test import override_settings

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

    @override_settings(
        DEBUG=True,
        MIDDLEWARE=[
            'django.middleware.security.SecurityMiddleware',
            'corsheaders.middleware.CorsMiddleware',
            'django.contrib.sessions.middleware.SessionMiddleware',
            'django.middleware.locale.LocaleMiddleware',
            'django.middleware.common.CommonMiddleware',
            'django.middleware.csrf.CsrfViewMiddleware',
            'django.contrib.auth.middleware.AuthenticationMiddleware',
            'django.contrib.messages.middleware.MessageMiddleware',
            'django.middleware.clickjacking.XFrameOptionsMiddleware',
        ]
    )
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
        from apps.accounts.models import BusinessProfile
        self.assertFalse(BusinessProfile.objects.filter(user=self.user).exists())

    @override_settings(
        DEBUG=True,
        MIDDLEWARE=[
            'django.middleware.security.SecurityMiddleware',
            'corsheaders.middleware.CorsMiddleware',
            'django.contrib.sessions.middleware.SessionMiddleware',
            'django.middleware.locale.LocaleMiddleware',
            'django.middleware.common.CommonMiddleware',
            'django.middleware.csrf.CsrfViewMiddleware',
            'django.contrib.auth.middleware.AuthenticationMiddleware',
            'django.contrib.messages.middleware.MessageMiddleware',
            'django.middleware.clickjacking.XFrameOptionsMiddleware',
        ]
    )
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
        from apps.accounts.models import BusinessProfile
        profile = BusinessProfile.objects.get(user=self.user)
        self.assertEqual(profile.inn, valid_inn)
        self.assertEqual(profile.company_name, 'ООО "АгроТех Ферма"')
