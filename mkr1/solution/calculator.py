import argparse
import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Ingredient:
    name: str
    grams: float
    kcal_per_100g: float
    protein_per_100g: float
    fat_per_100g: float
    carbs_per_100g: float

LOCAL_DB = {
    "куряче філе": (113.0, 23.6, 1.9, 0.0),
    "картопля": (77.0, 2.0, 0.1, 17.5),
    "сир кисломолочний 5%": (121.0, 17.2, 5.0, 1.8),
    "яйце": (157.0, 12.7, 11.5, 0.7),
    "борошно пшеничне": (342.0, 10.3, 1.1, 70.6),
    "сир твердий": (356.0, 25.0, 27.0, 0.0),
    "олія": (884.0, 0.0, 99.9, 0.0),
}


def calculate_dish(
    dish_name: str,
    ingredients: list[Ingredient],
    cooked_weight_g: float,
    portion_weight_g: float,
) -> dict:
    if cooked_weight_g <= 0 or portion_weight_g <= 0:
        raise ValueError("Вага готової страви та порції має бути більшою за 0 г.")

    total_kcal = total_p = total_f = total_c = total_raw_g = 0.0
    rows = []

    for item in ingredients:
        factor = item.grams / 100.0
        kcal = item.kcal_per_100g * factor
        p = item.protein_per_100g * factor
        f = item.fat_per_100g * factor
        c = item.carbs_per_100g * factor

        total_raw_g += item.grams
        total_kcal += kcal
        total_p += p
        total_f += f
        total_c += c

        rows.append((
            item.name,
            round(item.grams, 1),
            round(kcal, 1),
            round(p, 1),
            round(f, 1),
            round(c, 1),
        ))

    portion_ratio = portion_weight_g / cooked_weight_g
    per_100g_ratio = 100.0 / cooked_weight_g

    return {
        "dish_name": dish_name,
        "total_raw_g": round(total_raw_g, 1),
        "cooked_g": round(cooked_weight_g, 1),
        "portion_g": round(portion_weight_g, 1),
        "portion_ratio": round(portion_ratio, 2),
        "rows": rows,
        "total": (
            round(total_kcal, 1),
            round(total_p, 1),
            round(total_f, 1),
            round(total_c, 1),
        ),
        "per100": (
            round(total_kcal * per_100g_ratio, 1),
            round(total_p * per_100g_ratio, 1),
            round(total_f * per_100g_ratio, 1),
            round(total_c * per_100g_ratio, 1),
        ),
        "portion": (
            round(total_kcal * portion_ratio, 1),
            round(total_p * portion_ratio, 1),
            round(total_f * portion_ratio, 1),
            round(total_c * portion_ratio, 1),
        ),
    }


def get_preset(name: str):
    presets = {
        "chicken_potato": (
            "Запечена картопля з курячим філе",
            [
                Ingredient("куряче філе", 400, *LOCAL_DB["куряче філе"]),
                Ingredient("картопля", 350, *LOCAL_DB["картопля"]),
                Ingredient("олія", 10, *LOCAL_DB["олія"]),
            ],
            620.0,
            250.0,
        ),
        "syrnyky": (
            "Сирники запечені",
            [
                Ingredient("сир кисломолочний 5%", 300, *LOCAL_DB["сир кисломолочний 5%"]),
                Ingredient("яйце", 55, *LOCAL_DB["яйце"]),
                Ingredient("борошно пшеничне", 40, *LOCAL_DB["борошно пшеничне"]),
            ],
            340.0,
            170.0,
        ),
        "omelette": (
            "Омлет із сиром",
            [
                Ingredient("яйце", 165, *LOCAL_DB["яйце"]),
                Ingredient("сир твердий", 40, *LOCAL_DB["сир твердий"]),
                Ingredient("олія", 5, *LOCAL_DB["олія"]),
            ],
            195.0,
            195.0,
        ),
    }
    return presets.get(name, presets["chicken_potato"])


