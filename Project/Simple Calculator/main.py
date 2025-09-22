# ...existing code will be copied here...
import streamlit as st
import pandas as pd
import pickle
import openai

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

# Load the trained model
try:
	with open('lasso_regression_model.pkl', 'rb') as file:
		lass_reg_model = pickle.load(file)
except FileNotFoundError:
	st.error("Model file 'lasso_regression_model.pkl' not found. Please make sure the model is saved.")
	st.stop()


# --- Chatbot UI ---
st.title("🧮 Simple Calculator App + AI Chatbot")
st.markdown("""
#### Now you can use voice commands to fill the form!
Click the **Voice Input** button and speak your values (e.g. "Year 2018, Price 12, Kms 40000, Petrol, Dealer, Manual, Owner 1").

#### Ask any question below and get an AI answer!
""", unsafe_allow_html=True)

if 'chat_history' not in st.session_state:
	st.session_state['chat_history'] = []

user_input = st.text_input("Ask the AI chatbot anything:")
if st.button("Send Question") and user_input:
	st.session_state['chat_history'].append(("You", user_input))
	with st.spinner("AI is thinking..."):
		try:
			# You must set your OpenAI API key here
			openai.api_key = st.secrets["openai_api_key"] if "openai_api_key" in st.secrets else "YOUR_OPENAI_API_KEY"
			response = openai.ChatCompletion.create(
				model="gpt-3.5-turbo",
				messages=[{"role": "user", "content": user_input}]
			)
			answer = response.choices[0].message.content
		except Exception as e:
			answer = f"Error: {e}"
		st.session_state['chat_history'].append(("AI", answer))

if st.session_state['chat_history']:
	st.markdown("### Chat History")
	for speaker, msg in st.session_state['chat_history']:
		st.markdown(f"**{speaker}:** {msg}")

voice_result = None
if st.button("Voice Input"):
	st.info("Listening... Please speak your car details.")
	import speech_recognition as sr
	recognizer = sr.Recognizer()
	with sr.Microphone() as source:
		audio = recognizer.listen(source, timeout=5)
	try:
		voice_result = recognizer.recognize_google(audio)
		st.success(f"You said: {voice_result}")
	except Exception as e:
		st.error(f"Voice recognition failed: {e}")

# --- Input fields with voice support ---
default_year = 2015
default_price = 10.0
default_kms = 50000
default_fuel = 'Petrol'
default_seller = 'Dealer'
default_trans = 'Manual'
default_owner = 0

if voice_result:
	import re
	try:
		year_match = re.search(r'year\s*(\d{4})', voice_result, re.I)
		price_match = re.search(r'price\s*(\d+(\.\d+)?)', voice_result, re.I)
		kms_match = re.search(r'kms?\s*(\d+)', voice_result, re.I)
		fuel_match = re.search(r'(petrol|diesel|cng)', voice_result, re.I)
		seller_match = re.search(r'(dealer|individual)', voice_result, re.I)
		trans_match = re.search(r'(manual|automatic)', voice_result, re.I)
		owner_match = re.search(r'owner\s*(\d+)', voice_result, re.I)

		if year_match:
			default_year = int(year_match.group(1))
		if price_match:
			default_price = float(price_match.group(1))
		if kms_match:
			default_kms = int(kms_match.group(1))
		if fuel_match:
			default_fuel = fuel_match.group(1).capitalize()
		if seller_match:
			default_seller = seller_match.group(1).capitalize()
		if trans_match:
			default_trans = trans_match.group(1).capitalize()
		if owner_match:
			default_owner = int(owner_match.group(1))
	except Exception as e:
		st.warning(f"Could not parse all values from voice: {e}")

year = st.number_input("Enter the manufacturing year of the car:", min_value=1900, max_value=2024, value=default_year)
present_price = st.number_input("Enter the current selling price (in Lakhs):", min_value=0.0, value=default_price)
kms_driven = st.number_input("Enter the number of kilometers driven:", min_value=0, value=default_kms)
fuel_type = st.selectbox("Select the fuel type:", ['Petrol', 'Diesel', 'CNG'], index=['Petrol', 'Diesel', 'CNG'].index(default_fuel))
seller_type = st.selectbox("Select the seller type:", ['Dealer', 'Individual'], index=['Dealer', 'Individual'].index(default_seller))
transmission = st.selectbox("Select the transmission type:", ['Manual', 'Automatic'], index=['Manual', 'Automatic'].index(default_trans))
owner = st.number_input("Enter the number of previous owners (0 for first owner):", min_value=0, value=default_owner)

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

# Predict the selling price
if st.button("Predict Price"):
	predicted_price = lass_reg_model.predict(input_data)
	st.success(f"💰 Predicted Selling Price: {predicted_price[0]:.2f} Lakhs")
