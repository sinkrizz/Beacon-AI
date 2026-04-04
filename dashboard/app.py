import streamlit as st
import plotly.graph_objects as go
import time
import pandas as pd
from backend.scoring_engine import score_candidate


AI_PROMPT = """
Ты — AI-ассистент приёмной комиссии университета. Проведи прозрачный анализ кандидата.

Оцени по шкале 0-10:
1. Лидерство
2. Мотивация
3. Инициативность
4. Аналитическое мышление
5. Потенциал роста

Определи тип:
- 🚀 Visionary Leader
- 🔥 Execution-Driven
- 🧠 Analytical Mind
- 🌱 Steady Learner
- 🚫 Low Signal Candidate


Верни ответ в JSON формате:
{
 "leadership": int,
 "motivation": int,
 "initiative": int,
 "analytical_thinking": int,
 "growth_mindset": int,
 "analytical_thinking": int,
 "type": "...",
 "explanation": "...",
 "strengths": ["...", "..."],
 "weaknesses": ["...", "..."]
}

Важно:
- Объясняй решение
- Не делай категоричных утверждений
"""


QUESTIONS = [
    "1. Почему именно inVision U? Что тебя привело сюда?",
    "2. Расскажи о ситуации, где ты проявил инициативу.",
    "3. Какова твоя главная цель на ближайшие 3 года?",
    "4. Опиши момент, когда ты убедил кого-то изменить решение.",
    "5. Как ты реагируешь на неудачи? Приведи конкретный пример.",
    "6. Что именно ты можешь дать команде inVision U?"
]


