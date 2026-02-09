import re
import nltk
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from langdetect import detect
from deep_translator import GoogleTranslator
from nltk.corpus import stopwords
from nltk.tokenize import wordpunct_tokenize
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

app = Flask(__name__, static_url_path='', static_folder='.')
CORS(app)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/favicon.ico')
def favicon():
    return send_from_directory('.', 'favicon.ico', mimetype='image/vnd.microsoft.icon')

# Initialize NLTK
nltk.download("punkt")
nltk.download("punkt_tab")
nltk.download("stopwords")
nltk.download("wordnet")

# Data from previous script
INTENTS = [
    "greeting",
    "help",
    "college_timings",
    "holidays",
    "departments",
    "contact_info",
    "admission",
    "fees",
    "library",
    "placement",
    "hostel",
    "location",
    "events",
    "canteen",
    "sports",
    "scholarships",
    "faculty",
    "exams",
    "goodbye"
]

train_texts = [
    "hi", "hello", "hey", "hii", "good morning", "good evening",
    "help", "what can you do", "how can you help me", "what information do you provide",
    "college timings", "what are college timings", "when does college open",
    "college working hours", "college time",
    "holidays", "college holidays", "holiday list",
    "when are holidays", "is tomorrow a holiday",
    "departments", "list of departments", "what departments are there",
    "courses available", "branches in college",
    "college contact number", "contact details", "college phone number",
    "how to contact college", "college email id",
    "how to get admission", "admission process", "admission criteria", "admission 2024", "tell me about admission", "admission procedure", "joining process", "how to join",
    "how much is the fee", "tuition fees", "exam fee", "fee structure", "payment methods",
    "library timings", "where is library", "library books", "library membership",
    "placement cell", "placement percentage", "companies visiting", "highest package", "job opportunities",
    "hostel facilities", "hostel fees", "boys hostel", "girls hostel", "where to stay",
    "college location", "how to reach", "college address", "direction to college",
    "college events", "fest", "symposium", "seminars", "cultural activities",
    "canteen food", "cafeteria menu", "is there a canteen", "food court", "lunch break",
    "sports facilities", "gym", "football ground", "cricket", "basketball court", "indoor games",
    "scholarship details", "how to apply for scholarship", "merit scholarship", "financial aid",
    "faculty list", "about teachers", "qualified staff", "professor details",
    "exam time table", "results date", "internal exams", "university exams", "hall ticket",
    "bye", "goodbye", "see you", "exit", "quit"
]

train_labels = [
    "greeting", "greeting", "greeting", "greeting", "greeting", "greeting",
    "help", "help", "help", "help",
    "college_timings", "college_timings", "college_timings", "college_timings", "college_timings",
    "holidays", "holidays", "holidays", "holidays", "holidays",
    "departments", "departments", "departments", "departments", "departments",
    "contact_info", "contact_info", "contact_info", "contact_info", "contact_info",
    "admission", "admission", "admission", "admission", "admission", "admission", "admission", "admission",
    "fees", "fees", "fees", "fees", "fees",
    "library", "library", "library", "library",
    "placement", "placement", "placement", "placement", "placement",
    "hostel", "hostel", "hostel", "hostel", "hostel",
    "location", "location", "location", "location",
    "events", "events", "events", "events", "events",
    "canteen", "canteen", "canteen", "canteen", "canteen",
    "sports", "sports", "sports", "sports", "sports", "sports",
    "scholarships", "scholarships", "scholarships", "scholarships",
    "faculty", "faculty", "faculty", "faculty",
    "exams", "exams", "exams", "exams", "exams",
    "goodbye", "goodbye", "goodbye", "goodbye", "goodbye"
]

