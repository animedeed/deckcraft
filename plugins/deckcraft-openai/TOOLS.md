# Инструменты Deckcraft / Deckcraft tools

После установки выберите **Настройка**, если кнопка доступна, или попросите «Проверь инструменты Deckcraft для HTML и PowerPoint». Для первого брифа или сборки Deckcraft проверяет доступную среду и предлагает установить только недостающие инструменты по задаче.

After installation, select **Set up** where available, or ask “Check Deckcraft tools for HTML and PowerPoint.” Deckcraft also checks the active environment on first use and offers the missing tools relevant to the task.

| Инструмент / Tool | Для чего / When to use |
| --- | --- |
| [Python](https://www.python.org/downloads/) и [requirements.txt](requirements.txt) | **Сборка / Build.** morphkit входит в Deckcraft. Python 3.10+ и библиотеки нужны для экспорта. В работе использовались python-pptx для редактируемых объектов, Shapely для пересечений и контуров, Pillow для проверочных кадров, lxml для XML и NumPy для численных операций. Повторно используйте готовое окружение, если оно доступно. |
| [Playwright для Python](https://playwright.dev/python/docs/intro) и [Chromium, Chrome или Edge](https://playwright.dev/python/docs/browsers) | **Проверка HTML / HTML QA.** Офлайн-запуск, промежуточные кадры, навигация, тач и уменьшенное движение. Для ручного просмотра достаточно браузера. При наличии совместимого браузера используйте его для автоматизации. |
| [Microsoft PowerPoint](https://www.microsoft.com/microsoft-365/powerpoint) и [показ с Morph](https://support.microsoft.com/en-gb/powerpoint/training/use-the-morph-transition-in-powerpoint) | **Нативный показ / Native slide show.** Проверка реального Morph, анимации объектов и градиентов. В Windows встроенный `scripts/render_powerpoint.ps1` экспортирует неподвижные кадры для сравнения. |
| [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance#alternative-installation-methods) | **Дополнительный навык / Optional skill.** Помогает выбирать доступные браузерные API для авторского HTML, панели и движения. Подключайте при работе с фронтендом в Codex, если навык ещё недоступен. Автономная HTML-презентация открывается в обычном браузере. |
| [ChatGPT Images](https://help.openai.com/en/articles/11084440-im) | **Растровые ассеты / Raster assets.** Использовался для визуальных проб. Подходит, когда нужны растровые иллюстрации. Для редактируемых предметов из фигур применяйте [светотень и материалы](skills/pptx-design/references/material-realism.ru.md). Доступ определяется клиентом ChatGPT или Codex. |

Для дополнительных проверок можно использовать [LibreOffice](https://www.libreoffice.org/download/download-libreoffice/) для статического рендера или проверки импорта, [Poppler](https://poppler.freedesktop.org/) для проверки PDF и [схемы ECMA-376](https://ecma-international.org/publications-and-standards/standards/ecma-376/) для структуры OOXML. Запуск PowerPoint проверяют отдельно. Параметры путей перечислены в [RUNTIME.md](RUNTIME.md).

При работе над самим плагином использовались [GitHub CLI](https://cli.github.com/) для операций с репозиторием и [Ponytail](https://github.com/DietrichGebert/ponytail) для проверки минимальности изменений. Подключайте их для сопровождения кода по необходимости.

On a local machine, install missing Python packages into an existing or new virtual environment with `python -m pip install -r requirements.txt`. For a requested Playwright check, add `python -m pip install playwright` in that environment and follow the browser guide if it still needs a browser. In a hosted chat, consult the active execution environment before suggesting changes on the user's computer.
