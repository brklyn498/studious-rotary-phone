from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()


class BusinessDoSProtectionTest(APITestCase):
    def setUp(self):
        # User 1
        self.user1 = User.objects.create_user(
            username='user1',
            password='testpassword123',
            email='user1@example.com',
            user_type=User.UserType.GUEST
        )

        # User 2
        self.user2 = User.objects.create_user(
            username='user2',
            password='testpassword123',
            email='user2@example.com',
            user_type=User.UserType.GUEST
        )

        self.profile_url = '/api/v1/users/me/business/'
        self.verify_url = '/api/v1/auth/verify-inn/'

    def test_concurrent_empty_profile_creation_dos(self):
        """
        Security Test:
        Verify that accessing BusinessProfileView without an existing profile
        returns 404 and does NOT create a profile with empty INN.
        This prevents DoS via IntegrityError on unique fields.
        """
        # User 1 accesses the endpoint
        self.client.force_authenticate(user=self.user1)
        response1 = self.client.get(self.profile_url)

        # Should return 404 now
        self.assertEqual(response1.status_code, status.HTTP_404_NOT_FOUND)

        # Verify no profile created
        self.assertFalse(BusinessProfile.objects.filter(user=self.user1).exists())

        # User 2 accesses the endpoint
        self.client.force_authenticate(user=self.user2)
        response2 = self.client.get(self.profile_url)

        # Should also return 404 (not 500)
        self.assertEqual(response2.status_code, status.HTTP_404_NOT_FOUND)

    def test_duplicate_inn_verification_integrity(self):
        """
        Security Test:
        Verify that two users verifying the same INN returns 409 Conflict,
        not 500 Internal Server Error (IntegrityError).
        """
        inn = '123456789' # Mock INN

        # User 1 verifies
        self.client.force_authenticate(user=self.user1)
        res1 = self.client.post(self.verify_url, {'inn': inn})
        self.assertEqual(res1.status_code, status.HTTP_200_OK)

        # User 2 verifies same INN
        self.client.force_authenticate(user=self.user2)
        res2 = self.client.post(self.verify_url, {'inn': inn})

        # Expect 409 Conflict
        self.assertEqual(res2.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(res2.data['error'], 'Этот ИНН уже зарегистрирован за другим пользователем.')
