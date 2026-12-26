import streamlit as st
import PyPDF2
import requests
import io
from gtts import gTTS
import os

st.set_page_config(page_title="AI Study Helper", page_icon="📚", layout="wide")

st.title("📚 AI Study Helper")
st.markdown("อัปโหลดไฟล์เอกสาร แล้วให้ AI สรุป ทำคำถาม และสร้างสคริปต์อธิบายสำหรับวิดีโอ")

# Sidebar for API key
st.sidebar.header("ตั้งค่า")
api_key = st.sidebar.text_input("Typhoon API Key", type="password", help="รับฟรีที่ https://opentyphoon.ai")
model = st.sidebar.selectbox("โมเดล", ["typhoon-v2.1-12b-instruct", "typhoon-v2.5-30b-a3b-instruct"])

def call_typhoon(prompt, system="คุณเป็นผู้ช่วยการศึกษาที่เป็นมิตรและอธิบายง่าย"):
    if not api_key:
        st.error("กรุณาใส่ API Key ก่อน")
        return None
    url = "https://api.opentyphoon.ai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1024,
        "temperature": 0.5
    }
    try:
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาด: {e}")
        return None

def extract_text(uploaded_file):
    if uploaded_file.type == "application/pdf":
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
        return text
    elif uploaded_file.type == "text/plain":
        return uploaded_file.read().decode("utf-8")
    else:
        st.error("รองรับเฉพาะ PDF และ TXT")
        return None

uploaded_file = st.file_uploader("อัปโหลดไฟล์ PDF หรือ TXT", type=["pdf", "txt"])

if uploaded_file:
    with st.spinner("กำลังอ่านไฟล์..."):
        text = extract_text(uploaded_file)
    
    if text:
        st.subheader("ข้อความที่ดึงได้ (ตัวอย่าง)")
        st.text_area("", text[:2000] + ("..." if len(text) > 2000 else ""), height=150)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📝 สรุปเนื้อหา", use_container_width=True):
                with st.spinner("กำลังสรุป..."):
                    prompt = f"สรุปเนื้อหาต่อไปนี้ให้เข้าใจง่าย เป็นภาษาไทย เป็นข้อๆ สั้นๆ:\n\n{text[:8000]}"
                    summary = call_typhoon(prompt)
                    if summary:
                        st.session_state.summary = summary
                        st.success("สรุปเสร็จแล้ว!")
                        st.markdown(summary)
        
        with col2:
            if st.button("❓ สร้างคำถาม", use_container_width=True):
                with st.spinner("กำลังสร้างคำถาม..."):
                    prompt = f"จากเนื้อหานี้ สร้างคำถามแบบเลือกตอบ 5 ข้อ พร้อมตัวเลือกและคำตอบที่ถูกต้อง เป็นภาษาไทย:\n\n{text[:8000]}"
                    questions = call_typhoon(prompt)
                    if questions:
                        st.session_state.questions = questions
                        st.success("คำถามพร้อมแล้ว!")
                        st.markdown(questions)
        
        with col3:
            if st.button("🎥 สคริปต์วิดีโออธิบาย", use_container_width=True):
                with st.spinner("กำลังสร้างสคริปต์..."):
                    prompt = f"เขียนสคริปต์อธิบายเนื้อหานี้แบบสนุกและเข้าใจง่ายสำหรับเด็ก/นักเรียน ความยาวประมาณ 1-2 นาที เป็นภาษาไทย ใช้ภาษาพูด:\n\n{text[:6000]}"
                    script = call_typhoon(prompt, system="คุณเป็นครูที่อธิบายเก่งและสนุก")
                    if script:
                        st.session_state.script = script
                        st.success("สคริปต์พร้อมแล้ว!")
                        st.markdown(script)
                        
                        # Generate audio
                        if st.button("🔊 สร้างเสียงอธิบาย"):
                            try:
                                tts = gTTS(text=script[:500], lang='th')
                                audio_path = "/tmp/explanation.mp3"
                                tts.save(audio_path)
                                st.audio(audio_path)
                            except Exception as e:
                                st.warning(f"สร้างเสียงไม่ได้ (อาจต้องเชื่อมต่ออินเทอร์เน็ต): {e}")

if "summary" in st.session_state:
    st.divider()
    st.subheader("📝 สรุป")
    st.markdown(st.session_state.summary)

if "questions" in st.session_state:
    st.divider()
    st.subheader("❓ คำถาม")
    st.markdown(st.session_state.questions)

if "script" in st.session_state:
    st.divider()
    st.subheader("🎥 สคริปต์อธิบาย")
    st.markdown(st.session_state.script)
    st.info("นำสคริปต์นี้ไปใช้กับเครื่องมือสร้างวิดีโอ AI เช่น Grok Imagine, Runway หรือ CapCut เพื่อทำคลิปได้เลย!")

st.sidebar.markdown("---")
st.sidebar.markdown("**วิธีใช้:**")
st.sidebar.markdown("1. สมัคร Typhoon API ฟรีที่ opentyphoon.ai")
st.sidebar.markdown("2. ใส่ API Key")
st.sidebar.markdown("3. อัปโหลดไฟล์")
st.sidebar.markdown("4. กดปุ่มที่ต้องการ")
st.sidebar.markdown("**หมายเหตุ:** สำหรับวิดีโอเต็มรูปแบบ ใช้สคริปต์ไปสร้างในเครื่องมืออื่น")
