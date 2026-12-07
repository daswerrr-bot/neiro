[app]
# Название вашего приложения на экране телефона
title = Neiro

# Имя пакета (только латинские буквы и цифры)
package.name = neiro

# Домен пакета в обратном порядке
package.domain = org.daswerrr

# Папка с исходным кодом (точка означает текущий корень репозитория)
source.dir = .

# Какие расширения файлов включать в сборку
source.include_exts = py,png,jpg,kv,atlas

# Версия приложения
version = 0.1

# Список используемых библиотек через запятую (обязательно оставьте python3 и kivy)
requirements = python3,kivy

# Ориентация экрана (portrait, landscape или all)
orientation = portrait

# Полноэкранный режим (1 - да, 0 - нет)
fullscreen = 0

# Разрешения Android (например, INTERNET для работы с сетью)
android.permissions = INTERNET

# Версии Android SDK и NDK (оптимально для стандартной сборки в GitHub Actions)
android.api = 33
android.minapi = 21
android.accept_sdk_license = True

[buildozer]
# Уровень подробности логов (2 выводит полную информацию об ошибках)
log_level = 2

# Предупреждать при запуске от root (0 - отключить предупреждение в контейнере)
warn_on_root = 0
