"""
WSGI config for badgeadmin project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'badgeadmin.settings')
os.environ['AUTHTOKEN'] = os.environ.get('AUTHTOKEN')
os.environ['COURSE_ID'] = os.environ.get('COURSE_ID')
application = get_wsgi_application()