# --- 1. КОНФИГУРАЦИЯ СТРАНИЦЫ ---
st.set_page_config(
    page_title="inVision U | Beacon AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --- 2. ПОДКЛЮЧЕНИЕ CSS ---
def local_css(file_name: str) -> None:
    try:
        with open(file_name, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.error(f"Файл {file_name} не найден!")


local_css("assets/style.css")


# --- 3. ИНИЦИАЛИЗАЦИЯ СОСТОЯНИЙ ---
def init_session_state() -> None:
    defaults = {
        "app_mode": "Welcome",
        "user_info": {},
        "messages": [],
        "current_step": 0,
        "answers": {},
        "uploaded_essay_name": None,
        "uploaded_cv_name": None,
        "mock_student": {
            "name": "Айгерим Сейткали",
            "score": 8.8,
            "type": "🚀 Visionary Leader",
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
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_candidate_flow() -> None:
    st.session_state.app_mode = "Welcome"
    st.session_state.messages = []
    st.session_state.current_step = 0
    st.session_state.uploaded_essay_name = None
    st.session_state.uploaded_cv_name = None


    if "mock_student" in st.session_state and isinstance(st.session_state.mock_student, dict):
        st.session_state.mock_student.pop("analysis", None)
        st.session_state.mock_student["name"] = "Айгерим Сейткали"
        st.session_state.mock_student["score"] = 8.8
        st.session_state.mock_student["type"] = "🚀 Visionary Leader"


def get_analysis_data() -> dict:
    student_data = st.session_state.get("mock_student", {})
    return student_data.get("analysis", {})


def get_scores(analysis: dict) -> dict:
    scores = analysis.get("scores", {})
    return scores if isinstance(scores, dict) else {}

def compute_final_decision(analysis: dict) -> dict:
    total_score = analysis.get("total_score", 0.0)
    auth_score = analysis.get("authenticity_score", 0)
    growth_type = analysis.get("growth_type", "")
    risks = analysis.get("risks", [])

    manual_review = False
    manual_review_reasons = []

    if auth_score < 5:
        manual_review = True
        manual_review_reasons.append("Низкая аутентичность ответов")

    if "Low Signal" in growth_type:
        manual_review = True
        manual_review_reasons.append("Слабые сигналы потенциала")

    if total_score < 5.5:
        final_decision = "Отклонить"
    elif total_score < 7.5:
        final_decision = "Рассмотреть"
    else:
        final_decision = "Пригласить"

    if "Low Signal" in growth_type:
        final_decision = "Отклонить"

    if auth_score < 4:
        final_decision = "Рассмотреть"
        if "Очень низкая аутентичность" not in manual_review_reasons:
            manual_review_reasons.append("Очень низкая аутентичность")

    if total_score >= 8 and auth_score < 5:
        final_decision = "Рассмотреть"
        if "Высокий балл при низкой аутентичности" not in manual_review_reasons:
            manual_review_reasons.append("Высокий балл при низкой аутентичности")

    if len(risks) >= 3:
        manual_review = True
        manual_review_reasons.append("Повышенное количество рисков в профиле")

    return {
        "final_decision": final_decision,
        "manual_review": manual_review,
        "manual_review_reasons": manual_review_reasons
    }


init_session_state()


# --- 4. SIDEBAR (Навигация) ---
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand-wrapper">
            <span class="brand-title-large">inVision U</span>
            <span class="brand-subtitle-large">Beacon AI</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    if st.button("🏠 Главная (Welcome)", use_container_width=True):
        reset_candidate_flow()
        st.rerun()

    st.markdown("---")
    st.subheader("Для сотрудников")

    if st.button("📊 Insight Report", use_container_width=True):
        st.session_state.app_mode = "Insight Report"
        st.rerun()


# --- ЛОГИКА СТРАНИЦ ---
# ЭТАП 1: WELCOME Screen
if st.session_state.app_mode == "Welcome":
    st.title("Добро пожаловать в inVision U! 🚀")

    st.markdown(
        """
        ### Мы ищем будущих лидеров, а не просто студентов.

        Наша система отбора построена на базе искусственного интеллекта, чтобы процесс подачи заявки был максимально честным, быстрым и глубоким.

        **Как проходит процесс поступления:**

        1. **Регистрация:** Вы указываете базовую информацию о себе.
        2. **Диалог с Кандидатом:** Вы пообщаетесь с нашим ИИ-ассистентом о вашем опыте и лидерстве.
        3. **Документы Заявки:** Загрузка вашего эссе и CV для финального анализа.

        ---
        *Готовы сделать первый шаг к обучению будущего?*
        """
    )

    if st.button("Начать подачу заявки ✨", type="primary", use_container_width=True):
        st.session_state.app_mode = "Registration"
        st.rerun()

# ЭТАП 1.5: REGISTRATION
elif st.session_state.app_mode == "Registration":
    st.title("📝 Анкета кандидата")
    st.info("Пожалуйста, заполните информацию о себе перед началом интервью.")

    with st.form("reg_form"):
        col1, col2 = st.columns(2)

        with col1:
            f_name = st.text_input("Имя*", placeholder="Айгерим")
            l_name = st.text_input("Фамилия*", placeholder="Сейткали")
            b_day = st.date_input("Дата рождения", min_value=pd.to_datetime("1990-01-01"))
            gender = st.selectbox("Пол", ["Мужской", "Женский", "Другое"])

        with col2:
            city = st.text_input("Город*", placeholder="Алматы")
            email = st.text_input("Email*", placeholder="example@mail.com")
            phone = st.text_input("Номер телефона*", placeholder="+7 (707) 000-00-00")

        submitted = st.form_submit_button("Перейти к интервью ➡️", use_container_width=True)

        if submitted:
            if f_name and l_name and email and city and phone and b_day and gender:
                candidate_profile = {
                    "first_name": f_name,
                    "last_name": l_name,
                    "full_name": f"{f_name} {l_name}",
                    "birth_date": str(b_day),
                    "gender": gender,
                    "city": city,
                    "email": email,
                    "phone": phone
                }

                st.session_state.user_info = candidate_profile
                st.session_state.mock_student["profile"] = candidate_profile

                st.session_state.app_mode = "Interview"
                st.session_state.messages = [
                    {
                        "role": "assistant",
                        "content": f"Приятно познакомиться, {f_name}! Давайте начнем.\n\n{QUESTIONS[0]}"
                    }
                ]
                st.rerun()
            else:
                st.error("❗ Пожалуйста, заполните все обязательные поля перед продолжением.")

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
            st.session_state.answers[f"Q{st.session_state.current_step + 1}"] = prompt
            st.session_state.current_step += 1

            if st.session_state.current_step < len(QUESTIONS):
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": QUESTIONS[st.session_state.current_step]
                })
            else:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "Спасибо! Все ответы получены."
                })

            st.rerun()
    else:
        st.success("✅ Ваши ответы записаны.")
        if st.button("Следующий этап: Загрузка документов 📄", type="primary", use_container_width=True):
            st.session_state.app_mode = "Upload"
            st.rerun()

