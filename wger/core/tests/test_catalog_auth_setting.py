# This file is part of wger Workout Manager.
#
# wger Workout Manager is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# wger Workout Manager is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License

# Django
from django.conf import settings
from django.contrib.auth.models import User

# Third Party
from rest_framework import status
from rest_framework.test import APITestCase

# wger
from wger.core.tests.base_testcase import BaseTestCase


class CatalogAuthSettingApiTestCase(BaseTestCase, APITestCase):
    """
    Verify catalog endpoint access respects AUTH_REQUIRED_CATALOG.
    """

    catalog_endpoints = (
        ('/api/v2/language/', {}),
        ('/api/v2/license/', {}),
        ('/api/v2/exerciseinfo/', {'limit': 1}),
        ('/api/v2/ingredientinfo/', {'limit': 1}),
        ('/api/v2/exercise/', {'limit': 1}),
    )

    legacy_search_endpoints = (
        ('/api/v2/exercise/search/', {'term': 'test'}),
        ('/api/v2/ingredient/search/', {'term': 'test'}),
    )

    def authenticate(self):
        self.client.force_authenticate(user=User.objects.get(username='test'))

    def settings_with_catalog_auth(self, enabled: bool):
        wger_settings = dict(settings.WGER_SETTINGS)
        wger_settings['AUTH_REQUIRED_CATALOG'] = enabled
        return self.settings(WGER_SETTINGS=wger_settings)

    def test_catalog_endpoints_are_public_when_disabled(self):
        with self.settings_with_catalog_auth(False):
            for url, params in self.catalog_endpoints + self.legacy_search_endpoints:
                response = self.client.get(url, params)
                self.assertEqual(response.status_code, status.HTTP_200_OK, msg=url)

    def test_catalog_endpoints_require_auth_when_enabled(self):
        with self.settings_with_catalog_auth(True):
            for url, params in self.catalog_endpoints + self.legacy_search_endpoints:
                self.client.force_authenticate(user=None)
                response = self.client.get(url, params)
                self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, msg=url)

                self.authenticate()
                response = self.client.get(url, params)
                self.assertEqual(response.status_code, status.HTTP_200_OK, msg=url)
