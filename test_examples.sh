#!/bin/bash
# Примеры использования PVC (Prompt Version Control)

# Очистка предыдущих данных (если есть)
rm -f prompts.db

echo "=== 1. Инициализация базы данных ==="
python3 pvc.py init

echo -e "\n=== 2. Создание нового промпта ==="
python3 pvc.py add "hello-world" "Привет, мир! Это первая версия промпта."

echo -e "\n=== 3. Обновление промпта с сообщением ==="
python3 pvc.py add "hello-world" "Привет, мир! Это вторая версия с улучшенным текстом." -m "Улучшена формулировка"

echo -e "\n=== 4. Еще одно обновление с другим сообщением ==="
python3 pvc.py add "hello-world" "Здравствуй, мир! Это третья версия с более формальным обращением." -m "Изменен стиль обращения"

echo -e "\n=== 5. Просмотр истории версий (log) ==="
python3 pvc.py log "hello-world"

echo -e "\n=== 6. Получение последней версии ==="
echo "Последняя версия:"
python3 pvc.py get "hello-world"

echo -e "\n=== 7. Получение старой версии (версия 1) ==="
echo "Версия 1:"
python3 pvc.py get "hello-world" 1

echo -e "\n=== 8. Добавление второго промпта ==="
python3 pvc.py add "test-prompt" "Это тестовый промпт для демонстрации."

echo -e "\n=== 9. Список всех промптов ==="
python3 pvc.py list

echo -e "\n=== 10. Просмотр истории второго промпта ==="
python3 pvc.py log "test-prompt"
