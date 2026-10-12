# PROTOCOL.md — retail-audit-calc
## Реестр изменений, задач и архитектурных решений

---

## 📊 ТЕКУЩИЙ СТАТУС СИСТЕМЫ
- **Скрипты аудита и закупок (Sessions 4-5):** ✅ СТАБИЛЬНЫ. Единый матчер, логирование, обработка тестовых префиксов работают корректно.
- **Агент «Пивной сомелье» (Session 6):** ✅ ЗАКРЫТО. MVP запущен и полностью отлажен. Инфраструктура (Ollama, Dify KB) настроена, промт стабилизирован, галлюцинации и ошибки retrieval устранены.

---

## 🚀 СЕССИЯ 6: Запуск и отладка MVP агента «Пивной сомелье» (2026-10-07)

### ✅ Выполненные задачи:
1. **Нормализация данных:** Исправлен баг в `normalize_beer_kb.py` (кириллический regex для «дрожжи», схлопывание множественных пробелов, новые опечатки, добавление синоним-тегов для улучшения retrieval).
2. **Форматирование для Dify:** Конвертация `beer_kb_normalized.csv` в `beer_kb_for_dify.txt` с использованием уникального разделителя `\n\n===\n\n` для предотвращения разрыва описаний при чанкинге.
3. **Инфраструктура эмбеддингов:** Установлен и настроен локальный Ollama (`bge-m3`). Настроен доступ Dify к хост-машине через `http://<IP_сервера>:11434` (решена проблема `Connection refused` в Docker).
4. **База знаний (Dify):** Успешно создан датасет. 
   - Настройки: Custom chunking, Separator `\n\n===\n\n`, Max length 2000, Overlap 0.
   - Результат: Ровно 34 цельных чанка, каждый начинается с «Позиция: ...» и содержит скрытые теги для поиска.
5. **Создание и отладка агента:** Развернут как **Chatbot** в Dify Studio.
   - Retrieval: Hybrid search, Top-K: 10, Score threshold: 0.3, Weights: 0.7/0.3.
   - Модель: DeepSeek V4.1 Flash, Temperature: 0.3.
   - **Критическая настройка:** `Thinking Mode` отключен (False).
   - **Промт-инжиниринг:** Внедрены жёсткие правила маппинга названий, анти-инъекции, абсолютный запрет на перенос числовых значений (IBU/плотность) между сортами, правило прямого вердикта при отсутствии позиции и обязательные «хуки» для вовлечения.

---

## 🔄 СЕССИЯ 5: Синхронизация скилла и документация (2026-10-05)

### ✅ Закрытые задачи:
- **FIX-05:** Нормализация названий разливного пива (5 согласованных правил + бонус применены обёрткой в `normalizer.py`).
- **IMP-02:** Синхронизация канонизации пива. `canonicalize_beer` определена только в `normalizer.py`, дублирование логики устранено.
- **FIX-01:** Исправлена опечатка MIME-типа `adjpplication/json` → `application/json`.
- **FIX-03:** Единый страховой коэффициент 1.15 в `seller_order.py` и `buyer_audit.py`.
- **FIX-04:** Аргументы CLI пробрасываются через `main.py`.
- **IMP-01:** Общий код вынесен в `scripts/utils.py`; дубли из `seller_order.py` и `buyer_check.py` удалены.
- **IMP-05:** `send_google_log()` переведена на неблокирующий `threading.Thread(daemon=True)`.
- **B22:** Логирование сетевых аудитов (`NETWORK_AUDIT`).

### 👑 РЕШЕНИЯ ВЛАДЕЛЬЦА (АРХИТЕКТУРНЫЕ):
1. **Ревизия решения по дампам:** `sales.xlsx`, `sales_g2.xlsx`, `catalog.xlsx`, `catalog_g2.xlsx` **остаются в репозитории** по явному решению владельца. Они используются для тестовых прогонов в песочницах и не содержат конфиденциальных данных.
2. **Синхронизация скилла Dify и GitHub:** Папка `retail-audit-calc/` в GitHub полностью синхронизирована с рабочим экспортом скилла Dify. Осознанные исключения (хранятся только в GitHub): `PROTOCOL.md`, `beer_kb_normalized.csv`, `schema_beer_kb.md`, `scripts/normalize_beer_kb.py`, папка `docs/`.
3. **Урок инцидента с diff-заголовками:** Файлы заливаются в Dify и GitHub только чистым полным текстом. После каждой заливки обязательны проверки `head -1` и `py_compile`.
4. **Урок инцидента с повреждёнными вложениями:** Файлы, скопированные из чата через буфер обмена, повреждаются каналом. **Источник правды для заливки — ТОЛЬКО raw-файл с GitHub или побайтово верифицированная песочница кодера.**