responses = {
    "greeting": "Hello! 😊 How can I help you?",
    "help": "I can help with timings, holidays, departments, admissions, fees, library, placements, hostel, canteen, sports, scholarships, and exams.",
    "college_timings": "The college works from 9 AM to 4 PM, Monday to Saturday.",
    "holidays": "College holidays follow the University calendar. You can find the full list on the main notice board.",
    "departments": "We have CSE, ECE, EEE, ME, Civil, and AI/DS departments with state-of-the-art labs.",
    "contact_info": "Reach us at +91-XXXXXXXXXX or email info@college.edu.",
    "admission": "Admissions are open for the 2024-25 session. Apply via our online portal or visit the admission cell.",
    "fees": "Tuition fees are roughly ₹1,00,000/year depending on the branch. Exam and bus fees are extra.",
    "library": "Our Central Library is open from 8 AM to 8 PM. It houses over 50,000 books and journals.",
    "placement": "Last year, 90% of students were placed. Top companies include Google, Amazon, and TCS.",
    "hostel": "Safe and hygienic hostels are available for students. Fees range from ₹60,000 to ₹80,000 per year.",
    "location": "We are located at Main Tech Road, Bangalore. We are well-connected by city buses.",
    "events": "Don't miss our annual fest 'ELITE' and technical event 'TECH-X'!",
    "canteen": "The canteen offers varieties of veg and non-veg food. It is open from 8:30 AM to 5:00 PM.",
    "sports": "We have a large playground for cricket and football, plus a modern gym and basketball courts.",
    "scholarships": "We offer Merit-based and Minority scholarships. Check the admin office for eligibility.",
    "faculty": "Our professors are highly qualified with many holding PhDs in their respective fields.",
    "exams": "Internal exams are held twice a semester. University exam dates are posted on the official website.",
    "goodbye": "Goodbye! Have a nice day 🌸",
    "out_of_scope": "Sorry, I can answer only college-related queries 🙂"
}



stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()

def nltk_preprocess(text):
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    tokens = wordpunct_tokenize(text)
    tokens = [lemmatizer.lemmatize(w) for w in tokens if w not in stop_words]
    return " ".join(tokens)

# Prepare model
processed_train_texts = [nltk_preprocess(t) for t in train_texts]
vectorizer = TfidfVectorizer(ngram_range=(1, 2))
X_train = vectorizer.fit_transform(processed_train_texts)
model = LogisticRegression(max_iter=300)
model.fit(X_train, train_labels)

ALLOWED_LANGS = ["en", "hi", "kn"]

def detect_language_safe(text):
    if len(text.strip()) < 5:
        return "en"
    try:
        lang = detect(text)
        if lang in ALLOWED_LANGS:
            return lang
        return "en"
    except:
        return "en"

def train_model():
    global X_train, model
    processed_train_texts = [nltk_preprocess(t) for t in train_texts]
    X_train = vectorizer.fit_transform(processed_train_texts)
    model.fit(X_train, train_labels)

# Initial training
train_model()

@app.route("/chat", methods=["POST"])
def chat():
    # Only train if needed, or skip retraining on every request
    # train_model() 
    
    data = request.json
    user_input = data.get("message", "")
    
    if not user_input:
        return jsonify({"response": "I didn't hear anything!"})

    print(f"User input: {user_input}")
    user_lang = detect_language_safe(user_input)
    print(f"Detected language: {user_lang}")

    import traceback
    if user_lang != "en":
        try:
            translated_input = GoogleTranslator(source="auto", target="en").translate(user_input)
            print(f"Translated input (to EN): {translated_input}")
        except Exception as e:
            print(f"Translation Error (Input): {e}")
            traceback.print_exc()
            translated_input = user_input
    else:
        translated_input = user_input

    processed_input = nltk_preprocess(translated_input)
    X_test = vectorizer.transform([processed_input])

    probs = model.predict_proba(X_test)[0]
    confidence = max(probs)
    intent = model.predict(X_test)[0]
    print(f"Confidence: {confidence}, Intent: {intent}")

    # Lower confidence threshold to handle specific questions better
    if confidence < 0.1 or intent not in INTENTS:
        response_en = responses["out_of_scope"]
    else:
        response_en = responses[intent]

    if user_lang != "en":
        try:
            print(f"Response (EN): {response_en}")
            final_response = GoogleTranslator(source="en", target=user_lang).translate(response_en)
            print(f"Final response ({user_lang}): {final_response}")
        except Exception as e:
            print(f"Translation Error (Output): {e}")
            traceback.print_exc()
            final_response = response_en
    else:
        final_response = response_en

    return jsonify({"response": final_response, "intent": intent, "confidence": float(confidence)})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
