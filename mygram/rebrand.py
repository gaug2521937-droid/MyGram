#!/usr/bin/env python3
"""
MyGram rebrand for AyuGramDesktop (GPL-3.0).

Делает точечные замены «AyuGram» -> «MyGram» в видимых пользователю местах,
подменяет иконки и имя exe. Ничего не меняет в логике клиента.

  python mygram/rebrand.py [repo_root]

Свойства:
  * каждая замена проверяется: если шаблон не найден (AyuGram изменил код) —
    скрипт печатает список проблем и завершается с кодом 1, сборка останавливается;
  * идемпотентен: повторный запуск ничего не ломает (уже применённое пропускается);
  * ссылки на авторов (Radolyn Labs, канал @AyuGramReleases, exteraGram) сохраняются
    — этого требует добросовестное указание авторства по GPL.

Проверено на AyuGramDesktop commit 0f2a31bb (AyuGram 7.2.9, 20.10.2026).
"""
import os
import re
import shutil
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = 'Telegram/SourceFiles/'

APP_NAME = 'MyGram Desktop'
APP_SHORT = 'MyGram'
APP_GUID = '{80DAEC9D-1692-4083-AC78-41E01692131D}'   # новый, чтобы не конфликтовать с AyuGram

# Ссылка «MyGram Desktop» в боковом меню. В GitHub Actions берётся адрес вашего репозитория.
REPO_URL = os.environ.get('MYGRAM_REPO_URL') or (
    'https://github.com/' + os.environ['GITHUB_REPOSITORY']
    if os.environ.get('GITHUB_REPOSITORY') else 'https://github.com/AyuGram/AyuGramDesktop')

