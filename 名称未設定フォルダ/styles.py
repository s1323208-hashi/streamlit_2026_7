# Custom CSS styles for the Calorie & Meal Planner App

CUSTOM_CSS = """
<style>
/* Global styling adjustments */
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

/* Card Styling for Meals and Days */
.meal-card {
    background: rgba(30, 41, 59, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
}

.meal-card:hover {
    transform: translateY(-2px);
    border-color: #10B981;
    box-shadow: 0 10px 15px -3px rgba(16, 185, 129, 0.1), 0 4px 6px -2px rgba(16, 185, 129, 0.05);
}

/* Day Header */
.day-header {
    font-size: 1.1rem;
    font-weight: 700;
    color: #10B981;
    border-bottom: 2px solid #10B981;
    padding-bottom: 4px;
    margin-bottom: 10px;
}

/* Macro badges */
.macro-badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-right: 4px;
    margin-bottom: 4px;
}

.macro-p {
    background-color: rgba(239, 68, 68, 0.2);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.4);
}

.macro-f {
    background-color: rgba(245, 158, 11, 0.2);
    color: #FBBF24;
    border: 1px solid rgba(245, 158, 11, 0.4);
}

.macro-c {
    background-color: rgba(59, 130, 246, 0.2);
    color: #60A5FA;
    border: 1px solid rgba(59, 130, 246, 0.4);
}

.macro-cal {
    background-color: rgba(16, 185, 129, 0.2);
    color: #34D399;
    border: 1px solid rgba(16, 185, 129, 0.4);
}

/* Calendar Week View Grid */
.calendar-grid {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 12px;
    margin-top: 15px;
}

@media (max-width: 1024px) {
    .calendar-grid {
        grid-template-columns: repeat(4, 1fr);
    }
}

@media (max-width: 768px) {
    .calendar-grid {
        grid-template-columns: 1fr;
    }
}

.calendar-day-box {
    background: #1E293B;
    border-radius: 10px;
    padding: 10px;
    border: 1px solid #334155;
    text-align: center;
    cursor: pointer;
    transition: all 0.2s ease;
}

.calendar-day-box:hover {
    background: #334155;
    border-color: #10B981;
}

.calendar-day-box.active {
    background: rgba(16, 185, 129, 0.1);
    border-color: #10B981;
}

/* Custom stats cards */
.stat-card {
    background: #1E293B;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 15px;
    text-align: center;
}

.stat-val {
    font-size: 1.8rem;
    font-weight: 700;
    color: #10B981;
}

.stat-lbl {
    font-size: 0.85rem;
    color: #94A3B8;
}

/* Sidebar Profile Info */
.sidebar-profile {
    background: rgba(30, 41, 59, 0.5);
    border-radius: 8px;
    padding: 12px;
    margin-top: 10px;
    margin-bottom: 20px;
    border: 1px solid #334155;
}

/* Custom list items for ingredients */
.ingredient-item {
    padding: 6px 12px;
    background: rgba(30, 41, 59, 0.4);
    border-bottom: 1px solid #334155;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.ingredient-item:last-child {
    border-bottom: none;
}

</style>
"""
