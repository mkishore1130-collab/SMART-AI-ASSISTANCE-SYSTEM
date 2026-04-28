import streamlit as st
import cv2
import numpy as np
import time
from PIL import Image
import folium
from streamlit_folium import st_folium

from streamlit_geolocation import streamlit_geolocation
from modules.pothole import detect_potholes
from modules.vehicle import detect_vehicles
from modules.traffic import analyze_traffic
from modules.navigation import navigation_system
from modules.drowsiness import detect_drowsiness
from modules.score import calculate_score
from modules.recommendation import get_recommendation



# ================= VOICE =================
try:
    from modules.voice import speak
except:
    def speak(text):
        print(text)

# ================= PAGE =================
st.set_page_config(layout="wide")
st.title("🚗 Smart Driving AI Assistant")

# ================= SESSION =================
if "last_voice" not in st.session_state:
    st.session_state.last_voice = 0
    
if "pothole_locations" not in st.session_state:
    st.session_state.pothole_locations = []

def start_alarm(msg):
    if time.time() - st.session_state.last_voice > 5:
        speak(msg)
        st.session_state.last_voice = time.time()
        
# ================= SIDEBAR =================
mode = st.sidebar.radio(
    "Choose Mode",
    ["🚗 Live AI Driving", "📂 Browse Modules"]
)

# =====================================================
# 🚗 LIVE MODE
# =====================================================
start_time = None

if mode == "🚗 Live AI Driving":

    run = st.checkbox("Start Live System")
    FRAME = st.image([])

    if run:
        cap = cv2.VideoCapture(0)

        while run:
            ret, frame = cap.read()
            if not ret:
                break

            original = frame.copy()

            # Run all AI modules
            frame = detect_potholes(frame)
            frame, emergency = detect_vehicles(frame)
            frame, count, traffic, advice = analyze_traffic(frame)
            frame, drowsy, start_time = detect_drowsiness(frame, start_time)

            pothole = not np.array_equal(original, frame)

            FRAME.image(frame, channels="BGR")

            # Dashboard
            col1, col2, col3 = st.columns(3)
            col1.metric("🚗 Vehicles", count)
            col2.metric("🚦 Traffic", traffic)
            col3.metric("😴 Driver", "Drowsy" if drowsy else "Alert")

            # Risk Score
            score, status, msg = calculate_score(traffic, pothole, drowsy)
            st.subheader("📊 Safety Score")
            st.progress(score / 100)
            st.write(f"{score}/100 - {status}")
            st.info(msg)

            # Suggestions
            recs, final = get_recommendation(traffic, pothole, drowsy, 50)

            st.subheader("🧠 Suggestions")
            for r in recs:
                st.write(r)

            st.success(final)

            # Voice Alerts
            if emergency:
                st.error("🚑 Emergency Vehicle Detected!")
                start_alarm("Emergency vehicle detected")

            if pothole:
                st.error("🚧 Pothole detected!")
                start_alarm("Pothole ahead")

            if drowsy:
                st.error("😴 Driver drowsy!")
                start_alarm("Driver is drowsy")

            time.sleep(0.03)

        cap.release()
        cv2.destroyAllWindows()

