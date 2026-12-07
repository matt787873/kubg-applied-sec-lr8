# ЛР8. Статичний і динамічний аналіз Flask

Python 3.10+. Підготовка й перевірка:

    python -m pip install -r requirements.txt
    python -m unittest -v

Навчальний Flask-проєкт взято із додатка ПР1-2. У директорії з проєктом:

    python -c 'import sqlite3; db=sqlite3.connect("demo.sqlite3"); db.execute("CREATE TABLE IF NOT EXISTS posts(id INTEGER,title TEXT,body TEXT)"); db.commit()'
    python -m flask --app secure_flask run
    python -m bandit -f json secure_flask.py

До: Bandit B608 medium (динамічний SQL), B201 high (debug), B104 medium (прив'язка до всіх інтерфейсів). Статичні звіти збережені у bandit-before.json та bandit-after.json. У /search впроваджено параметризований запит, debug вимкнено та застосунок обмежено loopback. Динамічно використано пасивний ZAP і звичайні тестові запити; не відтворювали експлуатацію. Початковий пасивний аналіз виявив 6 типів попереджень, після змін 3. Після виправлення Bandit не виявив попереджень у перевіреному файлі. Це не гарантує відсутності інших проблем.
