import streamlit as st
import requests
import time
import pandas as pd

def analyze_candidate(answers):
    # mock data
    return {
        "motivation": 5,
        "initiative": 4,
        "growth": 5,
        "experience": 3,
        "analytical": 3,
        "type": "🚀 High Growth Potential",
        "explanation": "На основе ответов кандидат демонстрирует высокую мотивацию и способность к развитию. При этом практический опыт ограничен, что указывает на высокий потенциал роста.",
        "strengths": [
            "Высокая мотивация",
            "Инициативность",
            "Способность к обучению"
        ],
        "weaknesses": [
            "Недостаток практического опыта",
        ],
    }

AI_PROMPT = """
Ты — AI-ассистент приёмной комиссии университета. Проведи прозрачный анализ кандидата.

Оцени по шкале 0-5:
1. Мотивация
2. Инициативность
3. Потенциал роста
4. Практический опыт
5. Аналитическое мышление

Определи тип:
- 🚀 High Growth Potential
- 🔥 Execution-driven
- 🧠 Analytical
- 🌱 Early-stage talent

Верни ответ в JSON формате:
{
 "motivation": int,
 "initiative": int,
 "growth": int,
 "experience": int,
 "analytical": int,
 "type": "...",
 "explanation": "...",
 "strengths": ["...", "..."],
 "weaknesses": ["...", "..."],
}

Важно:
- Объясняй решение
- Не делай категоричных утверждений
"""

