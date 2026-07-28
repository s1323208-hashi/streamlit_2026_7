# AI Agent code to handle calls to Gemini API for generating structured meal plans.

import os
import json
import logging
import google.generativeai as genai
from demo_data import DEMO_MEAL_PLAN

logger = logging.getLogger(__name__)

def generate_weekly_meal_plan(api_key, user_profile, targets, user_preferences):
    """
    Generate a 1-week structured meal plan using Google Gemini API.
    If API key is missing or call fails, falls back to customized demo data.
    """
    # 1. API Key check - if not provided and not in environment, use demo fallback
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if not key:
        logger.warning("Gemini API key not found. Using fallback demo plan.")
        return get_customized_demo_plan(targets, user_preferences)

    try:
        genai.configure(api_key=key)
        # Using gemini-1.5-flash for fast and reliable structured output
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        # Prepare targets formatting
        target_calories = targets["calories"]
        target_protein = targets["protein"]
        target_fat = targets["fat"]
        target_carbs = targets["carbs"]
        
        prompt = f"""
あなたはプロの栄養士およびAI料理シェフです。ユーザーの身体情報、目標、および好みに合わせて、1週間分（月曜日〜日曜日）のバランスの取れた献立と、週末に一括で買える「買い物リスト」を提案してください。

【ユーザー情報・目標】
- 性別: {user_profile.get('gender')}
- 年齢: {user_profile.get('age')}歳
- 身長: {user_profile.get('height')}cm
- 体重: {user_profile.get('weight')}kg
- ダイエット目標: {user_profile.get('goal')}
- 1日あたりの目標摂取カロリー: 約 {target_calories} kcal (許容誤差 ±100kcal)
- 1日あたりの目標栄養バランス (PFC):
  - タンパク質 (P): {target_protein} g
  - 脂質 (F): {target_fat} g
  - 炭水化物 (C): {target_carbs} g

【ユーザーの個別要望・好み】
"{user_preferences}"

【生成の絶対ルール】
1. 必ず日本語で回答すること。
2. 毎日の食事は「Breakfast（朝食）」「Lunch（昼食）」「Dinner（夕食）」「Snack（間食/補食）」の4つを設定すること。
3. 各食事について、料理名 (name)、カロリー (calories - kcal単位)、タンパク質 (protein - g単位)、脂質 (fat - g単位)、炭水化物 (carbs - g単位)、主な材料リスト (ingredients - 文字列の配列)、簡単な調理法/説明 (instructions) を含めること。
4. 各日 (Monday〜Sunday) について、その日の4つの食事の栄養素の合計値を「totals」として算出し格納すること。
5. 週全体の食材をまとめた「shopping_list」を作成すること。カテゴリは「野菜・くだもの」「肉・魚介類」「卵・大豆・乳製品」「穀物・パン・乾物」「調味料・その他」のように分かりやすく分類すること。
6. 返されるテキストは、他の説明テキストを含まず、以下のJSONフォーマットに完全に準拠していること。JSONのパースエラーが起きないよう有効なJSON形式であること。Markdownの ```json ... ``` などのラッパーは不要で、生テキストでJSONを返してください。

【JSON出力テンプレートフォーマット】
{{
  "Monday": {{
    "meals": {{
      "Breakfast": {{
        "name": "料理名",
        "calories": 400,
        "protein": 25,
        "fat": 10,
        "carbs": 50,
        "ingredients": ["材料1", "材料2"],
        "instructions": "簡単な調理説明"
      }},
      "Lunch": {{ ... }},
      "Dinner": {{ ... }},
      "Snack": {{ ... }}
    }},
    "totals": {{
      "calories": 1600,
      "protein": 100,
      "fat": 40,
      "carbs": 180
    }}
  }},
  "Tuesday": {{ ... }},
  "Wednesday": {{ ... }},
  "Thursday": {{ ... }},
  "Friday": {{ ... }},
  "Saturday": {{ ... }},
  "Sunday": {{ ... }},
  "shopping_list": {{
    "野菜・くだもの": ["トマト", "キャベツ"],
    "肉・魚介類": ["鶏むね肉"],
    "卵・大豆・乳製品": ["卵", "豆腐"],
    "穀物・パン・乾物": ["玄米"],
    "調味料・その他": ["オリーブオイル"]
  }}
}}
"""
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        
        # Parse the JSON response
        result_text = response.text.strip()
        
        # Clean markdown wrappers if any are present despite instructions
        if result_text.startswith("```json"):
            result_text = result_text[7:]
        if result_text.endswith("```"):
            result_text = result_text[:-3]
        result_text = result_text.strip()
        
        data = json.loads(result_text)
        return data
        
    except Exception as e:
        logger.error(f"Failed to generate meal plan with Gemini API: {str(e)}")
        # If call fails, fall back to customized demo data
        return get_customized_demo_plan(targets, user_preferences)

def get_customized_demo_plan(targets, user_preferences):
    """
    Modify the static demo meal plan slightly based on target calories and preferences
    to make the demo experience feel interactive.
    """
    # Create a deep copy of the demo data
    import copy
    plan = copy.deepcopy(DEMO_MEAL_PLAN)
    
    # Calculate adjustment factor based on targets
    # Demo totals are around 1500-1600 kcal.
    # If the user targets are significantly different, we scale the nutrient numbers to make it realistic.
    target_cal = targets["calories"]
    demo_cal_base = 1550.0
    scale_factor = target_cal / demo_cal_base
    
    # Clamp scale factor to reasonable limits (0.7 to 1.5)
    scale_factor = max(0.7, min(1.5, scale_factor))
    
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    for day in days:
        if day in plan:
            day_data = plan[day]
            day_totals = {"calories": 0, "protein": 0, "fat": 0, "carbs": 0}
            
            for meal_type in ["Breakfast", "Lunch", "Dinner", "Snack"]:
                meal = day_data["meals"][meal_type]
                # Scale calorie and macros to fit user targets
                meal["calories"] = round(meal["calories"] * scale_factor)
                meal["protein"] = round(meal["protein"] * scale_factor)
                meal["fat"] = round(meal["fat"] * scale_factor)
                meal["carbs"] = round(meal["carbs"] * scale_factor)
                
                # Accumulate new totals
                day_totals["calories"] += meal["calories"]
                day_totals["protein"] += meal["protein"]
                day_totals["fat"] += meal["fat"]
                day_totals["carbs"] += meal["carbs"]
                
            day_data["totals"] = day_totals
            
    # Add a custom note in the shopping list if preferences are set
    if user_preferences:
        pref_cleaned = user_preferences.strip()
        plan["shopping_list"]["💡 適用されたカスタム要望 (Applied Request)"] = [
            f"「{pref_cleaned}」を考慮した献立が生成されました（※デモモードでは一部スケーリングによる疑似反映となります）。",
            "本物のAI生成を行うには、サイドバーで Gemini API キーを入力するか、環境変数 GEMINI_API_KEY を設定してください。"
        ]
        
    return plan
