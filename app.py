import streamlit as st
import json, os
from datetime import datetime

st.set_page_config(page_title="Janata Ki Awaaz", layout="centered")

FILE = "complaints.json"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def load():
    if os.path.exists(FILE):
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    return []

def save(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

st.title("📢 Janata Ki Awaaz")
st.write("Indore - Apni Constituency Ki Awaaz | Daily Complaint Portal")
st.markdown("---")

menu = st.sidebar.selectbox("Menu", ["🏠 Complaint Karein", "📋 Sabhi Shikayatein", "🔐 Admin Panel"])

if menu == "🏠 Complaint Karein":
    st.subheader("Apni Shikayat Darj Karein")
    name = st.text_input("Aapka Naam *")
    phone = st.text_input("Phone Number *")
    ward = st.selectbox("Ward / Area Chunhein", ["Ward 1 - Rajwada", "Ward 2 - Vijay Nagar", "Ward 3 - Palasia", "Ward 4 - Rau", "Ward 5 - Dwarkapuri", "Ward 6 - Other"])
    category = st.selectbox("Category", ["Sadak", "Paani", "Safai", "Light", "Nali / Drainage", "Other"])
    problem = st.text_area("Problem Detail Me Likhein *", placeholder="Jaise: 3 din se paani nahi aa raha, sadak me bada gaddha hai...")
    photo = st.file_uploader("Photo Upload Karein (Proof ke liye)", type=["jpg","png","jpeg"])
    if st.button("✅ Shikayat Submit Karein", use_container_width=True):
        if not name or not phone or not problem.strip():
            st.warning("Kripya Naam, Phone aur Problem bhariye.")
        else:
            photo_path = ""
            if photo:
                photo_path = os.path.join(UPLOAD_DIR, f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{photo.name}")
                with open(photo_path, "wb") as f:
                    f.write(photo.getbuffer())
            data = load()
            data.append({"id": len(data)+1, "name": name, "phone": phone, "ward": ward, "category": category, "text": problem, "photo": photo_path, "status": "Pending ⏳", "date": datetime.now().strftime("%d-%m-%Y %I:%M %p")})
            save(data)
            st.success("Dhanyawad! Aapki shikayat SAVE ho gayi. ID: " + str(len(data)))
            st.balloons()

elif menu == "📋 Sabhi Shikayatein":
    st.subheader("Sabhi Shikayatein - Live")
    data = load()
    f_ward = st.selectbox("Ward se Filter", ["Sabhi"] + sorted(set([d.get("ward","") for d in data])))
    f_status = st.selectbox("Status se Filter", ["Sabhi", "Pending ⏳", "Kaam Chal Raha 🔧", "Ho Gaya ✅"])
    for c in reversed(data):
        if f_ward != "Sabhi" and c.get("ward") != f_ward: continue
        if f_status != "Sabhi" and c.get("status") != f_status: continue
        with st.container(border=True):
            st.write(f"*#{c.get('id')} | {c.get('name')}* - {c.get('ward')}")
            st.write(f"*{c.get('category')}* | Status: *{c.get('status')}*")
            st.write(c.get("text"))
            if c.get("photo") and os.path.exists(c.get("photo")):
                st.image(c.get("photo"), width=300)
            st.caption(f"{c.get('date')} | {c.get('phone')}")

else:
    st.subheader("🔐 Admin Panel - Nagar Nigam / Government")
    pwd = st.text_input("Admin Password", type="password")
    if pwd == "admin123":
        st.success("Admin Login Ho Gaya")
        data = load()
        st.write(f"Total: *{len(data)}* | Pending: *{sum(1 for d in data if d['status']=='Pending ⏳')}* | Ho Gaya: *{sum(1 for d in data if d['status']=='Ho Gaya ✅')}*")
        for c in reversed(data):
            with st.container(border=True):
                st.write(f"#{c.get('id')} - {c.get('name')} | {c.get('ward')} | {c.get('category')}")
                st.write(c.get("text"))
                new_status = st.selectbox(f"Status Badlein - ID {c.get('id')}", ["Pending ⏳","Kaam Chal Raha 🔧","Ho Gaya ✅"], index=["Pending ⏳","Kaam Chal Raha 🔧","Ho Gaya ✅"].index(c.get("status")), key=f"s{c.get('id')}")
                if st.button(f"Update - ID {c.get('id')}", key=f"b{c.get('id')}"):
                                                   if st.button(f"Delete - ID {c.get('id')}", key=f"del{c.get('id')}"):
                    data = [d for d in data if d.get('id') != c.get('id')]
                    save(data)
                    st.rerun()
                    data = [d for d in data if d.get('id') != c.get('id')]
                    save(data)
                    st.rerun()
                    for d in data:
                        if d.get("id")==c.get("id"):
                            d["status"]=new_status
                    save(data)
                    st.rerun()
    elif pwd:
        st.error("Galat Password!")
data = load()
st.success(f"Ab tak kul {len(data)} shikayatein aa chuki hain")
st.download_button("Saari Shikayatein Download Karein", json.dumps(data, ensure_ascii=False, indent=2), file_name="shikayatein.json", mime="application/json")