# --- 1. КОНФИГУРАЦИЯ СТРАНИЦЫ ---
st.set_page_config(
    page_title="inVision U | Beacon AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. ПОДКЛЮЧЕНИЕ CSS ---
def local_css(file_name):
    try:
        with open(file_name, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.error(f"Файл {file_name} не найден!")

local_css("assets/style.css")

# --- 3. ИНИЦИАЛИЗАЦИЯ СОСТОЯНИЙ ---
if "app_mode" not in st.session_state:
    st.session_state.app_mode = "Welcome"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_step" not in st.session_state:
    st.session_state.current_step = 0
if "answers" not in st.session_state:
    st.session_state.answers = {}

if "mock_student" not in st.session_state:
    st.session_state.mock_student = {
        "name": "Айгерим Сейткали",
        "score": 8.8,
        "type": "🚀 High Growth",
        "strengths": "Высокая инициативность, лидерские качества.",
        "answers": {
            "Q1": "inVision U привлекает меня своим подходом к обучению через практику и фокусом на лидерство. Я ищу среду, где технологии пересекаются с управлением, и ваша экосистема кажется идеальным местом для масштабирования моих идей в области EdTech.", 
            "Q2": "На прошлом проекте я заметил, что команда тратит 30% времени на рутинную проверку кода. Я самостоятельно изучил и внедрил систему автоматического тестирования, что ускорило релиз на 2 недели. Я не ждал указаний, так как видел узкое место в процессе.",
            "Q3": "Моя цель — занять позицию Product Lead в крупном технологическом проекте. Я хочу не просто писать код, а определять стратегию продукта, которая будет влиять на тысячи пользователей, и inVision U — это важный фундамент для этого рывка.", 
            "Q4": "В учебном проекте команда хотела использовать сложный стек, который занял бы слишком много времени. Я провел анализ рисков, подготовил сравнительную таблицу и убедил ребят выбрать более гибкое решение, что позволило нам сдать проект вовремя и без багов.",
            "Q5": "Для меня неудача — это прежде всего сигнал о том, что выбранный метод не работает. Когда мой первый стартап не взлетел, я не бросил дело, а провел ретроспективу, выявил ошибки в маркетинге и теперь использую этот опыт, чтобы не повторять их в новых проектах.", 
            "Q6": "Я привнесу в команду сочетание технической экспертизы и умения выстраивать коммуникации. Я готов брать на себя ответственность за сложные блоки работы и делиться знаниями, помогая другим участникам расти вместе со мной."
        }
    }

QUESTIONS = [
    "1. Почему именно inVision U? Что тебя привело сюда?",
    "2. Расскажи о ситуации, где ты проявил инициативу.",
    "3. Какова твоя главная цель на ближайшие 3 года?",
    "4. Опиши момент, когда ты убедил кого-то изменить решение.",
    "5. Как ты реагируешь на неудачи? Приведи конкретный пример.",
    "6. Что именно ты можешь дать команде inVision U?"
]

# --- 4. SIDEBAR (Навигация) ---
with st.sidebar:
    st.markdown("""
        <div class="sidebar-brand-wrapper">
            <span class="brand-title-large">inVision U</span>
            <span class="brand-subtitle-large">Beacon AI</span>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    if st.button("🏠Главная (Welcome)", use_container_width=True):
        st.session_state.app_mode = "Welcome"
   
    st.markdown("---")
    st.subheader("Для сотрудников")
    if st.button("📊Insight Report", use_container_width=True):
        st.session_state.app_mode = "Insight Report"

# --- ЛОГИКА СТРАНИЦ ---

# ЭТАП 1: WELCOME Screen
if st.session_state.app_mode == "Welcome":
    st.title("Добро пожаловать в inVision U! 👋")
    
    st.markdown("""
    ### Мы ищем будущих лидеров, а не просто студентов.
    
    Наша система отбора построена на базе искусственного интеллекта, чтобы процесс подачи заявки был максимально честным, быстрым и глубоким. 
    
    **Как проходит процесс поступления:**
    
    1.  **Диалог с Кандидатом:** Вы пообщаетесь с нашим ИИ-ассистентом. Это не экзамен, а живой диалог, который поможет нам узнать о вашем опыте, лидерских качествах и мотивации.
    
    2.  **Документы Заявки:** Загрузка вашего эссе и CV позволит системе выделить ваши ключевые достижения и сопоставить их с ценностями inVision U.
    
    3.  **Формирование Профиля Таланта:** На основе ваших ответов и документов система создаст ваш персональный цифровой профиль. Это поможет приемной комиссии объективно оценить ваш потенциал и принять решение о приглашении на финальный этап.
    
    ---
    *Готовы сделать первый шаг к обучению будущего?*
    """)
    
    if st.button("Начать подачу заявки 🚀", type="primary", use_container_width=True):
        st.session_state.app_mode = "Interview"
        st.session_state.messages = [{"role": "assistant", "content": QUESTIONS[0]}]
        st.rerun()

# ЭТАП 2: ИНТЕРВЬЮ
elif st.session_state.app_mode == "Interview":
    st.title("💬 AI Intake Agent")
    st.progress(st.session_state.current_step / len(QUESTIONS))

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if st.session_state.current_step < len(QUESTIONS):
        if prompt := st.chat_input("Напиши свой ответ здесь..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.answers[f"Q{st.session_state.current_step+1}"] = prompt
            st.session_state.current_step += 1
            if st.session_state.current_step < len(QUESTIONS):
                st.session_state.messages.append({"role": "assistant", "content": QUESTIONS[st.session_state.current_step]})
            else:
                st.session_state.messages.append({"role": "assistant", "content": "Спасибо! Все ответы получены."})
            st.rerun()
    else:
        # ИСПРАВЛЕНИЕ: Кнопка теперь ведет на этап загрузки
        st.success("✅Ваши ответы записаны.")
        if st.button("Следующий этап: Загрузка документов 📄", type="primary", use_container_width=True):
            st.session_state.app_mode = "Upload"
            st.rerun()

# ЭТАП 3: ЗАГРУЗКА ЭССЕ И CV (НОВОЕ — ДОБАВИЛ СЮДА)
elif st.session_state.app_mode == "Upload":
    st.title("📄 Загрузка материалов")
    st.info("Это финальный шаг перед анализом. Загрузите ваши документы.")
    
    col1, col2 = st.columns(2)
    with col1:
        essay = st.file_uploader("Мотивационное эссе", type=["pdf", "txt", "docx"])
    with col2:
        cv = st.file_uploader("Резюме / CV", type=["pdf"])

    if st.button("Запустить финальный AI-анализ ✨", type="primary", use_container_width=True):
        if essay and cv:
            with st.spinner("ИИ анализирует тексты..."):
                time.sleep(3)
                st.session_state.app_mode = "Success"
                st.rerun()
        else:
            st.warning("Пожалуйста, загрузите оба файла.")

# ЭТАП 4: СООБЩЕНИЕ ОБ УСПЕХЕ
elif st.session_state.app_mode == "Success":
    st.balloons()
    st.success("### 🎉 Заявка успешно подана!")
    st.markdown("""
        **Спасибо за проявленный интерес к inVision U!**
        
        Ваши ответы и документы переданы приемной комиссии. Мы обязательно свяжемся с вами
        для объявления результатов.
        
    """)
    if st.button("Вернуться на главную"):
        st.session_state.app_mode = "Welcome"
        st.session_state.current_step = 0 # Сбрасываем прогресс для нового теста
        st.rerun()

# ЭТАП 5: INSIGHT REPORT
elif st.session_state.app_mode == "Insight Report":
    st.title("⚖️ Панель принятия решений")
    
    # ГАЙД ПО ТИПАМ (Справочник для комиссии)
    with st.expander("📚 Гид по типам потенциала (Growth Types)", expanded=False):
        st.markdown("""
                    <div class="growth-note note-high-growth">
                    <strong>🚀 High Growth Potential</strong> — Кандидат демонстрирует высокий потенциал роста и способность быстро осваивать новые навыки на основе предоставленных данных. Проявляет обучаемость, адаптивность и стремление к развитию.
                    </div>
                    <div class="growth-note note-execution">
                    <strong>🔥 Execution-driven</strong> — Кандидат демонстрирует ориентацию на результат и практическую реализацию задач. По данным анкеты отличается ответственностью и способностью доводить задачи до завершения.
                    </div>
                    <div class="growth-note note-analytical">
                    <strong>🧠 Analytical</strong> — На основе ответов кандидат демонстрирует склонность к аналитическому мышлению и системному подходу. Способен структурировать информацию и выявлять закономерности.
                    </div>
                    <div class="growth-note note-early">
                    <strong>🌱 Early-stage talent</strong> — Кандидат находится на ранней стадии развития, но демонстрирует мотивацию и потенциал к обучению.
                    </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    
    # Разделение на список и детальный просмотр
    tab_list, tab_details = st.tabs(["📋 Список кандидатов", "🔍 Детальный отчет"])
    with tab_list:
        st.write("### Очередь на рассмотрение")
        df = pd.DataFrame([
            {"Имя": "Айгерим Сейткали", "Score": 8.8, "Type": "🚀 High Growth", "Статус": "Завершено"},
            {"Имя": "Данияр Касымов", "Score": 7.2, "Type": "🔥 Execution", "Статус": "В процессе"},
            {"Имя": "Мария Иванова", "Score": 5.4, "Type": "🌱 Early-stage", "Статус": "В процессе"}
        ])
        st.dataframe(df, use_container_width=True, hide_index=True)

    
    with tab_details:
        student = st.session_state.mock_student
        
        if "analysis" not in st.session_state.mock_student:
            # Для демо-версии cтоит Mock Data, так как функции еще нет:
            st.session_state.mock_student["analysis"] = {
                "explanation": "Кандидат демонстрирует высокий уровень самосознания и четкую корреляцию между личными целями и миссией inVision U.",
                "recommendation": "Рекомендовано к зачислению с акцентом на лидерские роли в командных проектах.",
                "motivation": 5, "initiative": 4, "growth": 5, "experience": 3, "analytical": 4,
                "strengths": ["Высокая обучаемость", "Лидерская харизма", "Честность"],
                "weaknesses": ["Недостаток технического бэкграунда"],
                "type": "🚀 High Growth"
            }
        
        analysis = st.session_state.mock_student["analysis"]

        st.markdown(f"### 🔍 Аналитический отчет: {student['name']}")
        
        col_rep, col_metrics = st.columns([2, 1])
        
        with col_rep:
            # Основная карточка анализа
            st.markdown(f"""
                <div class="report-card">
                    <h4>🧠 Анализ AI</h4>
                    <p>{analysis['explanation']}</p>
                    <p><strong>Рекомендация:</strong> {analysis['recommendation']}</p>
                </div>
            """, unsafe_allow_html=True)
            
            # Итоги Интервью
            st.write("### 📝Итоговые ответы кандидата:")
            st.info("Просмотрите полные ответы студента перед изучением оценки по критериям.")
            
            for q_id, answer in student["answers"].items():
                try:
                    # Извлекаем индекс вопроса из Q1, Q2...
                    q_num = int(''.join(filter(str.isdigit, q_id)))
                    question_text = QUESTIONS[q_num - 1]
                except:
                    question_text = "Вопрос из анкеты"

                with st.expander(f"🔹 {q_id}: {question_text}"):
                    st.write(f"**Ответ студента:** {answer}")

            st.markdown("---")

            # Секция с прогресс-барами (критерии)
            st.write("### 📊 Оценка по критериям")
            st.progress(analysis["motivation"] / 5, text=f"Мотивация: {analysis['motivation']}/5")
            st.progress(analysis["initiative"] / 5, text=f"Инициативность: {analysis['initiative']}/5")
            st.progress(analysis["growth"] / 5, text=f"Потенциал роста: {analysis['growth']}/5")
            st.progress(analysis["experience"] / 5, text=f"Практический опыт: {analysis['experience']}/5")
            st.progress(analysis["analytical"] / 5, text=f"Аналитическое мышление: {analysis['analytical']}/5")

        with col_metrics:
            # Общий балл и тип
            st.metric("AI Score", f"{student['score']}/10")
            st.write(f"**Тип роста:** {analysis['type']}")
            
            st.markdown("---")
            st.write("### 💪 Сильные стороны")
            for s in analysis["strengths"]:
                st.info(s)

            st.write("### 📉 Зоны роста")
            for w in analysis["weaknesses"]:
                st.warning(w) 

            st.markdown("---")
            st.write("**Решение комиссии:**")
            decision = st.selectbox("Изменить статус", ["Ожидает решения", "Одобрить ✅", "Обсудить 🟡", "Отклонить ❌"], key="dashboard_dec")
            if st.button("Зафиксировать решение", use_container_width=True, type="primary"):
                st.success(f"Решение сохранено!")

            # --- ФИНАЛЬНЫЙ ФУТЕР (ВНЕ КОЛОНОК) ---
            st.markdown("<br><br>", unsafe_allow_html=True) # Отступ, чтобы отделить от контента
            st.markdown("---")
            # Используем st.caption для мелкого шрифта и HTML для стилизации
            st.caption("""
                       <div style="text-align: center; opacity: 0.7; font-size: 0.85rem; line-height: 1.4;">
                       <strong>Note:</strong> <br>
                       Рекомендации данного ИИ не заменяют человеческое решение. ИИ предоставляет только справочную информацию и помогает анализировать данные. Все окончательные решения должны приниматься исключительно человеком с учетом контекста и профессионального опыта.
                       </div>
                       """, unsafe_allow_html=True)