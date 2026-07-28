# Utility functions for BMR, TDEE, Macro calculations, and data formatting

def calculate_bmr(weight, height, age, gender):
    """
    Calculate BMR using Mifflin-St Jeor Equation
    weight: in kg
    height: in cm
    age: in years
    gender: 'Male' or 'Female'
    """
    if gender == 'Male':
        return 10 * weight + 6.25 * height - 5 * age + 5
    else:
        return 10 * weight + 6.25 * height - 5 * age - 161

def calculate_tdee(bmr, activity_level):
    """
    Calculate TDEE based on activity level multiplier
    """
    multipliers = {
        "Sedentary (Little or no exercise)": 1.2,
        "Lightly Active (Exercise 1-3 days/week)": 1.375,
        "Moderately Active (Exercise 3-5 days/week)": 1.55,
        "Very Active (Hard exercise 6-7 days/week)": 1.725,
        "Extra Active (Very intense exercise, physical job)": 1.9
    }
    multiplier = multipliers.get(activity_level, 1.2)
    return bmr * multiplier

def calculate_targets(tdee, goal):
    """
    Calculate target calories and macronutrients based on user goal
    goal: 'Lose Weight', 'Maintain Weight', 'Gain Weight'
    """
    if goal == 'Lose Weight (Deficit)':
        target_calories = max(1200, tdee - 500) # Safe minimum of 1200 kcal
        # High Protein split: 30% Protein, 30% Fat, 40% Carbs
        p_pct, f_pct, c_pct = 0.30, 0.30, 0.40
    elif goal == 'Gain Weight (Surplus)':
        target_calories = tdee + 400
        # Standard Bulking split: 25% Protein, 25% Fat, 50% Carbs
        p_pct, f_pct, c_pct = 0.25, 0.25, 0.50
    else: # Maintain Weight
        target_calories = tdee
        # Standard balanced split: 20% Protein, 30% Fat, 50% Carbs
        p_pct, f_pct, c_pct = 0.20, 0.30, 0.50

    # Macro grams calculations
    # Protein: 4 kcal/g
    # Fat: 9 kcal/g
    # Carbs: 4 kcal/g
    protein_g = (target_calories * p_pct) / 4
    fat_g = (target_calories * f_pct) / 9
    carbs_g = (target_calories * c_pct) / 4

    return {
        "calories": round(target_calories),
        "protein": round(protein_g),
        "fat": round(fat_g),
        "carbs": round(carbs_g),
        "splits": {
            "protein": p_pct,
            "fat": f_pct,
            "carbs": c_pct
        }
    }

def format_meal_plan_as_markdown(meal_plan, user_profile, targets):
    """
    Convert weekly meal plan data to Markdown for user download.
    """
    md = f"""# AI 1-Week Meal Plan & Nutrition Report

## User Profile & Daily Targets
- **BMR**: {user_profile.get('bmr')} kcal
- **TDEE (Daily Consumption)**: {user_profile.get('tdee')} kcal
- **Goal**: {user_profile.get('goal')}
- **Target Calories**: {targets.get('calories')} kcal/day
- **Target Macros**: Protein: {targets.get('protein')}g | Fat: {targets.get('fat')}g | Carbs: {targets.get('carbs')}g

---

## Weekly Calendar Plan

"""
    days_eng = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    days_ja = ["月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日"]

    # If it is structured as list/dict
    for idx, day_key in enumerate(days_eng):
        day_data = meal_plan.get(day_key, {})
        day_ja = days_ja[idx]
        day_totals = day_data.get("totals", {"calories": 0, "protein": 0, "fat": 0, "carbs": 0})
        
        md += f"### 📅 {day_ja} ({day_key})\n"
        md += f"**Daily Total**: {day_totals.get('calories')} kcal | P: {day_totals.get('protein')}g | F: {day_totals.get('fat')}g | C: {day_totals.get('carbs')}g\n\n"
        
        for meal_type in ["Breakfast", "Lunch", "Dinner", "Snack"]:
            meal = day_data.get("meals", {}).get(meal_type, {})
            md += f"#### 🍳 {meal_type}: {meal.get('name', 'N/A')}\n"
            md += f"- **Nutrition**: {meal.get('calories', 0)} kcal | P: {meal.get('protein', 0)}g | F: {meal.get('fat', 0)}g | C: {meal.get('carbs', 0)}g\n"
            md += f"- **Key Ingredients**: {', '.join(meal.get('ingredients', []))}\n"
            md += f"- **Instructions/Notes**: {meal.get('instructions', 'None')}\n\n"
        md += "---\n\n"

    # Add Shopping List
    md += "## 🛒 Weekly Shopping List\n\n"
    shopping_list = meal_plan.get("shopping_list", {})
    if isinstance(shopping_list, dict):
        for category, items in shopping_list.items():
            md += f"### {category}\n"
            for item in items:
                md += f"- [ ] {item}\n"
            md += "\n"
    elif isinstance(shopping_list, list):
        for item in shopping_list:
            md += f"- [ ] {item}\n"
            
    return md
