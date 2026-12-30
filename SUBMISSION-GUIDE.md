# IBM Django final project: assessment feature

This work starts with IBM Developer Skills Network's Apache-2.0-licensed public starter:
https://github.com/ibm-developer-skills-network/tfjzl-final-cloud-app-with-database
at commit 185b62358f6f6c4ac4d076158ce25d5b4dfc4236.
The original course, enrollment, instructor, learner, lessons, login, registration, and routing are retained. The assessment components are new. The starter used the singular template filename; the plural course_details_bootstrap.html is now the active template to match the submission rubric, with a compatibility alias.

## Run on your computer
Python 3.10 or newer:
```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --demo-users
python manage.py runserver
```
Open http://127.0.0.1:8000/onlinecourse/ or http://127.0.0.1:8000/admin/.
Demo-only credentials: demo_admin / DemoAdmin-Local-2026!; demo_learner / DemoLearner-Local-2026!. Never expose these credentials on a deployed app. For genuine testing use your own unique local accounts. The mock exam answers are: A database row; Template; python manage.py createsuperuser. The starter's passing threshold is above 80%.

Run `python manage.py test` and `python manage.py check`. Updated the starter dependencies to Django 5.2 and Pillow versions compatible with today's Python. Bootstrap 4.6.2 supplied locally with license. The app is configured for local development, not public deployment.

## Publish on GitHub
Create an empty public repository on your account, e.g. ibm-django-final-project. Open the extracted root folder containing manage.py in a terminal, then:
```bash
git init
git add .
git commit -m "Implement online course assessment based on IBM starter"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ibm-django-final-project.git
git push -u origin main
```
Do not remove the IBM license. Replace YOUR_USERNAME. Do not upload your local database or virtual environment.
Alternatively, upload the contents using GitHub's Add file / Upload files UI, preserving folder paths.

## Submission mapping
| Task | File / evidence |
|---|---|
| 1 | onlinecourse/models.py |
| 2 | onlinecourse/admin.py |
| 3 | screenshots/03-admin-site.png |
| 4 | onlinecourse/templates/onlinecourse/course_details_bootstrap.html |
| 5 | onlinecourse/views.py |
| 6 | onlinecourse/urls.py |
| 7 | screenshots/07-final.png |

For tasks 1, 2, 4, 5, 6, copy the GitHub file URL (not a local path, zip or repository homepage) e.g. https://github.com/YOUR_USERNAME/ibm-django-final-project/blob/main/onlinecourse/models.py.
For tasks 3 and 7 upload the matching genuine screenshot or reproduce it from your own run. To reproduce, seed the demo and start the server, then in another terminal install playwright (`python -m pip install playwright`, `python -m playwright install chromium`) and run `python scripts/capture_demo.py`.

Exact grading key and private lab instructions were unavailable because the supplied link redirected to Skills Network's public homepage. Review the code, understand the changes, confirm that your course permits AI assistance, and follow the honor code before submitting. No course submission has been performed and no grade is guaranteed.
