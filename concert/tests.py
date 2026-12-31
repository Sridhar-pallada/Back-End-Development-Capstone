
from unittest.mock import Mock, patch

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from concert.models import Concert


class ConcertWebsiteTests(TestCase):

    def test_home_page(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)

    @patch("concert.views.req.get")
    def test_songs_page(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = [
            {"id": 1, "title": "Test Song", "lyrics": "Test lyrics"}
        ]
        mock_get.return_value = mock_response

        response = self.client.get(reverse("songs"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Song")
        mock_get.assert_called_once()

    @patch("concert.views.req.get")
    def test_photos_page(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = [
            {
                "id": 1,
                "pic_url": "https://example.com/photo.jpg",
                "event_country": "India",
                "event_state": "Telangana",
                "event_city": "Hyderabad",
                "event_date": "12/31/2026",
            }
        ]
        mock_get.return_value = mock_response

        response = self.client.get(reverse("photos"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hyderabad")
        mock_get.assert_called_once()

    def test_login_page(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)

    def test_signup_page(self):
        response = self.client.get(reverse("signup"))
        self.assertEqual(response.status_code, 200)

    def test_concerts_page(self):
        Concert.objects.create(
            concert_name="Test Concert",
            duration=3,
            city="Hyderabad",
            date="2026-12-31",
        )

        response = self.client.get(reverse("concerts"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Concert")

    def test_concert_detail_requires_login(self):
        concert = Concert.objects.create(
            concert_name="Test Concert",
            duration=3,
            city="Hyderabad",
            date="2026-12-31",
        )

        response = self.client.get(
            reverse("concert_detail", args=[concert.id])
        )

        self.assertRedirects(response, reverse("login"))
