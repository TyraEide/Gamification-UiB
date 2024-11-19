"""
WSGI config for badgeadmin project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'badgeadmin.settings')

def application(environ, start_response):
    os.environ['AUTHTOKEN'] = environ.get('AUTHTOKEN', None)
    os.environ['COURSE_ID'] = environ.get('COURSE_ID', None)
    return get_wsgi_application()(environ, start_response)
