#!/bin/sh
echo "Сборка Docker-образа..."
if ! docker build -t tg_bot ./bot; then
    echo "Ошибка сборки Docker-образа!"
    while true; do sleep 10; done
fi

echo "Запуск контейнера..."
docker run --name tg_bot_container -e TELEGRAM_TOKEN="8347625063:AAG6eIMRN9sQqm1ZQCCopJXChOX0bpDgfbA" -p 8080:8080 -it tg_bot || \
    (echo "Контейнер завершился с ошибкой!" && sleep 3600)
