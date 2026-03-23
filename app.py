import streamlit as st
import pickle
import pandas as pd
from time import sleep
import requests

insights = {"Fair":"Air quality is considered generally safe for most individuals.\nThis category is often associated with clean air and minimal pollutants.", 
            "Poor":"Air quality is still within an acceptable range for most people, but some individuals may experience mild effects like throat irritation or minor respiratory discomfort, especially if exposed for long durations.", 
            "Unhealthy":"Air quality is poor enough that some members of the population may start to experience negative effects, especially those with pre-existing health conditions.<br>The pollutants are often at levels where individuals who are sensitive to air quality might experience discomfort or exacerbated symptoms.", 
            "Very Unhealthy":"Air quality is at a level that can cause serious health effects for the general population, especially sensitive individuals.\nThis is typically seen during wildfires, severe smog, or industrial emissions, where pollutants like ozone and particulate matter are present at harmful concentrations.", 
            "Dangerous":"Air quality is at extremely hazardous levels, likely causing serious health effects for almost everyone, including healthy individuals.\nAir at this level can significantly impact lung and heart function and lead to acute symptoms like shortness of breath, coughing, chest pain, and other respiratory problems. Prolonged exposure can lead to long-term health issues."}

recommendations = {"Fair":"No major precautions are necessary. Continue regular outdoor activities.", 
            "Poor":"No immediate action needed, but consider limiting prolonged outdoor activity.", 
            "Unhealthy":"Sensitive individuals should limit outdoor activities, especially in the afternoon when pollution may peak.<br>Consider postponing any strenuous outdoor exercise or activities during this period, and monitor air quality updates regularly.", 
            "Very Unhealthy":"Limit outdoor exposure, especially during peak pollution times. Consider wearing a mask (e.g., N95) if you must go outside.<br>Avoid any outdoor physical activities. If you must be outside, keep it brief and wear protection to minimize exposure to harmful pollutants.", 
            "Dangerous":"Stay indoors at all costs. Avoid unnecessary outdoor activity, and limit physical exertion indoors as well.<br>If it's essential to go outside, wear a high-quality respirator (N95 or P100) to filter harmful particles."}

def circular_disk_with_text(color, text, border_style, pred_class):
    return f"""
    <div style="display: flex; justify-content: center; align-items: center; flex-direction: column; height: 25vh; text-align: center;">
        <div style="width: 150px; height: 150px; border-radius: 50%; border: 6px {border_style} {color}; display: flex; align-items: center; justify-content: center; font-size: 40px; color: {color}; font-weight: bold; background-color: transparent;">
            {text}
        </div>
        <p style="font-size: 24px; font-weight: bold; color: {color}; text-align: center; margin-top: 20px;">
            The Air Quality is {pred_class}
        </p>
    </div>
    """

@st.cache_resource(show_spinner=False)
def predict(X_in):
    with open('final_model.pkl', 'rb') as file:
        model = pickle.load(file)
    with open('scaler.pkl', 'rb') as file:
        scaler = pickle.load(file)
    input_scaled = scaler.transform(X_in)
    AQI = model.predict(input_scaled)
    return AQI

def main():
    st.title("AQI Prediction")

    from geopy.geocoders import Nominatim
    geolocator = Nominatim(user_agent="my_user_agent")
    city = st.text_input("Enter your city...", "Delhi")
    country ="India"

    if st.button("Precit AQI"):
        with st.spinner("Performing inference..."):
            loc = geolocator.geocode(city+','+ country)
            print("latitude is :-" ,loc.latitude,"\nlongtitude is:-" ,loc.longitude)
            api = 'f880721c5168988b1a853cae0c488474'
            url = f'http://api.openweathermap.org/data/2.5/air_pollution?lat={loc.latitude}&lon={loc.longitude}&appid={api}'
            r = requests.get(url)
            PM10 = r.json()['list'][0]['components']['pm10']/2
            CO = r.json()['list'][0]['components']['co']/100
            PM2_5 = r.json()['list'][0]['components']['pm2_5']/2.5
            NOx = r.json()['list'][0]['components']['no2']
            SO2 = r.json()['list'][0]['components']['so2']
            st.markdown(f'PM10: {PM10}<br>CO: {CO}<br>PM2.5: {PM2_5}<br>NO2: {NOx}<br>SO2: {SO2}', unsafe_allow_html=True)
            X_in = [PM10, CO, PM2_5, NOx, SO2]
            X_in = pd.DataFrame([X_in])
            sleep(3)
            prediction = max((predict(X_in)[0]), 0)
            pred_class = 'Fair' if prediction<50 else "Poor" if prediction<100 else "Unhealthy" if prediction<150 else "Very Unhealthy" if prediction<250 else "Dangerous"
            color = 'green' if prediction<50 else "yellow" if prediction<100 else "red" if prediction<150 else "purple" if prediction<250 else "black"
            st.markdown(circular_disk_with_text(color, int(prediction), 'dashed', pred_class), unsafe_allow_html=True)
            st.markdown("<b>INSIGHTS:</b>", unsafe_allow_html=True)
            st.markdown(insights[pred_class], unsafe_allow_html=True)
            st.markdown("<b>PRECAUTIONARY RECOMMENDATIONS:</b>", unsafe_allow_html=True)
            st.markdown(recommendations[pred_class], unsafe_allow_html=True)

if __name__ == "__main__":
    main() 