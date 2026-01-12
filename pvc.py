#!/usr/bin/env python3
"""
PVC (Prompt Version Control) - CLI утилита для версионирования промптов.
Использует SQLite для хранения данных без внешних зависимостей.
"""

import argparse
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple


DB_NAME = "prompts.db"


class Storage:
    """Класс для работы с SQLite базой данных."""

    def __init__(self, db_path: str = DB_NAME) -> None:
        """
        Инициализация Storage.

        Args:
            db_path: Путь к файлу базы данных.
        """
        self.db_path = db_path

    def _get_connection(self) -> sqlite3.Connection:
        """Создает и возвращает соединение с базой данных."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> bool:
        """
        Создает базу данных и таблицы, если их еще нет.

        Returns:
            True если база была создана, False если уже существовала.
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Проверяем наличие таблиц
            cursor.execute(
                "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='prompts'"
            )
            if cursor.fetchone()[0] > 0:
                return False

            # Таблица промптов (реестр имен)
            cursor.execute("""
                CREATE TABLE prompts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    slug TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP NOT NULL
                )
            """)
            # Таблица версий (данные промптов)
            cursor.execute("""
                CREATE TABLE versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt_id INTEGER NOT NULL,
                    version_num INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    message TEXT,
                    created_at TIMESTAMP NOT NULL,
                    FOREIGN KEY (prompt_id) REFERENCES prompts(id),
                    UNIQUE(prompt_id, version_num)
                )
            """)
            conn.commit()
        return True

    def get_prompt_id(self, slug: str) -> Optional[int]:
        """
        Получает ID промпта по slug.

        Args:
            slug: Уникальный идентификатор промпта.

        Returns:
            ID промпта или None, если не найден.
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM prompts WHERE slug = ?", (slug,))
            row = cursor.fetchone()
            return row[0] if row else None

    def create_prompt(self, slug: str) -> int:
        """
        Создает новую запись промпта в таблице prompts.

        Args:
            slug: Уникальный идентификатор промпта.

        Returns:
            ID созданного промпта.
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(
                "INSERT INTO prompts (slug, created_at) VALUES (?, ?)",
                (slug, now)
            )
            conn.commit()
            return cursor.lastrowid

    def get_next_version_num(self, prompt_id: int) -> int:
        """
        Вычисляет следующий номер версии для промпта.

        Args:
            prompt_id: ID промпта.

        Returns:
            Следующий номер версии (начиная с 1).
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT MAX(version_num) FROM versions WHERE prompt_id = ?",
                (prompt_id,)
            )
            row = cursor.fetchone()
            max_version = row[0] if row[0] is not None else 0
            return max_version + 1

    def add_version(
        self, prompt_id: int, content: str, message: Optional[str] = None
    ) -> Tuple[int, bool]:
        """
        Добавляет новую версию промпта.

        Args:
            prompt_id: ID промпта.
            content: Содержимое промпта.
            message: Опциональное сообщение коммита.

        Returns:
            (version_num, created): Номер версии и флаг создания.
        """
        # Проверяем, изменился ли контент с последней версии
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT content, version_num 
                   FROM versions 
                   WHERE prompt_id = ? 
                   ORDER BY version_num DESC 
                   LIMIT 1""",
                (prompt_id,)
            )
            row = cursor.fetchone()
            if row and row[0] == content:
                return row[1], False

        version_num = self.get_next_version_num(prompt_id)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(
                """INSERT INTO versions 
                   (prompt_id, version_num, content, message, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (prompt_id, version_num, content, message or "", now)
            )
            conn.commit()
        return version_num, True

    def get_log(self, slug: str) -> List[Tuple[int, str, str, str]]:
        """
        Получает историю версий промпта.

        Args:
            slug: Уникальный идентификатор промпта.

        Returns:
            Список кортежей (version_num, created_at, message, preview).
        """
        prompt_id = self.get_prompt_id(slug)
        if prompt_id is None:
            return []

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT version_num, created_at, message, content
                   FROM versions
                   WHERE prompt_id = ?
                   ORDER BY version_num DESC""",
                (prompt_id,)
            )
            rows = cursor.fetchall()
            result = []
            for row in rows:
                version_num, created_at, message, content = row
                preview = content[:50] + "..." if len(content) > 50 else content
                result.append((version_num, created_at, message or "", preview))
            return result

    def get_content(self, slug: str, version: Optional[int] = None) -> Optional[str]:
        """
        Получает содержимое промпта.

        Args:
            slug: Уникальный идентификатор промпта.
            version: Номер версии (если None, возвращает последнюю).

        Returns:
            Содержимое промпта или None, если не найдено.
        """
        prompt_id = self.get_prompt_id(slug)
        if prompt_id is None:
            return None

        with self._get_connection() as conn:
            cursor = conn.cursor()
            if version is None:
                # Получаем последнюю версию
                cursor.execute(
                    """SELECT content FROM versions
                       WHERE prompt_id = ?
                       ORDER BY version_num DESC
                       LIMIT 1""",
                    (prompt_id,)
                )
            else:
                # Получаем конкретную версию
                cursor.execute(
                    """SELECT content FROM versions
                       WHERE prompt_id = ? AND version_num = ?""",
                    (prompt_id, version)
                )
            row = cursor.fetchone()
            return row[0] if row else None

    def list_prompts(self) -> List[Tuple[str, int]]:
        """
        Получает список всех промптов с количеством версий.

        Returns:
            Список кортежей (slug, version_count).
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT p.slug, COUNT(v.id) as version_count
                   FROM prompts p
                   LEFT JOIN versions v ON p.id = v.prompt_id
                   GROUP BY p.id, p.slug
                   ORDER BY p.slug"""
            )
            return [(row[0], row[1]) for row in cursor.fetchall()]


