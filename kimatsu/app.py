import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import copy

# Import custom modules
from styles import CUSTOM_CSS
from utils import calculate_bmr, calculate_tdee, calculate_targets, format_meal_plan_as_markdown
from ai_agent import generate_weekly_meal_plan
from demo_data import DEMO_MEAL_PLAN

# Page configuration
st.set_page_config(
    page_title="SmartEat AI - カロリー計算＆1週間AI献立提案",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom styling
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialize Session State variables
if 'user_profile' not in st.session_state:
    st.session_state.user_profile = {
        'age': 30,
        'gender': 'Male',
        'height': 172.0,
        'weight': 68.0,
        'activity_level': 'Moderately Active (Exercise 3-5 days/week)',
        'goal': 'Maintain Weight'
    }

if 'api_key' not in st.session_state:
    st.session_state.api_key = ''

if 'user_preferences' not in st.session_state:
    st.session_state.user_preferences = '高タンパク、和食中心、簡単調理'

# Calculate initial targets
if 'targets' not in st.session_state:
    profile = st.session_state.user_profile
    bmr = calculate_bmr(profile['weight'], profile['height'], profile['age'], profile['gender'])
    tdee = calculate_tdee(bmr, profile['activity_level'])
    st.session_state.user_profile['bmr'] = round(bmr)
    st.session_state.user_profile['tdee'] = round(tdee)
    st.session_state.targets = calculate_targets(tdee, profile['goal'])

# Initialize active meal plan (scaled demo data initially)
if 'meal_plan' not in st.session_state:
    from ai_agent import get_customized_demo_plan
    st.session_state.meal_plan = get_customized_demo_plan(
        st.session_state.targets, 
        st.session_state.user_preferences
    )

if 'selected_day' not in st.session_state:
    st.session_state.selected_day = 'Monday'

# Mapping English Days to Japanese Days for UI representation
DAYS_MAP = {
    'Monday': '月曜日',
    'Tuesday': '火曜日',
    'Wednesday': '水曜日',
    'Thursday': '木曜日',
    'Friday': '金曜日',
    'Saturday': '土曜日',
    'Sunday': '日曜日'
}
DAYS_ORDER = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

# ----------------- SIDEBAR: Profile & Settings -----------------
with st.sidebar:
    st.markdown("## 🔑 AI設定 (Gemini API Key)")
    api_key_input = st.text_input(
        "Google Gemini APIキーを入力", 
        value=st.session_state.api_key,
        type="password",
        help="Google AI Studioから取得したAPIキーを入力してください。入力しない場合は、デモモード（サンプルデータ）で動作します。"
    )
    if api_key_input != st.session_state.api_key:
        st.session_state.api_key = api_key_input

    st.markdown("---")
    st.markdown("## 👤 ユーザープロフィール")
    
    # Profile Input Form
    with st.form("profile_form"):
        gender = st.radio("性別", options=["Male", "Female"], index=0 if st.session_state.user_profile['gender'] == 'Male' else 1)
        age = st.number_input("年齢 (歳)", min_value=1, max_value=120, value=st.session_state.user_profile['age'])
        height = st.number_input("身長 (cm)", min_value=50.0, max_value=250.0, value=st.session_state.user_profile['height'], step=0.1)
        weight = st.number_input("体重 (kg)", min_value=10.0, max_value=300.0, value=st.session_state.user_profile['weight'], step=0.1)
        
        activity_levels = [
            "Sedentary (Little or no exercise)",
            "Lightly Active (Exercise 1-3 days/week)",
            "Moderately Active (Exercise 3-5 days/week)",
            "Very Active (Hard exercise 6-7 days/week)",
            "Extra Active (Very intense exercise, physical job)"
        ]
        curr_act_idx = activity_levels.index(st.session_state.user_profile['activity_level']) if st.session_state.user_profile['activity_level'] in activity_levels else 0
        activity_level = st.selectbox("日頃の活動レベル", options=activity_levels, index=curr_act_idx)
        
        goals = [
            "Lose Weight (Deficit)",
            "Maintain Weight",
            "Gain Weight (Surplus)"
        ]
        curr_goal_idx = goals.index(st.session_state.user_profile['goal']) if st.session_state.user_profile['goal'] in goals else 1
        goal = st.selectbox("体重目標", options=goals, index=curr_goal_idx)
        
        submit_btn = st.form_submit_button("プロフィールを更新して計算")
        
        if submit_btn:
            # Recalculate
            bmr = calculate_bmr(weight, height, age, gender)
            tdee = calculate_tdee(bmr, activity_level)
            
            st.session_state.user_profile = {
                'age': age,
                'gender': gender,
                'height': height,
                'weight': weight,
                'activity_level': activity_level,
                'goal': goal,
                'bmr': round(bmr),
                'tdee': round(tdee)
            }
            
            st.session_state.targets = calculate_targets(tdee, goal)
            
            # Auto scale the current plan when profiles change so UI remains consistent
            from ai_agent import get_customized_demo_plan
            st.session_state.meal_plan = get_customized_demo_plan(
                st.session_state.targets, 
                st.session_state.user_preferences
            )
            st.success("プロフィールと目標数値を更新しました！")

    # Display dynamic targets in Sidebar
    st.markdown("### 📊 あなたの1日あたりの目標")
    st.markdown(f"""
    <div class="sidebar-profile">
        <p style='margin:0; font-size:0.9rem;'>基礎代謝量 (BMR): <b>{st.session_state.user_profile['bmr']} kcal</b></p>
        <p style='margin:0; font-size:0.9rem;'>消費カロリー (TDEE): <b>{st.session_state.user_profile['tdee']} kcal</b></p>
        <h4 style='margin-top:10px; margin-bottom:5px; color:#10B981;'>目標摂取量</h4>
        <p style='margin:0; font-size:1.3rem; font-weight:bold;'>{st.session_state.targets['calories']} <span style='font-size:0.9rem;'>kcal</span></p>
        <div style='display:flex; justify-content:space-between; margin-top:8px;'>
            <span style='font-size:0.8rem;'>P (タンパク質): <b>{st.session_state.targets['protein']}g</b></span>
            <span style='font-size:0.8rem;'>F (脂質): <b>{st.session_state.targets['fat']}g</b></span>
            <span style='font-size:0.8rem;'>C (炭水化物): <b>{st.session_state.targets['carbs']}g</b></span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ----------------- MAIN APP HEADER -----------------
st.markdown("""
<div style='display:flex; align-items:center; gap:15px; margin-bottom:10px;'>
    <span style='font-size:3rem;'>🥗</span>
    <div>
        <h1 style='margin:0; color:#10B981; font-family:"Outfit", sans-serif;'>SmartEat AI</h1>
        <p style='margin:0; color:#94A3B8; font-size:1.1rem;'>AIカロリー計算 ＆ パーソナライズ1週間献立プランナー</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- AI PROMPT GENERATOR SECTION -----------------
st.markdown("### ✍️ AIに献立の要望を伝える")
pref_text = st.text_area(
    "アレルギー、苦手な食材、PFCの追加要望、料理ジャンルの好み（和食・洋食・中華）、調理時間など、希望する内容を何でも自由に入力してください：",
    value=st.session_state.user_preferences,
    placeholder="例：高タンパク、和食中心、魚は週2回以上、1食あたりの調理時間は20分以内。アレルギーはありません。",
    height=80
)

col_gen1, col_gen2 = st.columns([3, 1])
with col_gen1:
    st.info("💡 **ヒント**: Gemini APIキーが未入力の場合は、デモプランが自動的にご希望の目標カロリーに合わせてスケーリング調整されます。")
with col_gen2:
    generate_btn = st.button("✨ 1週間の献立をAI生成", use_container_width=True, type="primary")

if generate_btn:
    st.session_state.user_preferences = pref_text
    with st.spinner("🧠 AI栄養士が献立を設計中... (約10〜15秒ほどかかります)"):
        new_plan = generate_weekly_meal_plan(
            st.session_state.api_key,
            st.session_state.user_profile,
            st.session_state.targets,
            st.session_state.user_preferences
        )
        if new_plan:
            st.session_state.meal_plan = new_plan
            st.toast("1週間分の献立が正常に作成されました！", icon="🎉")
        else:
            st.error("献立の生成に失敗しました。一時的なエラーまたはAPIキーが無効の可能性があります。")

st.markdown("---")

# ----------------- TABS: Calendar, Analysis, Shopping List -----------------
tab_calendar, tab_charts, tab_shopping = st.tabs([
    "📅 カレンダー＆献立詳細", 
    "📊 栄養分析ダッシュボード", 
    "🛒 お買い物リスト・管理"
])

# ----------------- TAB 1: CALENDAR VIEW -----------------
with tab_calendar:
    st.markdown("### 📆 1週間の献立カレンダー")
    st.write("各曜日を選択すると、下部に詳細メニュー・レシピと栄養グラフが表示されます。")
    
    # Render the Weekly Grid at the top
    grid_cols = st.columns(7)
    for idx, day_key in enumerate(DAYS_ORDER):
        day_name_ja = DAYS_MAP[day_key]
        day_data = st.session_state.meal_plan.get(day_key, {})
        day_totals = day_data.get('totals', {'calories': 0, 'protein': 0, 'fat': 0, 'carbs': 0})
        
        # Determine button state (active or inactive)
        is_active = st.session_state.selected_day == day_key
        border_style = "border: 2px solid #10B981; background: rgba(16, 185, 129, 0.15);" if is_active else "border: 1px solid #334155;"
        
        with grid_cols[idx]:
            # Custom container using HTML and streamlit button
            st.markdown(f"""
            <div style='text-align:center; padding:10px; border-radius:10px; {border_style} margin-bottom:10px;'>
                <p style='margin:0; font-weight:bold; color:{"#10B981" if is_active else "#F8FAFC"};'>{day_name_ja}</p>
                <p style='margin:0; font-size:1.1rem; font-weight:700;'>{day_totals.get('calories', 0)} <span style='font-size:0.75rem;'>kcal</span></p>
                <div style='margin-top:5px; font-size:0.75rem; color:#94A3B8;'>
                    P:{day_totals.get('protein', 0)}g | F:{day_totals.get('fat', 0)}g
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Clickable trigger button for changing active day
            if st.button(f"詳細を表示 - {day_name_ja[:2]}", key=f"btn_{day_key}", use_container_width=True):
                st.session_state.selected_day = day_key
                st.rerun()

    # Detailed Daily View
    active_day = st.session_state.selected_day
    active_day_ja = DAYS_MAP[active_day]
    
    st.markdown(f"## 📋 {active_day_ja} ({active_day}) の詳細献立")
    
    day_data = st.session_state.meal_plan.get(active_day, {})
    meals = day_data.get('meals', {})
    totals = day_data.get('totals', {'calories': 0, 'protein': 0, 'fat': 0, 'carbs': 0})
    
    # Metric Summary for Selected Day
    col_t1, col_t2, col_t3, col_t4 = st.columns(4)
    # Calories metric
    cal_diff = totals.get('calories', 0) - st.session_state.targets['calories']
    cal_delta_str = f"{cal_diff:+} kcal (目標差)"
    col_t1.metric("総摂取カロリー", f"{totals.get('calories', 0)} kcal", delta=cal_delta_str, delta_color="inverse")
    
    col_t2.metric("タンパク質 (P)", f"{totals.get('protein', 0)} g", delta=f"{totals.get('protein', 0) - st.session_state.targets['protein']:+} g")
    col_t3.metric("脂質 (F)", f"{totals.get('fat', 0)} g", delta=f"{totals.get('fat', 0) - st.session_state.targets['fat']:+} g", delta_color="inverse")
    col_t4.metric("炭水化物 (C)", f"{totals.get('carbs', 0)} g", delta=f"{totals.get('carbs', 0) - st.session_state.targets['carbs']:+} g", delta_color="inverse")

    # Render meals as interactive cards with a manual editor option
    meal_types = ["Breakfast", "Lunch", "Dinner", "Snack"]
    meal_icons = {"Breakfast": "🍳 朝食", "Lunch": "🍱 昼食", "Dinner": "🍽️ 夕食", "Snack": "🍪 間食・おやつ"}
    
    st.markdown("### 🥗 食事メニュー一覧")
    
    # 2x2 grid for meals
    m_cols = st.columns(2)
    for idx, meal_type in enumerate(meal_types):
        meal = meals.get(meal_type, {'name': '未設定', 'calories': 0, 'protein': 0, 'fat': 0, 'carbs': 0, 'ingredients': [], 'instructions': ''})
        col_to_use = m_cols[idx % 2]
        
        with col_to_use:
            st.markdown(f"""
            <div class="meal-card">
                <h3 style='margin-top:0; margin-bottom:8px; color:#10B981;'>{meal_icons[meal_type]} : {meal.get('name')}</h3>
                <div style='margin-bottom:10px;'>
                    <span class="macro-badge macro-cal">{meal.get('calories')} kcal</span>
                    <span class="macro-badge macro-p">P: {meal.get('protein')}g</span>
                    <span class="macro-badge macro-f">F: {meal.get('fat')}g</span>
                    <span class="macro-badge macro-c">C: {meal.get('carbs')}g</span>
                </div>
                <p style='margin-bottom:6px; font-size:0.9rem;'><b>🛒 主な食材:</b> {', '.join(meal.get('ingredients', []))}</p>
                <p style='margin-bottom:0; font-size:0.85rem; color:#E2E8F0; line-height:1.4;'><b>📖 作り方・メモ:</b> {meal.get('instructions')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Interactive Expander for Editing this meal
            with st.expander(f"✏️ {meal_type} を手動で修正する", expanded=False):
                with st.form(f"edit_form_{active_day}_{meal_type}"):
                    new_name = st.text_input("料理名", value=meal.get('name'))
                    new_cal = st.number_input("カロリー (kcal)", min_value=0, value=int(meal.get('calories')))
                    col_ed1, col_ed2, col_ed3 = st.columns(3)
                    new_p = col_ed1.number_input("タンパク質 (g)", min_value=0, value=int(meal.get('protein')))
                    new_f = col_ed2.number_input("脂質 (g)", min_value=0, value=int(meal.get('fat')))
                    new_c = col_ed3.number_input("炭水化物 (g)", min_value=0, value=int(meal.get('carbs')))
                    
                    new_ing_str = st.text_area("食材 (カンマ区切り)", value=", ".join(meal.get('ingredients', [])))
                    new_inst = st.text_area("作り方・メモ", value=meal.get('instructions', ''))
                    
                    save_meal = st.form_submit_button("保存してカレンダーに反映")
                    if save_meal:
                        # Update session state meal plan directly
                        st.session_state.meal_plan[active_day]['meals'][meal_type] = {
                            'name': new_name,
                            'calories': new_cal,
                            'protein': new_p,
                            'fat': new_f,
                            'carbs': new_c,
                            'ingredients': [x.strip() for x in new_ing_str.split(",") if x.strip()],
                            'instructions': new_inst
                        }
                        
                        # Recalculate totals for this day
                        day_meals = st.session_state.meal_plan[active_day]['meals']
                        st.session_state.meal_plan[active_day]['totals'] = {
                            'calories': sum(day_meals[m]['calories'] for m in day_meals),
                            'protein': sum(day_meals[m]['protein'] for m in day_meals),
                            'fat': sum(day_meals[m]['fat'] for m in day_meals),
                            'carbs': sum(day_meals[m]['carbs'] for m in day_meals),
                        }
                        st.success("メニューを修正しました！")
                        st.rerun()

# ----------------- TAB 2: NUTRITION DASHBOARD -----------------
with tab_charts:
    st.markdown("### 📊 1週間の栄養・カロリー分析ダッシュボード")
    
    # 1. Prepare data for plotting
    days_list = []
    calories_list = []
    protein_list = []
    fat_list = []
    carbs_list = []
    
    for d in DAYS_ORDER:
        day_totals = st.session_state.meal_plan.get(d, {}).get('totals', {'calories': 0, 'protein': 0, 'fat': 0, 'carbs': 0})
        days_list.append(DAYS_MAP[d])
        calories_list.append(day_totals.get('calories', 0))
        protein_list.append(day_totals.get('protein', 0))
        fat_list.append(day_totals.get('fat', 0))
        carbs_list.append(day_totals.get('carbs', 0))
        
    df_weekly = pd.DataFrame({
        '曜日': days_list,
        'カロリー (kcal)': calories_list,
        'タンパク質 (g)': protein_list,
        '脂質 (g)': fat_list,
        '炭水化物 (g)': carbs_list
    })
    
    # Render Plotly bar chart for Calorie comparison
    fig_cal = go.Figure()
    
    # Add Planned Calorie Bar
    fig_cal.add_trace(go.Bar(
        x=df_weekly['曜日'],
        y=df_weekly['カロリー (kcal)'],
        name='計画カロリー',
        marker_color='#10B981',
        text=df_weekly['カロリー (kcal)'],
        textposition='outside'
    ))
    
    # Add Target Calorie Line
    fig_cal.add_trace(go.Scatter(
        x=df_weekly['曜日'],
        y=[st.session_state.targets['calories']] * 7,
        mode='lines',
        name='目標カロリー',
        line=dict(color='#EF4444', width=3, dash='dash')
    ))
    
    fig_cal.update_layout(
        title='日別の計画カロリー vs 目標カロリー',
        xaxis_title='曜日',
        yaxis_title='カロリー (kcal)',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#F8FAFC'),
        legend=dict(x=0.01, y=0.99),
        margin=dict(l=40, r=40, t=60, b=40)
    )
    
    st.plotly_chart(fig_cal, use_container_width=True)
    
    st.markdown("---")
    
    # 2. Macro Balance Comparison Chart
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        # Pie chart for target macro split
        target_splits = st.session_state.targets['splits']
        labels = ['タンパク質 (P)', '脂質 (F)', '炭水化物 (C)']
        values = [target_splits['protein'], target_splits['fat'], target_splits['carbs']]
        
        fig_pie_target = px.pie(
            values=values,
            names=labels,
            title='目標のPFCバランス (カロリー比)',
            color_discrete_sequence=['#EF4444', '#F59E0B', '#3B82F6'],
            hole=0.4
        )
        fig_pie_target.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#F8FAFC')
        )
        st.plotly_chart(fig_pie_target, use_container_width=True)
        
    with col_chart2:
        # Calculate actual macro balance (convert grams to calories first)
        # Protein: 4 kcal/g, Fat: 9 kcal/g, Carbs: 4 kcal/g
        total_p_g = sum(protein_list)
        total_f_g = sum(fat_list)
        total_c_g = sum(carbs_list)
        
        total_p_kcal = total_p_g * 4
        total_f_kcal = total_f_g * 9
        total_c_kcal = total_c_g * 4
        
        total_kcal = total_p_kcal + total_f_kcal + total_c_kcal
        
        if total_kcal > 0:
            actual_values = [total_p_kcal/total_kcal, total_f_kcal/total_kcal, total_c_kcal/total_kcal]
        else:
            actual_values = [0, 0, 0]
            
        fig_pie_actual = px.pie(
            values=actual_values,
            names=labels,
            title='計画の平均PFCバランス (カロリー比)',
            color_discrete_sequence=['#EF4444', '#F59E0B', '#3B82F6'],
            hole=0.4
        )
        fig_pie_actual.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#F8FAFC')
        )
        st.plotly_chart(fig_pie_actual, use_container_width=True)

    # 3. Macro Breakdown table
    st.markdown("### 📊 週間の栄養数値データ一覧")
    st.dataframe(df_weekly, use_container_width=True, hide_index=True)

# ----------------- TAB 3: SHOPPING LIST & EXPORT -----------------
with tab_shopping:
    st.markdown("### 🛒 週末まとめ買いショッピングリスト")
    st.write("1週間分の献立に必要な食材をカテゴリ別にまとめました。購入したものはチェックを入れて管理できます。")
    
    shopping_list = st.session_state.meal_plan.get('shopping_list', {})
    
    if shopping_list:
        # Render categorized list
        s_cols = st.columns(len(shopping_list) if len(shopping_list) > 0 else 1)
        for s_idx, (category, items) in enumerate(shopping_list.items()):
            # Fallback to column layout if there are multiple categories
            col_to_use = s_cols[s_idx % len(s_cols)]
            with col_to_use:
                st.markdown(f"#### 📦 {category}")
                for item_idx, item in enumerate(items):
                    # Checkbox for checking off purchased items
                    st.checkbox(item, key=f"shop_{category}_{item_idx}")
    else:
        st.info("ショッピングリストが空です。献立を生成すると自動的にリストが作成されます。")

    st.markdown("---")
    st.markdown("### 💾 献立プランのエクスポート")
    st.write("作成された1週間分の献立とショッピングリストをテキストファイル (Markdown形式) としてダウンロードできます。")
    
    # Generate markdown string
    md_content = format_meal_plan_as_markdown(
        st.session_state.meal_plan,
        st.session_state.user_profile,
        st.session_state.targets
    )
    
    st.download_button(
        label="📥 1週間の献立プランをダウンロード (.md)",
        data=md_content,
        file_name="my_ai_meal_plan.md",
        mime="text/markdown",
        use_container_width=True
    )
