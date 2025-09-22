import streamlit as st
import pandas as pd
import pickle
import time

# Custom CSS for background color and title style
page_bg = """
<style>
body, [data-testid="stAppViewContainer"] {
    background-color: #800080 !important; /* purple background */
    color: #ffffff !important; /* default text color white */
}
[data-testid="stHeader"] {
    background: rgba(0,0,0,0); /* transparent header */
}
h1 {
    color: orange !important;
    text-align: center;
    font-family: 'Arial Black', sans-serif;
}
</style>
"""
st.markdown(page_bg, unsafe_allow_html=True)

# Car animation section
st.markdown("""
<style>
.car-anim-container {
    width: 100%;
    height: 60px;
    position: relative;
    background: linear-gradient(90deg, #800080 60%, #ffa500 100%);
    border-radius: 20px;
    margin-bottom: 20px;
}
.car-emoji {
    font-size: 2.5rem;
    position: absolute;
    top: 10px;
    transition: left 0.1s linear;
}
</style>
""", unsafe_allow_html=True)

st.subheader("Enjoy the ride!")
car_placeholder = st.empty()
progress_bar = st.progress(0)

for i in range(0, 101, 5):
    car_left = int(i * 0.85)
    car_html = f'<div class="car-anim-container"><span class="car-emoji" style="left: {car_left}%">🚗</span></div>'
    car_placeholder.markdown(car_html, unsafe_allow_html=True)
    progress_bar.progress(i)
    time.sleep(0.07)
car_placeholder.markdown('<div class="car-anim-container"><span class="car-emoji" style="left: 85%">🚗</span></div>', unsafe_allow_html=True)
progress_bar.empty()

# Load the trained model
try:
    with open('lasso_regression_model.pkl', 'rb') as file:
        lass_reg_model = pickle.load(file)
except FileNotFoundError:
    st.error("Model file 'lasso_regression_model.pkl' not found. Please make sure the model is saved.")
    st.stop()

# Title of the web app
st.title("Simple Calculator")

# --- Famous Car Companies ---
st.subheader("Worldwide Famous Car Companies")
if "famous_companies" not in st.session_state:
    st.session_state["famous_companies"] = [
        "BMW", "Mercedes-Benz", "Audi", "Toyota", "Honda", "Ford", "Volkswagen", "Chevrolet", "Nissan", "Hyundai",
        "Kia", "Porsche", "Ferrari", "Lamborghini", "Jaguar", "Land Rover", "Mazda", "Subaru", "Tesla", "Volvo"
    ]
fav_company = st.text_input("Add your favourite car company:")
if fav_company:
    if fav_company not in st.session_state["famous_companies"]:
        st.session_state["famous_companies"].append(fav_company)
        st.success(f"Added {fav_company} to the list!")
st.markdown(", ".join(st.session_state["famous_companies"]))

# --- Google Maps Location Viewer ---
st.subheader("Google Maps Location Viewer")
location = st.text_input("Enter a location (e.g., New York, NY):")
if location:
    map_url = f"https://www.google.com/maps?q={location.replace(' ', '+')}&output=embed"
    st.markdown(f"""
        <iframe width='100%' height='350' frameborder='0' style='border:0' src='{map_url}' allowfullscreen></iframe>
    """, unsafe_allow_html=True)

# --- Chatbot Mode ---
import requests
st.sidebar.header("Chatbot Mode")
chat_mode = st.sidebar.checkbox("Enable Chatbot Mode")

if chat_mode:
    st.subheader("🤖 Chatbot Assistant")
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []
    openai_api_key = st.sidebar.text_input("Enter your OpenAI API Key:", type="password")
    user_input = st.text_input("Ask me anything:")
    if user_input and openai_api_key:
        headers = {
            "Authorization": f"Bearer {openai_api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "You are a helpful assistant for car-related questions and general queries."},
                {"role": "user", "content": user_input}
            ]
        }
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data
            )
            if response.status_code == 200:
                answer = response.json()["choices"][0]["message"]["content"]
            else:
                answer = "Sorry, I couldn't get an answer. Check your API key or try again."
        except Exception as e:
            answer = f"Error: {e}"
        st.session_state["chat_history"].append((user_input, answer))
    elif user_input:
        st.session_state["chat_history"].append((user_input, "Please enter your OpenAI API key in the sidebar."))
    for q, a in st.session_state["chat_history"]:
        st.markdown(f"**You:** {q}")
        st.markdown(f"**Bot:** {a}")

# Get input from the user
year = st.number_input("Enter the manufacturing year of the car:", min_value=1900, max_value=2024, value=2015)
present_price = st.number_input("Enter the current selling price (in Lakhs):", min_value=0.0, value=10.0)
kms_driven = st.number_input("Enter the number of kilometers driven:", min_value=0, value=50000)

fuel_type = st.selectbox("Select the fuel type:", ['Petrol', 'Diesel', 'CNG'])
seller_type = st.selectbox("Select the seller type:", ['Dealer', 'Individual'])
transmission = st.selectbox("Select the transmission type:", ['Manual', 'Automatic'])

owner = st.number_input("Enter the number of previous owners (0 for first owner):", min_value=0, value=0)

# Mapping categorical inputs to numerical values
fuel_type_map = {'Petrol':0, 'Diesel':1, 'CNG':2}
seller_type_map = {'Dealer':0, 'Individual':1}
transmission_map = {'Manual':0, 'Automatic':1}

fuel_type_encoded = fuel_type_map[fuel_type]
seller_type_encoded = seller_type_map[seller_type]
transmission_encoded = transmission_map[transmission]

# Create a DataFrame from the input
input_data = pd.DataFrame(
    [[year, present_price, kms_driven, fuel_type_encoded, seller_type_encoded, transmission_encoded, owner]],
    columns=['Year', 'Present_Price', 'Kms_Driven', 'Fuel_Type', 'Seller_Type', 'Transmission', 'Owner']
)


# Predict the selling price and show recommendations
if st.button("Predict Price"):
    predicted_price = lass_reg_model.predict(input_data)
    st.success(f"💰 Predicted Selling Price: {predicted_price[0]:.2f} Lakhs")

    # Simple recommendations system
    recommendations = []
    if year > 2020 and present_price > 15:
        recommendations.append("Consider luxury or premium segment cars for best features and comfort.")
    if kms_driven < 30000:
        recommendations.append("Low mileage! This car is likely in great condition.")
    if owner == 0:
        recommendations.append("First owner cars usually have higher resale value.")
    if fuel_type == 'Petrol' and present_price < 8:
        recommendations.append("Petrol cars are economical for city driving and short distances.")
    if fuel_type == 'Diesel' and kms_driven > 70000:
        recommendations.append("Diesel cars are best for long drives and high mileage.")
    if not recommendations:
        recommendations.append("No specific recommendations. Please check all details before buying.")
    st.info("\n".join(recommendations))
