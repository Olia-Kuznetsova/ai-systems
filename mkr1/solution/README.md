# Калькулятор КБЖВ домашніх страв і порцій інструкція запуску

Гібридний консольний калькулятор на Python (`solution/calculator.py`), який поєднує розбір довільного тексту рецепта через Google Gemini API (`google-genai`) та детермінований розрахунок КБЖВ у коді з локальним офлайн-резервом (`LOCAL_DB` і готові пресети).

## Вимоги та підготовка

* **Python 3.13** та встановлений пакет `google-genai`
* Змінна середовища `GEMINI_API_KEY` (або `GOOGLE_API_KEY`) — потрібна для онлайн-розбору довільних рецептів через API; в офлайн-режимі ключ не потрібен

## Запуск у терміналі PyCharm

Відкрийте вкладку **Terminal** внизу вікна PyCharm (коренева папка проєкту `mkr1`). 
### Термінал PyCharm у режимі CMD

## 1. Офлайн-режим (готові пресети без API)

Доступні пресети: `chicken_potato`, `syrnyky`, `omelette`.

#### cmd:
"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe" solution\calculator.py --offline --preset chicken_potato

"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe" solution\calculator.py --offline --preset syrnyky

"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe" solution\calculator.py --offline --preset omelette

## 2. Онлайн-режим (довільний рецепт через Google Gemini API)

set "GEMINI_API_KEY=МІЙ_КЛЮЧ_API"

"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe" solution\calculator.py --input "Сінабони: 250 г пшеничного борошна, 120 мл теплого молока, 40 г вершкового масла 82%, 1 яйце 55 г, 35 г цукру, 7 г сухих дріжджів; начинка: 40 г вершкового масла, 60 г коричневого цукру, 10 г кориці; глазур: 60 г вершкового сиру, 30 г цукрової пудри. Готова страва 680 г, порція 135 г."

