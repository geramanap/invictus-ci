# Invictus CI — учебный проект для ПР №14 (CI/CD и непрерывное тестирование)

Модель сайта и приложения сети фитнес-клубов Invictus: проверка телефона, абонементы и промокод,
баллы лояльности, запись на занятия, небольшое Flask-приложение (`/health`, `/api/plans`, `/api/quote`).

## Структура
- `invictus/` — код приложения; `tests/` — 35 модульных тестов (pytest)
- `requirements.txt`, `requirements-dev.txt` — зависимости
- `.github/workflows/ci.yml` — конвейер GitHub Actions (Build → Test → Analysis → Quality Gate → Deploy → Notification)
- `ci/` — скрипты конвейера: `run_pipeline.py` (локальный запуск тех же этапов), `quality_gate.py`, `deploy.py`, `notify.py`
- `scenario/test_pricing_BROKEN.py` — тест с намеренной ошибкой для демонстрации красного конвейера
- `evidence/` — журналы моих локальных запусков (4 запуска) и отчёты

## Локальный запуск конвейера
```
pip install -r requirements-dev.txt
python ci/run_pipeline.py
```
(на Windows PowerShell команда та же; нужен установленный git, чтобы этап Git показал коммит)

## Настоящий запуск в GitHub Actions
```
git init
git add .
git commit -m "Начальная версия проекта"
git branch -M main
git remote add origin https://github.com/<ваш_логин>/invictus-ci.git
git push -u origin main
```
Вкладка Actions → запуск «Invictus CI/CD» должен быть зелёным.

Красный запуск (намеренная ошибка в тесте):
```
copy scenario\test_pricing_BROKEN.py tests\test_pricing.py
git add .
git commit -m "Намеренная ошибка в тесте промокода"
git push
```
Исправление:
```
git revert HEAD --no-edit
git push
```

## SonarCloud (необязательно)
Файл `sonar-project.properties` подготовлен; для подключения нужна регистрация на sonarcloud.io и токен `SONAR_TOKEN`.
