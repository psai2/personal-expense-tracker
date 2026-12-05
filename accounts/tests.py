from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse


class AuthenticationTests(TestCase):

    def setUp(self):
        self.username = 'test_student'
        self.password = 'StudentPass@123'

        self.user = User.objects.create_user(
            username=self.username,
            password=self.password
        )

    def test_user_registration(self):
      response = self.client.post(reverse('signup'), {
        'username': 'new_student',
        'password1': 'BlueMountain@8492',
        'password2': 'BlueMountain@8492'
    })

      self.assertRedirects(response, reverse('login'))

      self.assertTrue(
        User.objects.filter(username='new_student').exists()
    )

    def test_duplicate_username(self):
        response = self.client.post(reverse('signup'), {
            'username': self.username,
            'password1': self.password,
            'password2': self.password
        })

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            User.objects.filter(username=self.username).count(),
            1
        )

    def test_password_mismatch(self):
        response = self.client.post(reverse('signup'), {
            'username': 'another_student',
            'password1': 'StudentPass@123',
            'password2': 'DifferentPass@456'
        })

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            User.objects.filter(
                username='another_student'
            ).exists()
        )

    def test_valid_login(self):
        response = self.client.post(reverse('login'), {
            'username': self.username,
            'password': self.password
        })

        self.assertRedirects(response, reverse('dashboard'))

        self.assertEqual(
            self.client.session.get('_auth_user_id'),
            str(self.user.id)
        )

    def test_invalid_login(self):
        response = self.client.post(reverse('login'), {
            'username': self.username,
            'password': 'WrongPassword'
        })

        self.assertEqual(response.status_code, 200)

        self.assertIsNone(
            self.client.session.get('_auth_user_id')
        )

    def test_anonymous_dashboard_access(self):
        response = self.client.get(reverse('dashboard'))

        self.assertRedirects(
            response,
            reverse('login') + '?next=/dashboard/'
        )

    def test_authenticated_dashboard_access(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.username)

    def test_logout(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('home'))

        self.assertIsNone(
            self.client.session.get('_auth_user_id')
        )

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 302)

    def test_logout_get_not_allowed(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('logout'))

        self.assertEqual(response.status_code, 405)

    def test_csrf_protection(self):
        client = Client(enforce_csrf_checks=True)

        response = client.post(reverse('login'), {
            'username': self.username,
            'password': self.password
        })

        self.assertEqual(response.status_code, 403)

        client.force_login(self.user)

        response = client.post(reverse('logout'))

        self.assertEqual(response.status_code, 403)

        self.assertIsNotNone(
            client.session.get('_auth_user_id')
        )

        client.get(reverse('dashboard'))

        token = client.cookies['csrftoken'].value

        response = client.post(reverse('logout'), {
            'csrfmiddlewaretoken': token
        })

        self.assertEqual(response.status_code, 302)

        self.assertIsNone(
            client.session.get('_auth_user_id')
        )