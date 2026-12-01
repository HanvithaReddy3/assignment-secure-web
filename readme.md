# AuctionArena — Secure Online Auction System

A Django web application for running online auctions with two roles (Admin and Bidder) and a focus on secure development practices. Built as the CA project for Secure Web Development (NCI, 2026).

- **Repository:** <add public GitHub URL here>
- **Video Demo:** <add unlisted YouTube URL here>
- **Author:** <Your Name> — <Student ID>

---

## Overview

AuctionArena lets users register, top up credits, browse live auctions, and place bids. Admins manage auction items, monitor bids, and view registered members. Security is treated as a first-class concern: authentication, authorization, session handling, input validation, and injection resistance are implemented and tested.

---

## Features and Security Objectives

**Functional**
- User registration and login with unique username/email validation
- Role-based dashboards (Admin vs Bidder)
- Admin: full CRUD on auction items with image upload
- Admin: view all bids and registered members
- User: browse active auctions, search by name, place bids
- User: add credits to wallet, view own bids and won items
- Live USD→EUR conversion on the bid page

**Security**
- Passwords hashed with PBKDF2 (`make_password`)
- CSRF protection on all state-changing forms
- Session cookie HttpOnly with expiry
- Role-based authorization via custom `@staff_required` decorator
- IDOR prevention — bid views filter by `request.user.id`
- SQL injection prevention — ORM only, no raw SQL
- XSS prevention — Django template auto-escaping
- Bid validation — start price, highest bid, credit balance

---

## Project Structure

auction_arena/ Django project settings and root urls
auction_app/
admin.py Model admin registration
forms.py Signup ModelForm with clean_* validators
models.py UserModel, ItemModel, BidModel
views.py Class-based views for all pages
urls.py URL routes
templates/ HTML templates
migrations/ Schema migrations
tests/
test_functional.py Functional tests (signup, CRUD, bidding, roles)
test_security_auth.py
test_security_access.py
test_security_sqli.py
test_security_xss.py
run_all_tests.py Test runner with coverage
run_sast.py SAST runner (bandit)
FINDINGS.md SAST review notes
SECURITY_TESTING.md Security test narrative
sast/ Generated SAST reports
manage.py
requirements.txt




---

## Setup and Installation

```bash
git clone <repo-url>
cd auction_arena
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Unix:
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver


Usage
URL	Purpose
/signup/	Create account
/login/	Sign in (staff → admin dashboard, users → auctions)
/all_auctions/	Browse and bid on live auctions
/add_credits/	Top up wallet
/user_all_bids/	View your bids and wins
/auctions_list/	Admin: manage items
/admin_all_bids/	Admin: monitor all bids
/users_list/	Admin: registered members
Security Improvements
Requirement	Status
Password hashing (PBKDF2)	Implemented
CSRF protection	Implemented (Django default)
Session management	Implemented (HttpOnly, expiry)
Role-based authorization	Implemented (staff_required)
IDOR prevention	Implemented (per-user filtering)
SQL injection prevention	Implemented (ORM only)
XSS prevention	Implemented (auto-escaping)
Input validation	Implemented (forms + view logic)
Auditing / logging	Partial (Django default request logging)
Login rate limiting	Not implemented — documented as future work


esting Process
Functional tests (pytest):

bash
python tests/run_all_tests.py
Covers registration, login, role separation, item CRUD, bid rules, and injection payload rejection. Coverage summary written to tests/coverage_summary.txt.

Static Application Security Testing (bandit):

bash
python tests/run_sast.py
Result: 0 issues across 653 lines of code (tests/sast/bandit_report.txt).

Security feature tests — documented in tests/SECURITY_TESTING.md:

Password hashing verified against the database

Authorization — non-staff users blocked from admin views

SQL injection — payloads in login/search rejected without data loss

XSS — script payloads escaped in rendered HTML

CSRF — POST without token returns 403

Technologies
Backend: Django 4.2 (Python 3.10+)

Database: SQLite (development)

Frontend: HTML5, CSS3, Django Template Language

Testing: pytest, pytest-django, coverage

SAST: bandit

References
Django 4.2 Documentation — https://docs.djangoproject.com/en/4.2/

OWASP Top 10 (2021) — https://owasp.org/www-project-top-ten/

Bandit — https://bandit.readthedocs.io/

pytest-django — https://pytest-django.readthedocs.io/