# (файл, было, стало, сколько раз должно встретиться)
EDITS = [
    # --- имя приложения, папка данных %APPDATA%\MyGram Desktop, GUID ---
    (SRC + 'core/version.h', 'constexpr auto AppId = "{53F49750-6209-4FBF-9CA8-7A333C87D666}"_cs;',
     f'constexpr auto AppId = "{APP_GUID}"_cs;', 1),
    (SRC + 'core/version.h', 'constexpr auto AppNameOld = "AyuGram for Windows"_cs;',
     'constexpr auto AppNameOld = "MyGram for Windows"_cs;', 1),
    (SRC + 'core/version.h', 'constexpr auto AppName = "AyuGram Desktop"_cs;',
     f'constexpr auto AppName = "{APP_NAME}"_cs;', 1),
    (SRC + 'core/version.h', 'constexpr auto AppFile = "AyuGram"_cs;',
     f'constexpr auto AppFile = "{APP_SHORT}"_cs;', 1),
    (SRC + 'core/launcher.cpp', 'QApplication::setApplicationName(u"AyuGramDesktop"_q);',
     'QApplication::setApplicationName(u"MyGramDesktop"_q);', 1),
    (SRC + 'core/application.cpp', '.shortAppName = u"AyuGram"_q,', '.shortAppName = u"MyGram"_q,', 1),

    # --- имя exe: out\Release\MyGram.exe ---
    ('Telegram/CMakeLists.txt', 'set(output_name "AyuGram")', 'set(output_name "MyGram")', 1),
    ('Telegram/CMakeLists.txt', 'OR NOT "${output_name}" STREQUAL "AyuGram")',
     'OR NOT "${output_name}" STREQUAL "MyGram")', 1),

    # --- свойства exe (ПКМ -> Свойства -> Подробно) ---
    ('Telegram/Resources/winrc/Telegram.rc', 'VALUE "FileDescription", "AyuGram Desktop"',
     f'VALUE "FileDescription", "{APP_NAME}"', 1),
    ('Telegram/Resources/winrc/Telegram.rc', 'VALUE "ProductName", "AyuGram Desktop"',
     f'VALUE "ProductName", "{APP_NAME}"', 1),
    ('Telegram/Resources/winrc/Telegram.rc', 'VALUE "CompanyName", "Radolyn Labs"',
     'VALUE "CompanyName", "MyGram (based on AyuGram by Radolyn Labs)"', 1),
    ('Telegram/Resources/winrc/Updater.rc', 'VALUE "FileDescription", "AyuGram Desktop Updater"',
     f'VALUE "FileDescription", "{APP_NAME} Updater"', 1),
    ('Telegram/Resources/winrc/Updater.rc', 'VALUE "ProductName", "AyuGram Desktop"',
     f'VALUE "ProductName", "{APP_NAME}"', 1),

    # --- заголовок окна, трей, уведомления ---
    (SRC + 'window/main_window.cpp', 'setTitle((user.isEmpty() ? u"AyuGram"_q : user)',
     'setTitle((user.isEmpty() ? u"MyGram"_q : user)', 1),
    (SRC + 'tray.cpp', '.replace("Telegram", "AyuGram")', '.replace("Telegram", "MyGram")', 2),
    (SRC + 'window/notifications_manager_default.cpp', 'TextWithEntities{ u"AyuGram Desktop"_q }',
     f'TextWithEntities{{ u"{APP_NAME}"_q }}', 1),
    (SRC + 'settings/sections/settings_notifications.cpp', 'elided(u"AyuGram Desktop"_q,',
     f'elided(u"{APP_NAME}"_q,', 1),

    # --- боковое меню, экран входа, «О программе» ---
    (SRC + 'window/window_main_menu.cpp', 'u"AyuGram Desktop"_q,\n\t\tu"https://ayugram.one"_q));',
     f'u"{APP_NAME}"_q,\n\t\tu"{REPO_URL}"_q));', 1),
    (SRC + 'intro/intro_widget.cpp', 'QString("AyuGram Desktop v%1")',
     'QString("MyGram Desktop v%1 (based on AyuGram)")', 1),
    (SRC + 'boxes/about_box.cpp', 'box->setTitle(rpl::single(u"AyuGram Desktop"_q));',
     'box->setTitle(rpl::single(u"MyGram Desktop (based on AyuGram)"_q));', 1),

    # --- раздел настроек AyuGram -> MyGram ---
    (SRC + 'ayu/ui/settings/settings_main.cpp', 'QString("AyuGram Desktop v")', 'QString("MyGram Desktop v")', 1),
    (SRC + 'ayu/ui/settings/settings_main.cpp', '.title = rpl::single(QString("AyuGram")),',
     '.title = rpl::single(QString("MyGram")),', 1),
    (SRC + 'ayu/ui/settings/settings_ayu.cpp', '.title = u"AyuGram"_q,', '.title = u"MyGram"_q,', 1),
    (SRC + 'ayu/ui/settings/settings_ayu.cpp', 'return rpl::single(QString("AyuGram"));',
     'return rpl::single(QString("MyGram"));', 1),
    (SRC + 'ayu/ui/context_menu/context_menu.cpp', '.text = u"AyuGram"_q,', '.text = u"MyGram"_q,', 1),

    # --- прочие видимые строки ---
    (SRC + 'history/history_item_helpers.cpp', '.replace("Telegram", "AyuGram")', '.replace("Telegram", "MyGram")', 1),
    (SRC + 'export/output/export_output_html.cpp', '"of AyuGram Desktop. Please update the application."',
     '"of MyGram Desktop. Please update the application."', 1),
    (SRC + 'core/crash_reports.cpp', '"AyuGram Desktop launch was not finished properly :( "',
     '"MyGram Desktop launch was not finished properly :( "', 1),
    (SRC + 'core/crash_report_window.cpp', 'setWindowTitle(title.isEmpty() ? u"AyuGram"_q : title);',
     'setWindowTitle(title.isEmpty() ? u"MyGram"_q : title);', 1),
    (SRC + 'core/crash_report_window.cpp', 'u"Could not start AyuGram Desktop!', 'u"Could not start MyGram Desktop!', 1),
    (SRC + 'core/crash_report_window.cpp', 'u"Last time AyuGram Desktop was not closed properly."_q',
     'u"Last time MyGram Desktop was not closed properly."_q', 2),
    (SRC + 'core/crash_report_window.cpp', 'u"Last time AyuGram Desktop crashed :("_q',
     'u"Last time MyGram Desktop crashed :("_q', 1),
    (SRC + 'core/crash_report_window.cpp', 'u"AyuGram Crash Report"_q', 'u"MyGram Crash Report"_q', 1),

    # --- ярлыки / AppUserModelID (не пересекаться с установленным AyuGram) ---
    (SRC + 'platform/win/windows_app_user_model_id.cpp', 'L"AyuGram.AyuGramDesktop.Store"', 'L"MyGram.MyGramDesktop.Store"', 1),
    (SRC + 'platform/win/windows_app_user_model_id.cpp', 'L"AyuGram.AyuGramDesktop"', 'L"MyGram.MyGramDesktop"', 1),
    (SRC + 'platform/win/windows_app_user_model_id.cpp', 'u"AyuGram Desktop/AyuGram.lnk"_q', 'u"MyGram Desktop/MyGram.lnk"_q', 1),
    (SRC + 'platform/win/windows_app_user_model_id.cpp', 'u"AyuGram for Windows/AyuGram.lnk"_q', 'u"MyGram for Windows/MyGram.lnk"_q', 1),
    (SRC + 'platform/win/windows_app_user_model_id.cpp', 'u"AyuGramAlpha.lnk"_q', 'u"MyGramAlpha.lnk"_q', 1),
    (SRC + 'platform/win/windows_app_user_model_id.cpp', 'u"AyuGram.lnk"_q', 'u"MyGram.lnk"_q', 2),
    (SRC + 'platform/win/specific_win.cpp', '"\\\\AyuGram.lnk"', '"\\\\MyGram.lnk"', 2),
    (SRC + 'ayu/utils/windows_utils.cpp', 'TaskBar/AyuGram Desktop.lnk', 'TaskBar/MyGram Desktop.lnk', 1),
    (SRC + 'ayu/utils/windows_utils.cpp', 'TaskBar/AyuGram.lnk', 'TaskBar/MyGram.lnk', 1),
    (SRC + 'ayu/utils/windows_utils.cpp', 'u"AyuGram Desktop/AyuGram.lnk"_q', 'u"MyGram Desktop/MyGram.lnk"_q', 1),
    (SRC + 'ayu/utils/windows_utils.cpp', 'u"AyuGram/AyuGram.lnk"_q', 'u"MyGram/MyGram.lnk"_q', 1),
    (SRC + 'ayu/utils/windows_utils.cpp', 'path + u"AyuGram.lnk"_q', 'path + u"MyGram.lnk"_q', 1),
    (SRC + 'ayu/ui/ayu_logo.cpp', 'u"tdata/AyuGram-"_q', 'u"tdata/MyGram-"_q', 1),

    # --- автозапуск и апдейтер ищут exe по имени ---
    (SRC + '_other/startup_task_win.cpp', 'L"\\\\AyuGram.exe"', 'L"\\\\MyGram.exe"', 1),
    (SRC + '_other/updater_win.cpp', 'L"AyuGram.exe"', 'L"MyGram.exe"', 4),
]

