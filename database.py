import asyncpg
import bcrypt
import logging
from typing import Optional, List, Dict

class Database:
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.pool = None

    async def connect(self):
        """Создание пула соединений с базой данных"""
        try:
            self.pool = await asyncpg.create_pool(self.database_url)
            logging.info("✅ Подключение к базе данных успешно")
        except Exception as e:
            logging.error(f"❌ Ошибка подключения к БД: {e}")
            raise

    async def close(self):
        """Закрытие пула соединений"""
        if self.pool:
            await self.pool.close()
            logging.info("🔐 Соединение с БД закрыто")

    async def add_telegram_id_columns(self):
        """Добавляем колонки telegram_id если их нет"""
        async with self.pool.acquire() as conn:
            await conn.execute("""
                ALTER TABLE users ADD COLUMN IF NOT EXISTS telegram_id BIGINT UNIQUE;
                ALTER TABLE va ADD COLUMN IF NOT EXISTS telegram_id BIGINT UNIQUE;
            """)

    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Получить пользователя по email"""
        async with self.pool.acquire() as conn:
            return await conn.fetchrow("""
                SELECT id, email, password, enabled, created_at, telegram_id 
                FROM users 
                WHERE email = $1
            """, email.lower().strip())

    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[Dict]:
        """Получить пользователя по Telegram ID"""
        async with self.pool.acquire() as conn:
            return await conn.fetchrow("""
                SELECT id, email, enabled, telegram_id 
                FROM users 
                WHERE telegram_id = $1 AND enabled = true
            """, telegram_id)

    async def update_telegram_id(self, user_id: int, telegram_id: int):
        """Привязать Telegram ID к пользователю"""
        async with self.pool.acquire() as conn:
            await conn.execute("""
                UPDATE users 
                SET telegram_id = $1 
                WHERE id = $2
            """, telegram_id, user_id)

    async def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Проверка пароля"""
        try:
            return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
        except:
            return False

    async def get_client_profile(self, user_id: int) -> Optional[Dict]:
        """Получить профиль клиента и подписку"""
        async with self.pool.acquire() as conn:
            return await conn.fetchrow("""
                SELECT cp.id as client_profile_id, 
                       s.plan, s.start_at, s.end_at
                FROM client_profiles cp
                LEFT JOIN subscriptions s ON cp.id = s.client_id
                WHERE cp.user_id = $1
            """, user_id)

    async def get_reddit_accounts(self, client_profile_id: int) -> List[Dict]:
        """Получить все Reddit аккаунты клиента"""
        async with self.pool.acquire() as conn:
            return await conn.fetch("""
                SELECT ra.id, ra.username,
                       v.id as va_id, v.full_name as va_name, 
                       v.email as va_email
                FROM reddit_accounts ra
                LEFT JOIN va_reddit_accounts vra ON ra.id = vra.account_id
                LEFT JOIN va v ON vra.va_id = v.id AND v.active = true
                WHERE ra.client_id = $1
                ORDER BY ra.username
            """, client_profile_id)

    async def get_client_vas(self, client_profile_id: int) -> List[Dict]:
        """Получить всех VA клиента с количеством управляемых аккаунтов"""
        async with self.pool.acquire() as conn:
            return await conn.fetch("""
                SELECT v.id, v.full_name, v.email, v.note, 
                       v.created_at, v.telegram_id,
                       COUNT(vra.account_id) as managed_accounts
                FROM va v
                LEFT JOIN va_reddit_accounts vra ON v.id = vra.va_id
                WHERE v.client_id = $1 AND v.active = true
                GROUP BY v.id, v.full_name, v.email, v.note, v.created_at, v.telegram_id
                ORDER BY v.full_name
            """, client_profile_id)

    async def get_va_reddit_accounts(self, va_id: int) -> List[Dict]:
        """Получить все Reddit аккаунты конкретного VA"""
        async with self.pool.acquire() as conn:
            return await conn.fetch("""
                SELECT ra.id, ra.username
                FROM reddit_accounts ra
                JOIN va_reddit_accounts vra ON ra.id = vra.account_id
                WHERE vra.va_id = $1
                ORDER BY ra.username
            """, va_id)
