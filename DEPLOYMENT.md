# Руководство по развертыванию News Agent

## Варианты развертывания

### 1. Локальное развертывание (для тестирования)

Самый простой способ - запуск на вашем компьютере.

**Преимущества:**
- Быстрый старт
- Бесплатно
- Полный контроль

**Недостатки:**
- Компьютер должен быть включен
- Нет удаленного доступа

**Инструкции:** см. `QUICKSTART.md`

---

### 2. Развертывание на сервере (VPS)

Рекомендуется для production использования.

#### 2.1. Подготовка сервера (Ubuntu/Debian)

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python 3.9+
sudo apt install python3.9 python3-pip python3-venv -y

# Установка git
sudo apt install git -y
```

#### 2.2. Клонирование и настройка

```bash
# Клонируйте проект
cd /opt
sudo git clone <your-repo-url> news-agent
cd news-agent

# Создайте виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Создайте .env файл
sudo nano .env
# (добавьте ваши API ключи)

# Инициализируйте БД
python init_db.py
```

#### 2.3. Настройка systemd для автозапуска

Создайте файл `/etc/systemd/system/news-agent.service`:

```ini
[Unit]
Description=News Agent Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/news-agent
Environment="PATH=/opt/news-agent/venv/bin"
ExecStart=/opt/news-agent/venv/bin/python main.py --monitor --interval 3600
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Создайте файл `/etc/systemd/system/news-agent-web.service`:

```ini
[Unit]
Description=News Agent Web Interface
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/news-agent
Environment="PATH=/opt/news-agent/venv/bin"
ExecStart=/opt/news-agent/venv/bin/python web_app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Запустите сервисы:

```bash
sudo systemctl daemon-reload
sudo systemctl enable news-agent
sudo systemctl enable news-agent-web
sudo systemctl start news-agent
sudo systemctl start news-agent-web

# Проверка статуса
sudo systemctl status news-agent
sudo systemctl status news-agent-web
```

#### 2.4. Настройка Nginx (опционально)

Для доступа через доменное имя:

```nginx
# /etc/nginx/sites-available/news-agent
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Активируйте конфигурацию:

```bash
sudo ln -s /etc/nginx/sites-available/news-agent /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

### 3. Развертывание с Docker

#### 3.1. Создайте Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование приложения
COPY . .

# Инициализация БД
RUN python init_db.py

# Порт для веб-интерфейса
EXPOSE 8000

# Команда по умолчанию
CMD ["python", "main.py", "--monitor", "--interval", "3600"]
```

#### 3.2. Создайте docker-compose.yml

```yaml
version: '3.8'

services:
  news-agent:
    build: .
    container_name: news-agent
    restart: unless-stopped
    env_file:
      - .env
    volumes:
      - ./data:/app/data
    command: python main.py --monitor --interval 3600

  news-agent-web:
    build: .
    container_name: news-agent-web
    restart: unless-stopped
    env_file:
      - .env
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
    command: python web_app.py
    depends_on:
      - news-agent
```

#### 3.3. Запуск

```bash
# Сборка и запуск
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

---

### 4. Развертывание на облачных платформах

#### 4.1. Heroku

```bash
# Установите Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Создайте приложение
heroku create your-news-agent

# Добавьте переменные окружения
heroku config:set OPENAI_API_KEY=your-key
heroku config:set NEWS_API_KEY=your-key

# Создайте Procfile
echo "web: python web_app.py" > Procfile
echo "worker: python main.py --monitor --interval 3600" >> Procfile

# Деплой
git push heroku main
```

#### 4.2. AWS EC2

1. Запустите EC2 инстанс (Ubuntu)
2. Следуйте инструкциям из раздела "VPS"
3. Настройте Security Groups для порта 8000

#### 4.3. Google Cloud Run

```bash
# Создайте Dockerfile (см. выше)

# Сборка и деплой
gcloud builds submit --tag gcr.io/PROJECT-ID/news-agent
gcloud run deploy news-agent --image gcr.io/PROJECT-ID/news-agent --platform managed
```

---

## Настройка автоматического резервного копирования

### Скрипт резервного копирования

Создайте `backup.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/opt/backups/news-agent"
DATE=$(date +%Y%m%d_%H%M%S)

# Создайте директорию для бэкапов
mkdir -p $BACKUP_DIR