# Ключи, где «AyuGram» обозначает настоящий проект AyuGram (авторство) — не переименовываем.
KEEP_KEYS = {
    'SettingsWatermark', 'SupporterPopup', 'OfficialResourcePopup', 'ExteraChatsAlert',
}
WATERMARK_EN = 'MyGram is based on AyuGram Desktop by Radolyn Labs (GPL-3.0).'

# Патч загрузчика переводов: строки ayu_* для RU и других языков приходят с CDN
# (AyuGram/Languages), поэтому меняем название прямо при применении.
LANG_ANCHOR = '\t\tLang::GetInstance().resetValue(key.toUtf8());\n\t\tLang::GetInstance().applyValue(key.toUtf8(), val.toUtf8());'
LANG_PATCH = (
    '\t\t// MyGram: rebrand downloaded translations\n'
    '\t\tif (key == qsl("ayu_SettingsWatermark")) {\n'
    f'\t\t\tval = qsl("{WATERMARK_EN}");\n'
    '\t\t} else if (!key.startsWith(qsl("ayu_SupporterPopup"))\n'
    '\t\t\t&& !key.startsWith(qsl("ayu_OfficialResourcePopup"))\n'
    '\t\t\t&& !key.startsWith(qsl("ayu_ExteraChatsAlert"))) {\n'
    '\t\t\tval = val.replace(qsl("AyuGram"), qsl("MyGram"));\n'
    '\t\t}\n'
)

ICONS = [
    ('branding/icon256.ico', 'Telegram/Resources/art/icon256.ico'),            # иконка exe
    ('branding/app.svg', 'Telegram/Resources/art/ayu/default/app.svg'),         # окно, трей
    ('branding/app_icon.ico', 'Telegram/Resources/art/ayu/default/app_icon.ico'),
]

problems = []
applied = skipped = 0


def read(rel):
    with open(os.path.join(ROOT, rel), 'r', encoding='utf-8', newline='') as f:
        return f.read()


def write(rel, text):
    with open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def norm(s, text):
    # файлы могут быть с CRLF
    return s.replace('\n', '\r\n') if '\r\n' in text else s


