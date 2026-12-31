from pathlib import Path
import pandas as pd
import streamlit as st
from google import genai

LOG = Path("questions.csv")
docs = ""
for f in Path("policies").glob("*.txt"):
    docs += f"\n[{f.name}]\n" + f.read_text(encoding="utf-8")

st.title("دليلك")
ask, admin = st.tabs(["اسأل", "لوحة الإدارة"])

with ask:
    with st.form("f"):
        q = st.text_input("وش سؤالك؟")
        send = st.form_submit_button("أرسل")

    if send and q:
        prompt = f"""جاوب باللهجة السعودية من الملفات التالية فقط، اذا لقيت الجواب اكتب بآخره: المصدر: اسم الملف.
إذا ما لقيت الجواب اكتب بالضبط: لا تتوفر لدي معلومة، راجع الموارد البشرية.
{docs}
السؤال: {q}"""
        client = genai.Client()
        r = None
        loading = st.empty()
        loading.caption("أبحث لك عن جواب..")
        for model in ["gemini-3.8-flash", "gemini-3.5-flash"]:
            try:
                r = client.models.generate_content(model=model, contents=prompt, config={"thinking_config": {"thinking_level": "low"}})
                break
            except Exception as e:
                print(model, e)
        loading.empty()
        if r is None:
            st.warning("ما قدرت أجاوب الحين، جرب بعد دقيقة.")
        else:
            st.write(r.text.replace("المصدر:", "\n\nالمصدر:"))
            answered = "لا" if "لا تتوفر لدي معلومة" in r.text else "نعم"
            row = {"السؤال": q, "انجاوب": answered}
            pd.DataFrame([row]).to_csv(LOG, mode="a", header=not LOG.exists(), index=False)

with admin:
    if LOG.exists():
        data = pd.read_csv(LOG)
        st.metric("عدد الأسئلة", len(data))
        st.subheader("أسئلة مالها جواب")
        st.dataframe(data[data["انجاوب"] == "لا"])
    else:
        st.write("ما فيه أسئلة للحين")