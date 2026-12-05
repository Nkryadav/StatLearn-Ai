"""
Quick integration test — verifies all major pages respond correctly.
Run with: python test_routes.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'statlearn_ai.settings')
sys.path.insert(0, r'c:\Users\ACER\OneDrive\Desktop\DjangoProject')
django.setup()

# Allow Django test client's default host
from django.conf import settings
if 'testserver' not in settings.ALLOWED_HOSTS:
    settings.ALLOWED_HOSTS.append('testserver')

from django.test import Client
from django.contrib.auth import get_user_model

User = get_user_model()

client = Client()

# --- Public routes ---
PUBLIC_ROUTES = [
    ('/', 200),
    ('/accounts/login/', 200),
    ('/accounts/register/', 200),
]

# --- Auth-required routes (learner) ---
AUTH_ROUTES = [
    ('/dashboard/', 200),
    ('/competencies/', 200),
    ('/competencies/gap-analysis/', 200),
    ('/competencies/assessments/', 200),
    ('/learning/', 200),
    ('/learning/my-courses/', 200),
    ('/learning/recommendations/', 200),
    ('/learning/roadmap/', 200),
    ('/assessments/', 200),
    ('/assessments/generate/', 200),
    ('/assessments/history/', 200),
    ('/documents/', 200),
    ('/documents/upload/', 200),
    ('/chatbot/', 200),
    ('/igot/', 200),
    ('/analytics/', 200),
    ('/accounts/profile/', 200),
]

# --- Admin-only routes ---
ADMIN_ROUTES = [
    ('/analytics/admin/', 200),
    ('/dashboard/admin/', 200),
]

PASS = 0
FAIL = 0

def test(label, routes, user=None):
    global PASS, FAIL
    if user:
        client.force_login(user)
    for path, expected in routes:
        resp = client.get(path, follow=True)
        status = resp.status_code
        ok = status == expected
        icon = '[OK]' if ok else '[FAIL]'
        print(f"  {icon} {path} => {status} (expected {expected})")
        if ok:
            PASS += 1
        else:
            FAIL += 1

print("\n=== StatLearn AI Route Tests ===\n")

print("Public Routes:")
test("public", PUBLIC_ROUTES)

try:
    learner = User.objects.get(username='learner1')
    print("\nLearner Routes:")
    test("learner", AUTH_ROUTES, user=learner)
except User.DoesNotExist:
    print("  [SKIP] learner1 not found — run load_sample_data first")

try:
    admin = User.objects.get(username='admin')
    print("\nAdmin Routes:")
    test("admin", ADMIN_ROUTES, user=admin)
except User.DoesNotExist:
    print("  [SKIP] admin not found")

print(f"\n=== Results: {PASS} passed, {FAIL} failed ===\n")
sys.exit(0 if FAIL == 0 else 1)