def do_edits():
    global applied, skipped
    for rel, old, new, expected in EDITS:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            problems.append(f'нет файла: {rel}')
            continue
        text = read(rel)
        o, n = norm(old, text), norm(new, text)
        count = text.count(o)
        if count == 0 and text.count(n) >= expected:
            skipped += 1
            continue
        if count != expected:
            problems.append(f'{rel}: ожидалось {expected}× «{old[:70]}», найдено {count}')
            continue
        write(rel, text.replace(o, n))
        applied += 1


def do_lang_strings():
    global applied, skipped
    rel = 'Telegram/Resources/langs/lang.strings'
    text = read(rel)
    out, changed = [], 0
    for line in text.splitlines(keepends=True):
        m = re.match(r'"ayu_([A-Za-z0-9_#]+)"\s*=', line)
        if m:
            key = m.group(1)
            if key == 'SettingsWatermark':
                new = re.sub(r'=\s*".*";', f'= "{WATERMARK_EN}";', line)
            elif key not in KEEP_KEYS:
                new = line.replace('AyuGram', 'MyGram')
            else:
                new = line
            if new != line:
                changed += 1
            line = new
        out.append(line)
    if changed:
        write(rel, ''.join(out))
        applied += 1
    elif 'MyGram' in text:
        skipped += 1
    else:
        problems.append(f'{rel}: не найдено строк ayu_* с AyuGram')


def do_lang_loader():
    global applied, skipped
    rel = SRC + 'ayu/ayu_lang.cpp'
    text = read(rel)
    if 'MyGram: rebrand downloaded translations' in text:
        skipped += 1
        return
    anchor = norm(LANG_ANCHOR, text)
    if text.count(anchor) != 1:
        problems.append(f'{rel}: не найдено место вставки (resetValue/applyValue)')
        return
    write(rel, text.replace(anchor, norm(LANG_PATCH, text) + anchor))
    applied += 1


def do_icons():
    global applied, skipped
    for src, dst in ICONS:
        s = os.path.join(HERE, src)
        d = os.path.join(ROOT, dst)
        if not os.path.exists(s):
            problems.append(f'нет файла иконки: mygram/{src}')
            continue
        if not os.path.exists(d):
            problems.append(f'нет целевого файла иконки: {dst}')
            continue
        with open(s, 'rb') as a, open(d, 'rb') as b:
            if a.read() == b.read():
                skipped += 1
                continue
        shutil.copyfile(s, d)
        applied += 1


def check_leftovers():
    """Информативно: какие литералы "…AyuGram…" остались (ожидаемые — авторство)."""
    allowed = ('AyuGramReleases', 'AyuGram Releases', 'AyuGram Filters', 'AyuGram/Languages',
               'ayugram.one', 'crowdin.com/project/ayugram', 'github.com/AyuGram',
               'based on AyuGram', '"AyuGram"')  # "AyuGram" — аргумент replace() в патче переводов
    left = []
    for base, _, files in os.walk(os.path.join(ROOT, SRC)):
        if '/platform/mac' in base.replace('\\', '/') or '/platform/linux' in base.replace('\\', '/'):
            continue
        for fn in files:
            if not fn.endswith(('.cpp', '.h')):
                continue
            p = os.path.join(base, fn)
            with open(p, encoding='utf-8', errors='ignore') as f:
                for i, line in enumerate(f, 1):
                    if 'LOG((' in line or line.strip().startswith('//'):
                        continue
                    for lit in re.findall(r'"[^"\n]*AyuGram[^"\n]*"', line):
                        if not any(a in lit for a in allowed):
                            left.append(f'  {os.path.relpath(p, ROOT)}:{i}: {lit}')
    return left


if __name__ == '__main__':
    if not os.path.exists(os.path.join(ROOT, SRC + 'ayu')):
        print(f'[MyGram] {ROOT} не похож на AyuGramDesktop (нет {SRC}ayu)')
        sys.exit(1)
    do_edits()
    do_lang_strings()
    do_lang_loader()
    do_icons()
    print(f'[MyGram] применено: {applied}, уже было: {skipped}, ссылка в меню: {REPO_URL}')
    left = check_leftovers()
    if left:
        print('[MyGram] осталось литералов с AyuGram (проверьте, это не ошибка):')
        print('\n'.join(left))
    if problems:
        print('[MyGram] ОШИБКИ ребрендинга — код AyuGram изменился, обновите rebrand.py:')
        for p in problems:
            print('  - ' + p)
        sys.exit(1)
    print('[MyGram] ребрендинг OK')