# =====================================================
# 📂 BROWSE MODULES
# =====================================================
else:

    module = st.selectbox("Choose Module", [
        "🚧 Road Safety",
        "🚗 Vehicle Detection",
        "🚦 Traffic",
        "🧭 Navigation",
        "😴 Drowsiness"
    ])
    location = streamlit_geolocation()

    if module != "🧭 Navigation":
        uploaded_file = st.file_uploader("Upload Image / Video")
    else:
        uploaded_file = None

    # ================= NAVIGATION =================
    if module == "🧭 Navigation":

        st.subheader("🧭 Smart Navigation")

        start = st.text_input("Start Location", "Chennai")
        end = st.text_input("Destination", "Tirupati")

        col1, col2 = st.columns(2)

        with col1:
            hours = st.number_input("Hours", value=2)

        with col2:
            minutes = st.number_input("Minutes", value=30)

        total_time = hours + (minutes / 60)

        if "nav_result" not in st.session_state:
            st.session_state.nav_result = None

        if st.button("Check Route"):
            st.session_state.nav_result = navigation_system(start, end, total_time)

        if st.session_state.nav_result:

            result = st.session_state.nav_result

            st.markdown("## 🧭 Smart Route Dashboard")

            col1, col2, col3 = st.columns(3)

            col1.metric("📏 Distance", f"{result['distance']} km")
            col2.metric("⏱ Time", result["actual_time"])
            col3.metric("🚗 Speed Needed", f"{result['required_speed']} km/h")

            st.progress(min(result["required_speed"] / 120, 1.0))

            if "🟢" in result["decision"]:
                st.success(result["decision"])
            elif "🟡" in result["decision"]:
                st.warning(result["decision"])
            elif "🟠" in result["decision"]:
                st.warning(result["decision"])
            else:
                st.error(result["decision"])

            st.info(result["suggestion"])

            coords = result["geometry"]
            latlng = [[c[1], c[0]] for c in coords]

            m = folium.Map(location=latlng[0], zoom_start=7)

            folium.PolyLine(
                latlng,
                color="cyan",
                weight=7,
                opacity=0.9
            ).add_to(m)

            folium.Marker(
                latlng[0],
                tooltip="🚩 Start",
                icon=folium.Icon(color="green")
            ).add_to(m)

            folium.Marker(
                latlng[-1],
                tooltip="🏁 Destination",
                icon=folium.Icon(color="red")
            ).add_to(m)

            st_folium(m, height=520, width=950)

    # ================= IMAGE MODE =================
    elif uploaded_file is not None:

        image = Image.open(uploaded_file).convert("RGB")
        frame = np.array(image)

        if module == "🚧 Road Safety":

            original = frame.copy()
            output = detect_potholes(frame)

            st.image(output, caption="Road Safety Output", use_container_width=True)

            pothole_detected = not np.array_equal(original, output)

            if pothole_detected:
                st.error("🚧 Pothole Detected!")
                st.warning("⚠️ Reduce speed immediately")
                st.info("➡️ Hold steering firmly")
                st.info("🚗 Keep safe distance")
                start_alarm("Pothole ahead")

            else:
                st.success("✅ Road looks safe")
                st.info("➡️ Continue driving carefully")

        elif module == "🚗 Vehicle Detection":
            output, emergency = detect_vehicles(frame)

            st.image(output, caption="Vehicle Detection Output", use_container_width=True)

            if emergency:
                st.error("🚑 Emergency Vehicle Detected!")
                st.warning("⬅️ Move left safely")
                st.info("🚗 Give clear path")
                st.info("⚠️ Do not block vehicle")

                start_alarm("Emergency vehicle detected")

            else:
                st.error("🚑 Emergency Vehicle Detected!")
                st.warning("⬅️ Move left safely")
                st.info("🚗 Give clear path")
                st.info("⚠️ Do not block vehicle")
                
                start_alarm("Emergency vehicle detected")

        elif module == "🚦 Traffic":
            output, count, level, advice = analyze_traffic(frame)

            st.image(output, caption="Traffic Analysis Output", use_container_width=True)

            st.subheader(f"🚦 Traffic Status: {level}")
            st.write(f"🚗 Vehicles Count: {count}")

            if "LOW" in level:
                st.success("🟢 Smooth traffic")
                st.info("➡️ Maintain normal speed")
                st.info("✅ Safe driving condition")

            elif "MEDIUM" in level:
                st.warning("🟡 Moderate traffic")
                st.info("⚠️ Reduce speed slightly")
                st.info("➡️ Keep safe distance")
                st.info("🔍 Watch nearby vehicles")

            else:
                st.error("🔴 Heavy traffic detected")
                st.warning("🛑 Slow down immediately")
                st.warning("➡️ Avoid sudden braking")
                st.info("📍 Consider alternate route")

                start_alarm("Heavy traffic slow down")

        elif module == "😴 Drowsiness":
            output, drowsy, _ = detect_drowsiness(frame, time.time() - 3)

            st.image(output, caption="Drowsiness Analysis Output", use_container_width=True)

            if drowsy:
                st.error("😴 Driver Looks Drowsy!")
                st.warning("⚠️ Take rest immediately")
                st.info("☕ Drink water / coffee")
                st.info("🛑 Avoid long continuous driving")

                start_alarm("Driver is drowsy")

            else:
                st.success("✅ Driver looks alert")
                st.info("👀 Eyes open and attentive")


    # ================= CAMERA MODE =================
    else:

        run = st.checkbox("Start Camera")
        FRAME = st.image([])

        if run:
            cap = cv2.VideoCapture(0)
            msg_box = st.empty()

            while run:
                ret, frame = cap.read()
                if not ret:
                    break

                if module == "🚧 Road Safety":
                    original = frame.copy()
                    frame = detect_potholes(frame)

                    FRAME.image(frame, channels="BGR")

                    pothole_detected = not np.array_equal(original, frame)

                    if pothole_detected:
                        msg_box.warning("""
                        🚧 Pothole Ahead!

                        ⚠️ Reduce speed immediately  
                        ➡️ Hold steering firmly  
                        🚗 Keep safe distance  
                        🔄 Change lane if safe
                        """)

                        start_alarm("Pothole ahead")
                        
                        if location:
                            lat = location["latitude"]
                            lon = location["longitude"]
                        else:
                            lat = 13.0827
                            lon = 80.2707

                        st.session_state.pothole_locations.append((lat, lon))

                        # Show map
                        m = folium.Map(location=[lat, lon], zoom_start=14)

                        for loc in st.session_state.pothole_locations:
                            folium.Marker(loc, tooltip="Pothole").add_to(m)

                        st_folium(m, height=350)

                    else:
                        st.success("Take care")

                elif module == "🚗 Vehicle Detection":
                    
                    frame, emergency = detect_vehicles(frame)
                    FRAME.image(frame, channels="BGR")

                    if emergency:
                        msg_box.error("""
                        🚑 Emergency Vehicle Detected!

                        ⬅️ Move left safely  
                        🚗 Give clear path  
                        ⚠️ Do not block vehicle
                        """)
                        
                        start_alarm("Emergency vehicle detected")

                    else:
                        msg_box.success("""
                        ✅ Normal Vehicles Detected

                        ➡️ Maintain lane discipline  
                        🔍 Keep safe distance
                        """)

                elif module == "🚦 Traffic":

                    frame, count, level, advice = analyze_traffic(frame)
                    FRAME.image(frame, channels="BGR")

                    st.subheader(f"🚦 Traffic Status: {level}")
                    st.info(advice)
                    st.write(f"🚗 Vehicles Count: {count}")

                    if "LOW" in level:
                        msg_box.success("""
                        🟢 Smooth Traffic

                        ➡️ Maintain normal speed  
                        ✅ Safe driving condition
                        """)

                    elif "MEDIUM" in level:
                        msg_box.warning("""
                        🟡 Moderate Traffic

                        ⚠️ Reduce speed slightly  
                        ➡️ Keep safe distance  
                        🔍 Watch nearby vehicles
                        """)

                    else:
                        msg_box.error("""
                        🔴 Heavy Traffic Detected

                        🛑 Slow down immediately  
                        ➡️ Avoid sudden braking  
                        📍 Consider alternate route
                        """)

                        start_alarm("Heavy traffic slow down")


                elif module == "😴 Drowsiness":

                    frame, drowsy, start_time = detect_drowsiness(frame, start_time)
                    FRAME.image(frame, channels="BGR")

                    if drowsy:
                        msg_box.error("""
                        😴 Driver Drowsy!

                        ⚠️ Take rest immediately  
                        ☕ Drink water / coffee  
                        🛑 Stop vehicle safely
                        """)
                        
                        start_alarm("Driver is drowsy")

                    else:
                        msg_box.success("✅ Driver alert")
                time.sleep(0.03)

            cap.release()
            cv2.destroyAllWindows()