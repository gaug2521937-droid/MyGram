# DECISIONS

- D1 PC-база: AyuGram/AyuGramDesktop @ 0f2a31bb (7.2.9, ветка dev).
- D2 PC-workflow: основан на tdesktop v7.2.9 win.yml, потому что prepare.py у AyuGram идентичен v7.2.9 байт в байт.
- D3 PC: x64, Qt 5.15.19 по умолчанию (как у AyuGram x64); Qt 6 — опция workflow.
- D4 PC: обход лимита 6 ч — частичный кэш библиотек плюс автоперезапуск workflow через GITHUB_TOKEN, до 6 попыток.
- D5 PC: ребрендинг скриптом mygram/rebrand.py в CI, а не коммитами в исходники: Sync fork с AyuGram проходит без конфликтов.
- D6 PC: автообновление и крэш-репорты на серверы AyuGram отключены флагами сборки.
- D7 Ключи: только GitHub Secrets TG_API_ID / TG_API_HASH; без них workflow падает с понятной ошибкой.
- D8 iOS-база: Swiftgram/Swiftgram отдаёт 404 (удалён или закрыт); настоящий репозиторий Swiftgram — Swiftgram/Telegram-iOS (ветка master, app 13.2.1, minimum_os_version 15.0).
- D9 iOS-раннер: `xcode-27`, потому что versions.json Swiftgram требует Xcode 27.1, а macos-26 даёт максимум 26.6. Их собственный CI (macos-13) устарел.
- D10 iOS-ключи: build-system/appstore-configuration.json генерируется в CI из секретов (bundle_id ph.telegra.Telegraph → свой, api_id/hash → секреты, team_id → фиктивный для неподписанной сборки).
- D11 iOS-подпись: неподписанная .ipa (fake-codesigning из репозитория); пользователь подписывает её сам через Sideloadly/AltStore.
- D12 Лицензия iOS: Telegram-iOS распространяется под GPL-2.0 (не 3.0); MyGram-iOS наследует GPL-2.0-or-later. Это соблюдение лицензии, не отступление.
- D13 Доступ: GitHub-коннектора в Arena нет → работаю через GitHub REST API и git с fine-grained PAT пользователя; токен хранится только в /tmp сессии, в репозиторий и workspace не пишется.