def parse_with_gemini(raw_text: str):
    from google import genai
    from google.genai import types

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    client = genai.Client(api_key=api_key)

    system_instruction = (
        "Поверни ТІЛЬКИ валідний JSON без markdown-обгорток формату: "
        "{\"dish_name\": str, \"cooked_weight_g\": float, \"portion_weight_g\": float, "
        "\"ingredients\": [{\"name\": str, \"grams\": float, \"kcal_per_100g\": float, "
        "\"protein_per_100g\": float, \"fat_per_100g\": float, \"carbs_per_100g\": float}]}. "
        "Усі значення КБЖВ вказуй строго на 100 г продукту. "
        "Якщо вага готової страви не вказана, оціни реалістично."
    )

    candidate_models = [
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.1-flash-lite",
        "gemini-2.5-flash",
    ]

    last_error = None
    for model_name in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=raw_text,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.0,
                    response_mime_type="application/json",
                ),
            )
            data = json.loads(response.text)
            items = [Ingredient(**item) for item in data["ingredients"]]
            return (
                data.get("dish_name", "Домашня страва"),
                items,
                float(data.get("cooked_weight_g", sum(i.grams for i in items))),
                float(data.get("portion_weight_g", 200.0)),
                model_name,
            )
        except Exception as exc:
            last_error = exc
            continue

    raise RuntimeError(f"Усі моделі Gemini тимчасово недоступні ({last_error})")


def format_macros(values: tuple[float, float, float, float]) -> str:
    kcal, p, f, c = values
    return f"{kcal:6.1f} ккал | Б {p:5.1f} г | Ж {f:5.1f} г | В {c:5.1f} г"


def print_result(res: dict, mode_label: str) -> None:
    width = 88
    line = "=" * width
    dash = "-" * width
    print(f"\n{line}")
    print(f"СТРАВА: {res['dish_name']}")
    print(f"Режим:  {mode_label}")
    print(f"Папка:  {Path.cwd()}")
    print(
        f"Вага:   сировина {res['total_raw_g']} г  ->  "
        f"готова страва {res['cooked_g']} г  ->  "
        f"порція {res['portion_g']} г (частка {res['portion_ratio']})"
    )
    print(line)
    print("СКЛАД ПО ІНГРЕДІЄНТАХ:")
    for name, g, k, pr, f, c in res["rows"]:
        print(f"  • {name:<24} {g:6.1f} г  ->  {format_macros((k, pr, f, c))}")

    print(dash)
    print("ПІДСУМКИ:")
    print(f"  1. Уся готова страва ({res['cooked_g']:6.1f} г) : {format_macros(res['total'])}")
    print(f"  2. На 100 г готової страви (100.0 г) : {format_macros(res['per100'])}")
    print(f"  3. Ваша порція       ({res['portion_g']:6.1f} г) : {format_macros(res['portion'])}")
    print(f"{line}\n")


def main():
    parser = argparse.ArgumentParser(description="Калькулятор КБЖВ домашніх страв та порцій")
    parser.add_argument("--input", type=str, help="Опис страви для обробки через Gemini API")
    parser.add_argument("--offline", action="store_true", help="Локальний запуск без API")
    parser.add_argument(
        "--preset",
        type=str,
        default="chicken_potato",
        choices=["chicken_potato", "syrnyky", "omelette"],
        help="Готовий пресет для офлайн-режиму",
    )
    args = parser.parse_args()

    has_gemini_key = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))

    if args.offline or not has_gemini_key:
        mode_label = f"Офлайн / локальний довідник (preset: {args.preset})"
        dish, items, cooked_g, portion_g = get_preset(args.preset)
    else:
        prompt = (
            args.input
            or "400 г курячого філе, 350 г картоплі, 10 г олії. Готова страва 620 г, порція 250 г."
        )
        try:
            dish, items, cooked_g, portion_g, used_model = parse_with_gemini(prompt)
            mode_label = f"Google Gemini API ({used_model}) + локальний розрахунок"
        except Exception as err:
            print(f"\n[Увага] Gemini API тимчасово недоступний ({err}). Перемикаємось на офлайн-режим.")
            mode_label = f"Офлайн fallback / локальний довідник (preset: {args.preset})"
            dish, items, cooked_g, portion_g = get_preset(args.preset)

    res = calculate_dish(dish, items, cooked_g, portion_g)
    print_result(res, mode_label)


if __name__ == "__main__":
    main()