class CLI:
    """Класс для обработки командной строки."""

    def __init__(self) -> None:
        """Инициализация CLI."""
        self.storage = Storage()
        self.parser = argparse.ArgumentParser(
            description="PVC - Prompt Version Control"
        )
        self.subparsers = self.parser.add_subparsers(
            dest="command", help="Доступные команды"
        )

        # Команда init
        self.subparsers.add_parser("init", help="Инициализировать базу данных")

        # Команда add
        add_parser = self.subparsers.add_parser(
            "add", help="Добавить или обновить промпт"
        )
        add_parser.add_argument("slug", help="Уникальный идентификатор промпта")
        add_parser.add_argument("text", help="Текст промпта")
        add_parser.add_argument(
            "-m", "--message", help="Сообщение коммита", default=None
        )

        # Команда log
        log_parser = self.subparsers.add_parser(
            "log", help="Показать историю версий промпта"
        )
        log_parser.add_argument("slug", help="Уникальный идентификатор промпта")

        # Команда get
        get_parser = self.subparsers.add_parser(
            "get", help="Получить содержимое промпта"
        )
        get_parser.add_argument("slug", help="Уникальный идентификатор промпта")
        get_parser.add_argument(
            "version",
            nargs="?",
            type=int,
            help="Номер версии (по умолчанию - последняя)",
        )

        # Команда list
        self.subparsers.add_parser("list", help="Показать список всех промптов")

    def run(self) -> None:
        """Запускает обработку командной строки."""
        args = self.parser.parse_args()

        try:
            if args.command == "init":
                self._cmd_init()
            elif args.command == "add":
                self._cmd_add(args.slug, args.text, args.message)
            elif args.command == "log":
                self._cmd_log(args.slug)
            elif args.command == "get":
                self._cmd_get(args.slug, args.version)
            elif args.command == "list":
                self._cmd_list()
            else:
                self.parser.print_help()
        except sqlite3.OperationalError as e:
            if "no such table" in str(e):
                print(
                    "Ошибка: База данных не инициализирована. Запустите 'pvc init'.",
                    file=sys.stderr,
                )
                sys.exit(1)
            raise e

    def _cmd_init(self) -> None:
        """Обработка команды init."""
        if self.storage.init_db():
            print(f"База данных {DB_NAME} создана успешно.")
        else:
            print("Already initialized")

    def _cmd_add(self, slug: str, text: str, message: Optional[str]) -> None:
        """Обработка команды add."""
        if not slug.strip():
            print("Ошибка: Slug не может быть пустым.", file=sys.stderr)
            sys.exit(1)
        if not text.strip():
            print("Ошибка: Текст промпта не может быть пустым.", file=sys.stderr)
            sys.exit(1)

        prompt_id = self.storage.get_prompt_id(slug)
        if prompt_id is None:
            prompt_id = self.storage.create_prompt(slug)
        version_num, created = self.storage.add_version(prompt_id, text, message)

        if created:
            print(f"Промпт '{slug}' сохранен (версия {version_num}).")
        else:
            print(f"Промпт '{slug}' не изменен (текущая версия {version_num}).")

    def _cmd_log(self, slug: str) -> None:
        """Обработка команды log."""
        log_entries = self.storage.get_log(slug)
        if not log_entries:
            print(f"Промпт '{slug}' не найден.", file=sys.stderr)
            sys.exit(1)

        print(f"\nИстория версий для '{slug}':\n")
        print(f"{'Ver':<5} {'Date':<20} {'Message':<30} {'Preview'}")
        print("-" * 100)
        for version_num, created_at, message, preview in log_entries:
            date_str = created_at[:19] if len(created_at) > 19 else created_at
            print(f"{version_num:<5} {date_str:<20} {message[:29]:<30} {preview}")

    def _cmd_get(self, slug: str, version: Optional[int]) -> None:
        """Обработка команды get."""
        content = self.storage.get_content(slug, version)
        if content is None:
            version_str = f" (версия {version})" if version else ""
            print(
                f"Промпт '{slug}'{version_str} не найден.", file=sys.stderr
            )
            sys.exit(1)
        print(content)

    def _cmd_list(self) -> None:
        """Обработка команды list."""
        prompts = self.storage.list_prompts()
        if not prompts:
            print("База данных пуста.")
            return

        print(f"\n{'Slug':<30} {'Versions'}")
        print("-" * 40)
        for slug, version_count in prompts:
            print(f"{slug:<30} {version_count}")


def main() -> None:
    """Главная функция программы."""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
