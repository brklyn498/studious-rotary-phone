from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

class BusinessProfileDoS(APITestCase):
    def test_no_auto_creation_of_empty_profile(self):
        """
        Ensure accessing BusinessProfileView does NOT auto-create a profile with empty INN.
        It should return 404 if the profile does not exist.
        """
        # Create User 1
        user1 = User.objects.create_user(username='user1', password='password123')
        self.client.force_authenticate(user=user1)

        # User 1 accesses business profile -> Should return 404
        url = '/api/v1/users/me/business/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # Create User 2
        user2 = User.objects.create_user(username='user2', password='password123')
        self.client.force_authenticate(user=user2)

        # User 2 accesses business profile -> Should return 404 (NOT IntegrityError)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # Verify no empty profiles created in DB
        self.assertFalse(BusinessProfile.objects.filter(inn='').exists())

    def test_verification_flow_is_secure(self):
        """
        Ensure that the correct flow (verify-inn -> get profile) works.
        """
         # Create User 1
        user1 = User.objects.create_user(username='user1', password='password123')
        self.client.force_authenticate(user=user1)

        # Verify INN
        verify_url = '/api/v1/auth/verify-inn/'
        # Use a mock INN that exists in the mock logic (see views.py)
        data = {'inn': '123456789'}
        response = self.client.post(verify_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Now get profile
        url = '/api/v1/users/me/business/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['inn'], '123456789')
