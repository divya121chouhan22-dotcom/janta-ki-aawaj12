import streamlit as st
import json, os
from datetime import datetime

st.set_page_config(page_title="Janata Ki Awaaz", page_icon="🇮🇳")
st.title("🇮🇳 Janata Ki Awaaz")
st.write("Apni shikayat yaha likhein, sabko dikhegi")

FILE = "complaints.json"

def load():
    if os.path.exists(FILE):
        with open(FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def save(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

st.subheader("📝 Nayi Shikayat Likhein")
name = st.text_input("Aapka Naam")
ward = st.text_input("Ward / Area")
phone = st.text_input("Phone Number")
text = st.text_area("Shikayat Likhein")
photo = st.file_uploader("Photo Upload Karein", type=["jpg", "png", "jpeg"])

if st.button("Shikayat Darj Karein"):
    if name and text:
        data = load()
        photo_path = ""
        if photo:
            os.makedirs("photos", exist_ok=True)
            photo_path = f"photos/{len(data)+1}_{photo.name}"
            with open(photo_path, "wb") as f:
                f.write(photo.getbuffer())
        new_c = {"id": len(data)+1, "name": name, "ward": ward, "phone": phone, "text": text, "photo": photo_path, "status": "Pending", "date": datetime.now().strftime("%d-%m-%Y %H:%M")}
        data.append(new_c)
        save(data)
        st.success("Shikayat Darj Ho Gayi!")
        st.rerun()
    else:
        st.error("Naam aur Shikayat likhna zaroori hai")

st.divider()
st.subheader("📋 Sabki Shikayatein")
data = load()
st.write(f"Total: **{len(data)}**")
for c in reversed(data):
    with st.container(border=True):
        st.write(f"#{c.get('id')} - {c.get('name')} - {c.get('ward')}")
        st.write(c.get("text"))
        st.write(f"Status: {c.get('status')}")
        if c.get("photo") and os.path.exists(c.get("photo")):
            st.image(c.get("photo"), width=300)
        st.caption(f"{c.get('date')} | {c.get('phone')}")

st.divider()
st.subheader("🔐 Admin Panel")
pwd = st.text_input("Admin Password", type="password")
if pwd == "admin123":
    st.success("Admin Login Ho Gaya")
    data = load()
    st.write(f"Total: **{len(data)}**")
    for c in reversed(data):
        with st.container(border=True):
            st.write(f"#{c.get('id')} - {c.get('name')}")
            st.write(c.get("text"))
            new_status = st.selectbox(f"Status Badlein - ID {c.get('id')}", ["Pending", "Kaam Chal Raha Hai", "Ho Gaya"], key=f"st{c.get('id')}")
            if st.button(f"Update - ID {c.get('id')}", key=f"up{c.get('id')}"):
                for d in data:
                    if d.get("id")==c.get("id"):
                        d["status"]=new_status
                save(data)
                st.rerun()
elif pwd:
    st.error("Galat Password!")