# ЭТАП 3: ЗАГРУЗКА ЭССЕ И CV
elif st.session_state.app_mode == "Upload":
    st.title("📄 Загрузка материалов")
    st.info("Это финальный шаг перед анализом. Загрузите ваши документы.")

    col1, col2 = st.columns(2)

    with col1:
        essay = st.file_uploader("Мотивационное эссе", type=["pdf", "txt", "docx"])

    with col2:
        cv = st.file_uploader("Резюме / CV", type=["pdf"])

    if essay is not None:
        st.session_state.uploaded_essay_name = essay.name
    if cv is not None:
        st.session_state.uploaded_cv_name = cv.name

    if st.button("Запустить финальный AI-анализ ✨", type="primary", use_container_width=True):
        with st.spinner("🚀 Beacon AI анализирует ответы абитуриента..."):
            user_info = st.session_state.get("user_info", {})
            user_name = user_info.get("full_name", "Новый кандидат")

            full_analysis = score_candidate(user_name, st.session_state.answers)  # ← эта строка была удалена!

            st.session_state.candidate_analysis = full_analysis
            st.session_state.candidate_profile = dict(st.session_state.user_info)

            st.session_state.mock_student["analysis"] = full_analysis
            st.session_state.mock_student["profile"] = dict(st.session_state.user_info)
            st.session_state.mock_student["answers"] = dict(st.session_state.answers)

            st.session_state.app_mode = "Success"
            st.rerun()

# ЭТАП 4: СООБЩЕНИЕ ОБ УСПЕХЕ
elif st.session_state.app_mode == "Success":
    st.balloons()
    st.success("### 🎉 Заявка успешно подана!")
    st.markdown(
        """
        **Спасибо за проявленный интерес к inVision U!**

        Ваши ответы и документы переданы приемной комиссии. Мы обязательно свяжемся с вами
        для объявления результатов.
        """
    )

    if st.button("Вернуться на главную"):
        reset_candidate_flow()
        st.rerun()

