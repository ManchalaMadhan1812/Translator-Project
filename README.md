<div align="center">

# Lingo Translator

### Multi-Language Translation Website

[![Django](https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)
[![JavaScript](https://img.shields.io/badge/JavaScript-ES2022-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/docs/Web/JavaScript)
[![REST API](https://img.shields.io/badge/Django_REST_API-3.18-ff1709?style=for-the-badge&logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org/)

A responsive website for translating text, creating accounts, recovering passwords, and managing translation history.

</div>

---

## Features

| Feature | Description |
|--------|-------------|
| Text Translation | Translate text between multiple supported languages |
| Language Selection | Choose source and target languages through dropdown controls |
| Phrase Dictionary | Translate common phrases with built-in phrase mappings |
| Translation Provider | Fall back to the MyMemory translation service |
| User Accounts | Register, sign in, and sign out securely |
| Password Recovery | Request and confirm password resets from the website |
| Translation History | View saved translations for the signed-in account |
| History Management | Remove individual history entries |
| Database Support | Run locally with SQLite or configure MySQL |

---

## Tech Stack

### Frontend
- HTML
- CSS
- JavaScript
- Django templates

### Backend
- Django 5.2
- Django REST Framework
- Django authentication
- SQLite or MySQL
- PyCountry
- Gunicorn and WhiteNoise

---

## Run Locally

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

Open:

```text
http://127.0.0.1:8000
```

For the static Netlify frontend, serve `web/` with any static web server.

## Netlify Deployment

The browser frontend is in `web/`. Netlify configuration is in `netlify.toml`, and `/api/*` requests are proxied through `netlify/functions/api.mjs`.

1. Deploy the Django backend separately.
2. Set `LINGO_API_URL` in Netlify to the public Django API base, for example:

```text
https://your-django-app.example.com/api
```

3. Import this repository into Netlify. The existing configuration publishes `web/`.

The Django backend must run on a persistent Python host because Netlify Functions cannot run this Django application directly.

## Testing

```powershell
python manage.py check
python manage.py test core
```

## License

Add a license file before distributing or publishing this project publicly.
