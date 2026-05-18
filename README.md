# Ethica

A Django web application for sharing and discovering medical ethics resources — films, theatre, literary texts, clinical cases, and ethics news. Submitted content goes through an editorial review before being published to the community.

---

## Running the project

### First time setup

```bash
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python manage.py migrate
venv/bin/python manage.py runserver
```

### Every time after

```bash
venv/bin/python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser.

---

## Migrations

Migrations keep the database schema in sync with the models defined in `tasks/models.py`. You need to run them whenever the models change.

### What the commands do

| Command | What it does |
|---|---|
| `manage.py makemigrations` | Detects changes to `models.py` and generates a new migration file in `tasks/migrations/` |
| `manage.py migrate` | Applies all pending migration files to the database (creates or alters tables) |

**Always run `makemigrations` first, then `migrate`.** The migration file is the written record of the change; `migrate` executes it.

### When to run them

- **First time setup** — `migrate` creates all tables from scratch.
- **After pulling changes** — if someone else added a model field, their migration file will be in the repo. Run `migrate` to apply it.
- **After editing `models.py` yourself** — run `makemigrations` to generate the file, then `migrate` to apply it.

### Example: adding a field

```bash
# 1. Edit tasks/models.py — add the field to the model class
# 2. Generate the migration
venv/bin/python manage.py makemigrations

# 3. Apply it to the database
venv/bin/python manage.py migrate
```

Django will ask for a default value if the new field is not nullable — provide one or add `null=True, blank=True` to the field definition first.

### Migration files in this project

| File | What it added |
|---|---|
| `0001_initial.py` | Created the `Category` and `Post` tables |
| `0002_comment.py` | Added the `Comment` table |
| `0003_post_rejection_reason.py` | Added `rejection_reason` column to `Post` |
| `0004_userprofile.py` | Added the `UserProfile` table |
| `0005_post_handled_by.py` | Added `handled_by` foreign key to `Post` |
| `0006_alter_post_content.py` | Made the `content` field on `Post` optional |

Never delete migration files or edit them manually — Django uses them to track what has already been applied to the database.

---

## Default credentials

| Role      | Username | Password  |
|-----------|----------|-----------|
| Admin     | admin    | admin123  |
| Editor    | editor   | editor123 |
| User      | janedoe  | jane123   |
| User      | johndoe  | john123   |

---

## Pages

| URL                               | Access      | Description                                        |
|-----------------------------------|-------------|----------------------------------------------------|
| `/`                               | Everyone    | Home — recent posts and stats                      |
| `/posts/`                         | Everyone    | Browse and search approved posts                   |
| `/posts/<id>/`                    | Everyone    | Full post page with comments                       |
| `/posts/create/`                  | Users       | Submit a new post for review                       |
| `/register/`                      | Guests      | Create an account                                  |
| `/login/`                         | Guests      | Sign in                                            |
| `/profile/`                       | Users       | Settings — your posts, account info, password, bio |
| `/users/<username>/`              | Everyone    | Public profile of any member                       |
| `/editor/`                        | Editors & Admin | Review queue — approve or reject posts         |
| `/accounts/`                      | Admin only  | Admin — manage user accounts                       |
| `/accounts/posts/`                | Admin only  | Admin — manage all posts                           |
| `/accounts/categories/`           | Admin only  | Admin — manage categories                          |
| `/accounts/comments/`             | Admin only  | Admin — moderate comments                          |
| `/admin/`                         | Admin only  | Django built-in admin panel                        |

---

## User roles

| Role    | Can do                                                                                   |
|---------|------------------------------------------------------------------------------------------|
| Guest   | Browse and read posts, view public profiles                                              |
| User    | Everything above + submit posts, comment, manage profile, settings, bio                  |
| Editor  | Access review queue (Pending / Approved / Rejected tabs), own settings — cannot submit posts or comment |
| Admin   | Full site admin panel + review queue access, own settings — cannot submit posts or comment |

- **Editors** are Django `is_staff` users (`is_superuser = False`).
- **Admins** are Django `is_superuser` users.
- Editors see only the posts **they personally** approved or rejected in their Approved/Rejected tabs. All editors share the Pending queue.
- Posts and comments by editors or admins are hidden from all public pages — only visible to that user on their own settings page.
- Public profiles of editors and admins are not accessible. If editor status is removed, their posts and comments become visible again automatically.
- Editors and admins cannot delete their own account (must be done through the admin panel) and do not have a bio field.

---

## Task distribution

This project was completed individually by:

**Lina Chine** — Student number: **64230112**

---

## AI tools usage

AI was used during development to help debug issues and assist with implementing what we learned in lectures.

---

## Tech

- **Backend:** Python 3 / Django 6
- **Database:** SQLite
- **Frontend:** HTML, CSS (custom), vanilla JavaScript