# ЭТАП 5: INSIGHT REPORT
elif st.session_state.app_mode == "Insight Report":
    user_answers = st.session_state.get("answers", {})
    
    st.title("⚖️ Панель принятия решений")

    with st.expander("📚 Гид по типам потенциала (Growth Types)", expanded=False):
        st.markdown(
            """
            <div class="growth-note note-visionary-leader"><strong>🚀 Visionary Leader</strong> — Кандидат демонстрирует высокий потенциал роста и способность быстро осваивать новые навыки на основе предоставленных данных. Проявляет обучаемость, адаптивность и стремление к развитию.</div>
            <div class="growth-note note-execution-driven"><strong>🔥 Execution-Driven</strong> — Кандидат демонстрирует ориентацию на результат и практическую реализацию задач. По данным анкеты отличается ответственностью и способностью доводить задачи до завершения.</div>
            <div class="growth-note note-analytical-mind"><strong>🧠 Analytical Mind</strong> — На основе ответов кандидат демонстрирует склонность к аналитическому мышлению и системному подходу. Способен структурировать информацию и выявлять закономерности.</div>
            <div class="growth-note note-steady-learner"><strong>🌱 Steady Learner</strong> — Кандидат находится на ранней стадии развития, но демонстрирует искреннюю мотивацию, способность к рефлексии, готовность учиться на ошибках и признаки поступательного роста.</div>
            <div class="growth-note note-low-signal"><strong>🚫 Low Signal Candidate</strong> — Кандидат демонстрирует слабую проработку ответов и отсутствие выраженных сигналов потенциала. Ответы поверхностные, без конкретики и структуры, не прослеживается мотивация, инициативность или способность к анализу.</div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("---")

    tab_list, tab_details = st.tabs(["📋 Список кандидатов", "🔍 Детальный отчет"])

    with tab_list:
        st.write("### 📋 Очередь на рассмотрение")

        profile = st.session_state.get("candidate_profile", {})
        analysis = st.session_state.get("candidate_analysis", {})

        current_user_name = profile.get("full_name", "Новый кандидат")
        current_user_score = analysis.get("total_score", 0)
        current_user_type = analysis.get("growth_type", "---")

        candidates_data = [
            {
                "Имя": current_user_name,
                "Score": f"{current_user_score:.1f}",
                "Type": current_user_type,
                "Статус": "✅ Завершено" if analysis else "⌛ В ожидании"
            },
            {"Имя": "Данияр Касымов", "Score": "7.2", "Type": "🔥 Execution-Driven", "Статус": "Архив"},
            {"Имя": "Мария Иванова", "Score": "5.4", "Type": "🌱 Steady Learner", "Статус": "Архив"}
        ]

        st.dataframe(pd.DataFrame(candidates_data), use_container_width=True, hide_index=True)

    with tab_details:
        profile = st.session_state.get("user_info", {})
        analysis = st.session_state.get("candidate_analysis", {})
        scores = get_scores(analysis)
        answers = st.session_state.get("answers", {})

        st.markdown(
            f"""
            <div class="user-profile-card">
                <h4>👤 Личные данные кандидата</h4>
                <div class="profile-grid">
                    <div class="profile-item"><strong>ФИО:</strong> {profile.get('full_name', '---')}</div>
                    <div class="profile-item"><strong>Город:</strong> {profile.get('city', '---')}</div>
                    <div class="profile-item"><strong>Email:</strong> {profile.get('email', '---')}</div>
                    <div class="profile-item"><strong>Телефон:</strong> {profile.get('phone', '---')}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(f"### 🔍 Аналитический отчет: {profile.get('full_name', 'Кандидат')}")
        summary_col1, summary_col2, summary_col3, summary_col4 = st.columns(4)
        total_score = analysis.get("total_score", 0.0)
        g_type = analysis.get("growth_type", "Не определён")
        auth_score = analysis.get("authenticity_score", 0)
        decision = analysis.get("recommendation", "Ожидание")

        decision_data = compute_final_decision(analysis)
        final_decision = decision_data["final_decision"]
        manual_review = decision_data["manual_review"]
        manual_review_reasons = decision_data["manual_review_reasons"]
                
        with summary_col1:
            st.markdown(
                f"""
                <div class="summary-card summary-score">
                    <div class="summary-label">AI Score</div>
                    <div class="summary-value">{total_score:.1f}/10</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        with summary_col2:
            if "Low Signal" in g_type:
                type_class = "summary-card summary-low"
            elif "Visionary" in g_type:
                type_class = "summary-card summary-visionary"
            elif "Execution" in g_type:
                type_class = "summary-card summary-execution"
            elif "Analytical" in g_type:
                type_class = "summary-card summary-analytical"
            else:
                type_class = "summary-card summary-learner"
                
            st.markdown(
                f"""
                <div class="{type_class}">
                    <div class="summary-label">Тип кандидата</div>
                    <div class="summary-value summary-type">{g_type}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
                    
        with summary_col3:
            if final_decision == "Отклонить":
                decision_class = "summary-card summary-reject"
            elif final_decision == "Пригласить":
                decision_class = "summary-card summary-invite"
            else:
                decision_class = "summary-card summary-hold"

            st.markdown(
                f"""
                <div class="{decision_class}">
                    <div class="summary-label">Финальное решение</div>
                    <div class="summary-value">{final_decision}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with summary_col4:
            if auth_score >= 8:
                auth_class = "summary-card summary-auth-high"
            elif auth_score >= 5:
                auth_class = "summary-card summary-auth-mid"
            else:
                auth_class = "summary-card summary-auth-low"
                
            st.markdown(
                f"""
                <div class="{auth_class}">
                    <div class="summary-label">Аутентичность</div>
                    <div class="summary-value">{auth_score}/10</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        st.markdown("<br>", unsafe_allow_html=True)
        col_rep, col_metrics = st.columns([2, 1])

        with col_rep:
            st.markdown(
                f"""
                <div class="report-card">
                    <h4>🧠 Анализ Beacon AI</h4>
                        <p>{analysis.get('explanation', 'Данные анализа отсутствуют.')}</p>
                        <p><strong>Рекомендация:</strong> {analysis.get('recommendation', 'Ожидание финального этапа...')}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("### 💬 Ответы кандидата")
            answers = st.session_state.get("answers", {})
            for i, q in enumerate(QUESTIONS, start=1):
                answer = answers.get(f"Q{i}", "Нет ответа")
                with st.expander(q):
                    st.write(answer)
                    st.markdown("---")
            
            st.write("### 📊 AI Candidate Profiling (0-10)")
            categories = [
                "Лидерство",
                "Мотивация",
                "Инициативность",
                "Аналитическое мышление",
                "Потенциал роста"
            ]
            values = [
                scores.get("leadership", 0),
                scores.get("motivation", 0),
                scores.get("initiative", 0),
                scores.get("analytical_thinking", 0),
                scores.get("growth_mindset", 0)
            ]
            fig = go.Figure()
            fig.add_trace(
                go.Scatterpolar(
                    r=values + [values[0]],
                    theta=categories + [categories[0]],
                    fill="toself",
                    fillcolor="rgba(26, 82, 118, 0.2)",
                    line=dict(color="#1A5276", width=2),
                    marker=dict(size=8, color="#1A5276")
                )
            )
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                    visible=True, 
                    range=[0, 10], 
                    tickfont=dict(color="#1A5276", size=12, family="Arial") # Правильно: через запятую внутри dict
                    )
                ),
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
                
            st.write("### 📈 Детальные метрики")
            st.progress(scores.get("leadership", 0) / 10, text=f"🧭 Лидерство: {scores.get('leadership', 0)}")
            st.progress(scores.get("motivation", 0) / 10, text=f"🔥 Мотивация: {scores.get('motivation', 0)}")
            st.progress(scores.get("initiative", 0) / 10, text=f"⚡ Инициативность: {scores.get('initiative', 0)}")
            st.progress(
                scores.get("analytical_thinking", 0) / 10,
                text=f"🧠 Аналитическое мышление: {scores.get('analytical_thinking', 0)}"
            )
            st.progress(
                scores.get("growth_mindset", 0) / 10,
                text=f"🚀 Потенциал роста: {scores.get('growth_mindset', 0)}"
            )
                
        with col_metrics:
            st.markdown("---")
            st.write("### 🛡️ Аутентичность")
            auth_score = analysis.get("authenticity_score", 0)
            st.metric("Authenticity", f"{auth_score}/10")
            st.caption(analysis.get("authenticity_explanation", "Нет данных."))

            total_score = analysis.get("total_score", 0.0)
            st.metric("AI Score", f"{total_score:.1f}/10")
            st.progress(min(max(total_score / 10, 0.0), 1.0))

            st.markdown("---")

            g_type = analysis.get("growth_type", "")
            st.write("### 🧬 Тип кандидата") 
            if not g_type:
                st.info("Тип кандидата будет определён после AI-анализа.")
            elif "Low Signal" in g_type:
                st.error(g_type)
            elif "Visionary" in g_type:
                st.success(g_type)
            elif "Execution" in g_type:
                st.warning(g_type)
            elif "Analytical" in g_type:
                st.info(g_type)
            else:
                st.success(g_type)

            g_reasoning = analysis.get(
                "growth_type_reasoning",
                "Анализ профиля кандидата еще не сформирован. Запустите AI-анализ на этапе загрузки документов."
            )

            with st.expander("🔍 Почему такой тип?"):
                st.write(g_reasoning)
                
            st.write("### 📋 Детали проверки:")

            st.write("### 💪 Сильные стороны")
            for s in analysis.get("strengths", ["Нет данных"]):
                st.info(s)

            st.write("### 📉 Зоны роста")
            for r in analysis.get("risks", ["Нет данных"]):
                st.warning(r)

            st.markdown("---")

            st.selectbox("Статус решения", ["Ожидает", "Одобрить ✅", "Отклонить ❌"], key="dec_box")
            if st.button("Зафиксировать", use_container_width=True, type="primary"):
                st.success("Решение сохранено!")
                
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("---")
        st.caption(
                """
                <div style="text-align: center; opacity: 0.7; font-size: 0.85rem; line-height: 1.4;">
                <strong>Примечание:</strong> <br>
                Анализ сформирован моделью Llama-3.1-8b через Groq API.
                ИИ помогает структурировать данные, но финальный выбор остается за приемной комиссией inVision U.
                </div>
                """,
                unsafe_allow_html=True
            )