# Бэкап базы данных
cp /opt/news-agent/news_agent.db $BACKUP_DIR/news_agent_$DATE.db

# Удалите старые бэкапы (старше 30 дней)
find $BACKUP_DIR -name "news_agent_*.db" -mtime +30 -delete

echo "Backup completed: $BACKUP_DIR/news_agent_$DATE.db"
```

Добавьте в crontab:

```bash
# Бэкап каждый день в 2:00
0 2 * * * /opt/news-agent/backup.sh
```

---

## Мониторинг и логирование

### Настройка логирования

Добавьте в `config.py`:

```python
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/news-agent/app.log'),
        logging.StreamHandler()
    ]
)
```

### Ротация логов

Создайте `/etc/logrotate.d/news-agent`:

```
/var/log/news-agent/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
}
```

### Мониторинг с помощью cron

Создайте скрипт проверки здоровья `healthcheck.sh`:

```bash
#!/bin/bash

# Проверка работы веб-интерфейса
if curl -f http://localhost:8000 > /dev/null 2>&1; then
    echo "Web interface is running"
else
    echo "Web interface is down! Restarting..."
    sudo systemctl restart news-agent-web
fi

# Проверка работы агента
if systemctl is-active --quiet news-agent; then
    echo "Agent is running"
else
    echo "Agent is down! Restarting..."
    sudo systemctl restart news-agent
fi
```

Добавьте в crontab:

```bash
# Проверка каждые 5 минут
*/5 * * * * /opt/news-agent/healthcheck.sh
```

---

## Безопасность

### 1. Защита API ключей

```bash
# Установите правильные права на .env
chmod 600 .env
chown www-data:www-data .env
```

### 2. Настройка firewall

```bash
# Разрешите только необходимые порты
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### 3. SSL сертификат (Let's Encrypt)

```bash
# Установите certbot
sudo apt install certbot python3-certbot-nginx -y

# Получите сертификат
sudo certbot --nginx -d your-domain.com

# Автоматическое обновление
sudo certbot renew --dry-run
```

---

## Масштабирование

### Для больших объемов данных

1. **Используйте PostgreSQL вместо SQLite**

```python
# config.py
DATABASE_URL = "postgresql://user:password@localhost/news_agent"
```

2. **Настройте индексы**

```python
# models/news.py
class NewsArticle(Base):
    # ...
    url = Column(String, unique=True, nullable=False, index=True)
    published_date = Column(DateTime, nullable=False, index=True)
```

3. **Используйте Redis для кэширования**

```bash
pip install redis
```

---

## Обновление приложения

```bash
# Остановите сервисы
sudo systemctl stop news-agent news-agent-web

# Обновите код
cd /opt/news-agent
git pull

# Обновите зависимости
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Примените миграции БД (если есть)
# python migrate.py

# Запустите сервисы
sudo systemctl start news-agent news-agent-web
```

---

## Устранение неполадок

### Проблема: Агент не запускается

```bash
# Проверьте логи
sudo journalctl -u news-agent -f

# Проверьте права доступа
ls -la /opt/news-agent

# Проверьте переменные окружения
cat /opt/news-agent/.env
```

### Проблема: Веб-интерфейс недоступен

```bash
# Проверьте, что порт 8000 открыт
sudo netstat -tulpn | grep 8000

# Проверьте логи
sudo journalctl -u news-agent-web -f
```

### Проблема: База данных заблокирована

```bash
# Остановите все процессы
sudo systemctl stop news-agent news-agent-web

# Проверьте блокировки
lsof /opt/news-agent/news_agent.db

# Перезапустите
sudo systemctl start news-agent news-agent-web
```

---

## Рекомендации по production

1. ✅ Используйте PostgreSQL для production
2. ✅ Настройте автоматическое резервное копирование
3. ✅ Используйте SSL сертификат
4. ✅ Настройте мониторинг и алерты
5. ✅ Регулярно обновляйте зависимости
6. ✅ Используйте отдельные окружения (dev/staging/prod)
7. ✅ Настройте ротацию логов
8. ✅ Ограничьте доступ к веб-интерфейсу (basic auth или OAuth)

---

## Контакты и поддержка

Если возникли проблемы при развертывании, проверьте:
- Логи приложения
- Системные логи
- Права доступа к файлам
- Наличие всех API ключей


