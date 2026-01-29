from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import BusinessProfile

User = get_user_model()

class BusinessDoSTest(APITestCase):
    def setUp(self):
        # Create a user with a business profile
        self.user1 = User.objects.create_user(
            username='user1',
            password='password123',
            email='user1@example.com',
            user_type=User.UserType.BUSINESS
        )
        self.inn1 = '123456789'
        self.profile1 = BusinessProfile.objects.create(
            user=self.user1,
            inn=self.inn1,
            company_name='Company 1',
            legal_address='Address 1'
        )

        # Create users for DoS test
        self.user2 = User.objects.create_user(
            username='user2',
            password='password123',
            email='user2@example.com',
            user_type=User.UserType.GUEST
        )
        self.user3 = User.objects.create_user(
            username='user3',
            password='password123',
            email='user3@example.com',
            user_type=User.UserType.GUEST
        )

    def test_duplicate_inn_registration(self):
        """
        Test that registering with an existing INN returns 400, not 500.
        """
        data = {
            'username': 'newuser',
            'password': 'password123',
            'password_confirm': 'password123',
            'email': 'newuser@example.com',
            'user_type': User.UserType.BUSINESS,
            'inn': self.inn1, # Already exists
            'company_name': 'New Company'
        }

        url = '/api/v1/auth/register/'
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('inn', response.data)
        # Verify no 500 happened

    def test_business_profile_view_empty_dos(self):
        """
        Test that multiple users accessing profile view without verified profile
        does NOT cause IntegrityError (DoS) via empty INN creation.
        """
        url = '/api/v1/users/me/business/'

        # User 2 accesses
        self.client.force_authenticate(user=self.user2)
        response1 = self.client.get(url)

        # User 3 accesses
        self.client.force_authenticate(user=self.user3)
        response2 = self.client.get(url)

        # Assertions for FIX:
        self.assertEqual(response1.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response2.status_code, status.HTTP_404_NOT_FOUND)