---

## 📜 СЕССИЯ 4: Аудит и исправления (2026-09-30)

### ✅ Выполненные задачи (выжимка):
- **B07-B10:** Блоки KROT/KB для детства, полные названия в балласте, ROT_BLACKLIST по подстроке, логирование «справка по позиции».
- **B11 / B11-LOG / B11-TEST:** Нормализация магазинов в `get_agent_usage`, тестовые запросы с префиксом `тест_` не логируются и корректно ищут данные.
- **B13 / B13-LOG:** Отключение дублирующего workflow `log_store_order`, переход на Python-скрипты.
- **B14 / B14-TEST:** Heredoc → `--items` в `buyer_check.py`, фикс снятия префикса `тест_`.
- **B15-B20:** Нормализация граммовок, одна позиция = одна строка в ротации, пороги балласта, гарантия минимума 10 позиций в SP, фикс опечатки SHTMENKO.
- **I01:** Создан единый модуль `scripts/normalizer.py`.
- **P-EDIT / T-SELLER-V2:** Обновлены все 14 промтов продавцов и промт закупщика.

### 📁 Структура файлов (актуальная):
```text
retail-audit-calc/
├── PROTOCOL.md
├── catalog.xlsx / catalog_g2.xlsx
├── sales.xlsx / sales_g2.xlsx
├── main.py
└── scripts/
    ├── normalizer.py      ← Единый модуль нормализации
    ├── utils.py           ← Общие утилиты (матчинг, логи, загрузка данных)
    ├── seller_order.py    ← Аудит заказа точки
    ├── buyer_check.py     ← Проверка списка позиций
    └── buyer_audit.py     ← Сквозной аудит сети

⚠️ Известные проблемы (приняты как есть):
Опечатка в источнике: в catalog.xlsx (G1) группа «Детство» записана как «Детсво». Regex ловит это, правка в 1С опциональна.
Косметическое расхождение округления: Сумма MATCH по всем магазинам может отличаться от P| аудита на ~0.003 из-за округления до 2 знаков на промежуточных шагах. Не является блокером.
📥 БЭКЛОГ И ОТЛОЖЕННЫЕ РЕШЕНИЯ
ID
Задача / Решение
Статус
Комментарий
B12
Токен вебхука
❌ ПРОПУЩЕНО
Базовая защита POST-запроса отложена по решению пользователя.
FIX-02
Секреты в ENV
⏳ ОТЛОЖЕНО
Webhook URL/токены пока в коде, перенос в os.getenv отложен.
B21
Стратегические позиции
📋 ПЛАН
Добавить логику стратегических позиций для пива и закусок.
EDGE-02
Изоляция стекла в --item
📋 ПЛАН
Команда --item сейчас может ловить стеклянную «Мораву Деситка». Требуется фильтрация.
DOC-01
Оптимизация buyer_audit
📋 ПЛАН
Добавить явное логирование аудитов сети (категория Закупщик: аудит сети).
Дата последней фиксации: 2026-10-07
Ответственный: Владелец проекта + AI-ассистент


# PROTOCOL.md — операционный протокол проекта «Dify + агенты ритейла» (ПК «Канцлеръ»)
# Дата актуализации: 2026-10-12. Статус: боевой сервер difyretail.ru работает.
# Вход в контекст в новом чате: прислать этот файл + фраза «работаем по протоколу».
# Устойчивые правила и паспорт домена — в 00_INSTRUCTION_FULL.md (не дублируются здесь).
# Полные команды установки — INSTALL_RUNBOOK.md; здесь — операционная суть и чек-лист.

## 1. ИНФРАСТРУКТУРА (текущее состояние)
- Dify 1.17.1: https://difyretail.ru (Reg.ru, 185.182.110.5). HTTPS Let's Encrypt; nginx из compose держит 80/443; renew-hook = restart nginx.
- Docker: /etc/docker/daemon.json = dns 77.88.8.8, 77.88.8.1 (+8.8.8.8 резерв), mtu 1400. Без этого контейнеры не видят Marketplace.
- Ollama на хосте: OLLAMA_HOST=0.0.0.0, модель bge-m3. В Dify: Base URL http://172.17.0.1:11434 (строго http), context 8192.
- Модели Dify: deepseek-chat (temp 0.3, thinking off) + bge-m3 (embedding); системные модели назначены. Провайдеры = только плагины.
- FI-сервер 144.31.66.195: VPN-хаб (Amnezia xray/awg, x-ui, WARP, nginx) — НЕ ТРОГАТЬ, ufw не включать. Рядом стоит difyproxy.service (3proxy 0.9.4, порт 8888, auth none) — прокси для PyPI.
- PyPI для плагинов: pip-config/pip.conf (index-url tuna.tsinghua + proxy=http://144.31.66.195:8888), примонтирован в plugin_daemon через override.
- Песочница агентов: кастомный образ dify-local-sandbox-custom:1.17.1 (Dockerfile.local_sandbox: pandas+openpyxl системно, USER root→dify).
- docker-compose.override.yml (состав фиксирован, менять только через cat+мердж): plugin_daemon (mounts pip.conf) + local_sandbox (build/image).

## 2. РЕЕСТР БАГОВ (сессия миграции 2026-10-11/12)
| ID | Симптом | Причина | Фикс | Статус |
|---|---|---|---|---|
| BUG-01 | curl из контейнеров виснет; install плагинов «Reached maximum retries (3)» | Google DNS недоступен из RU | daemon.json: dns Яндекс + mtu 1400; restart docker | RESOLVED |
| BUG-02 | DeepSeek plugin: failed to install dependencies (files.pythonhosted.org timeout) | PyPI заблокирован для контейнеров | pip.conf: tuna + proxy FI; mount в plugin_daemon | RESOLVED |
| BUG-03 | 401 invalid api key при сохранении DeepSeek | мёртвый/скомпрометированный ключ | проверка curl -H Bearer …/v1/models; перевыпуск | RESOLVED (см. RISK-02) |
| BUG-04 | 3proxy crash-loop на FI | пакета нет в Ubuntu 24.04; директива timeout неизвестна в 0.9.4; Type=forking+daemon | .deb с GitHub releases; конфиг БЕЗ timeout; Type=simple; difyproxy.service | RESOLVED |
| BUG-05 | CONNECT через 3proxy: 403/407 при auth iponly | не установлена (VERIFY: подозрение ACL/IPv6) | auth none | RESOLVED с риском RISK-01 |
| BUG-06 | autossh -L туннель: порты не слушаются | подход нерабочий (SSH-авторизация в сервис-контексте) | отказ от подхода | WON'T FIX |
| BUG-07 | local_sandbox: ModuleNotFoundError pandas; pip внутри не работает | сеть sandbox изолирована by design | кастомный образ dify-local-sandbox-custom | RESOLVED |
| BUG-08 | pandas в образе есть, import падает | --user ушёл в /root/.local, runtime-юзер dify | установка системно (без --user) | RESOLVED |
| BUG-09 | ЗАКУПКИ 500; в api: Dify Agent HTTP 502, тело «Host Not Found or connection failed» (страница 3proxy) | глобальный HTTP_PROXY в .env → agent_backend слал внутренние вызовы через FI-прокси | прокси-переменные удалены из .env; прокси только в pip.conf; recreate api/worker/worker_beat/agent_backend/plugin_daemon | RESOLVED |
| BUG-10 | mixed content в консоли (пред. сессия) | http-URL в CONSOLE_API_URL/FILES_URL | https-URL в .env | RESOLVED |

## 3. РИСКИ (открытые)
| ID | Риск | Действие | Статус |
|---|---|---|---|
| RISK-01 | 3proxy auth none = открытый прокси на 8888 | iptables allow только 185.182.110.5 + iptables-persistent; ретест curl -x | OPEN |
| RISK-02 | ключ DeepSeek светился в чате/терминале | перевыпустить в кабинете, обновить в Dify, проверить curl-ом | OPEN |
| RISK-03 | формат ответа ЗАКУПКИ после фикса 502 не сверен с паспортом §3 | прогнать «покажи продажи куриные крылья энгельса»: заголовок «Продажи за 30 дней по всем 14 магазинам сети:», блоки «Запрошенные позиции:» (вариации с цифрами) и «Продажи по магазинам:» по убыванию | VERIFY |
| RISK-04 | автопродление сертификата не подтверждено | systemctl list-timers | grep certbot; renew-hook в /etc/letsencrypt/cli.ini | VERIFY |
| RISK-05 | бэкапы не систематизированы | фаза 9 ранбука: pg_dump + storage + .env + override + Dockerfile + pip.conf + daemon.json | OPEN |

## 4. РЕШЕНИЯ (фиксированы, отмене не подлежат)
- R1: Глобальный HTTP_PROXY/HTTPS_PROXY в .env Dify ЗАПРЕЩЁН (ломает agent_backend, BUG-09). Прокси — только точечно: pip.conf; будущий telegram-worker.
- R2: Зависимости local_sandbox — только пересборкой образа; runtime pip и --user запрещены.
- R3: На любом новом сервере daemon.json (dns Яндекс, mtu 1400) ДО первого compose up.
- R4: docker-compose.override.yml менять только через cat + ручной мердж.
- R5: Ollama в Dify — http://172.17.0.1:11434, bge-m3 context 8192.
- R6: Провайдеры Dify 1.17 — только плагины; .env-переменные провайдеров не работают.
- R7: PyPI — только через pip.conf (tuna + proxy FI).
- R8: VPN-схему FI не трогать; ufw на FI не включать.
- R9: Заливка файлов в Dify/GitHub — только raw с GitHub; после заливки проверки §8 (head -1, py_compile, grep dunder).

## 5. БОЕВЫЕ КОНФИГУРАЦИИ
- База Beer_Knowledge_Base: 34 сегмента (1 позиция = 1 чанк); чанкинг: separator `\n\n===\n\n`, max 2000, overlap 0; High Quality, embedding bge-m3; retrieval: hybrid, веса 0.7/0.3, Top K 10, порог 0.3 ВКЛ, rerank выкл.
- «Пивной сомелье»: опубликован; vision off, thinking off, temp 0.3; контекст = Beer_Knowledge_Base; 4 приёмочных теста пройдены 10-11 (безалкогольное / IBU / отказ по ценам / prompt-injection).
- ЗАКУПКИ: скилл retail-audit-calc загружен (14 файлов, xlsx включительно) и прикреплён; 502 устранён; публикация — после контроля RISK-03.
- Агенты 14 магазинов: НЕ импортированы (план).

## 6. ПЛАН (следующая сессия)
1. Контроль RISK-03 → публикация ЗАКУПКИ.
2. Импорт 14 агентов магазинов (Import DSL, raw GitHub) + тесты.
3. RISK-01 (iptables для 3proxy), RISK-02 (ключ), RISK-04 (certbot), RISK-05 (бэкапы).
4. Telegram-бот: прокси FI точечно только у telegram-worker (R1).
5. Коммит PROTOCOL.md + INSTALL_RUNBOOK.md в GitHub.

## 7. АНТИ-ШАГИ (не повторять при переезде и настройке)
global proxy в .env; .env-переменные провайдеров; https:// для Ollama; runtime pip и --user в local_sandbox; перезапись override без cat; директивы 3proxy новее 0.9.4 (timeout); ufw enable на FI; nslookup в контейнерах (нет); marketplace download-url API (404); autossh-туннели; ключи и выгрузки в чат; вложения из чата как источник заливки.

## 8. МИГРАЦИОННЫЙ ЧЕК-ЛИСТ (сжатая суть INSTALL_RUNBOOK.md)
0. FI: difyproxy жив? (systemctl status difyproxy; ss -tlnp | grep 8888). Мёртв — Приложение B ранбука (.deb 0.9.4, без timeout, Type=simple).
1. ОС + docker; daemon.json (dns+mtu) ДО compose up; restart docker.
2. Ollama: install.sh; override OLLAMA_HOST=0.0.0.0; pull bge-m3.
3. Dify 1.17.1: clone; .env (SECRET_KEY, все URL = https://домен); compose up -d; дождаться healthy.
4. HTTPS: stop nginx → certbot certonly --standalone → start nginx; подводка certs по образцу рабочего сервера; renew-hook.
5. pip.conf + Dockerfile.local_sandbox + override (мердж!) → build → recreate → DEPS_OK.
6. Плагины Ollama+DeepSeek; модели (http! 8192; ключ через curl-проверку); системные модели.
7. База знаний: raw beer_kb_for_dify.txt; чанкинг и retrieval по §5; контроль 34 сегмента.
8. Агенты: сомелье (4 теста) → publish; ЗАКУПКИ (скилл 14 файлов, тест формата) → publish; 14 магазинов.
9. Бэкап: pg_dump + storage + конфиги (список RISK-05) → приватный репо/офлайн.