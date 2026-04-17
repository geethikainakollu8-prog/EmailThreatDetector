from flask import Flask, request, render_template
import pickle
import re

# ✅ CREATE app FIRST
app = Flask(__name__)

# Load model and vectorizer
model = pickle.load(open("model/phishing_model.pkl", "rb"))
vectorizer = pickle.load(open("model/vectorizer.pkl", "rb"))

@app.route("/", methods=["GET", "POST"])
def home():
    result = ""
    confidence = ""
    highlighted_text = ""

    if request.method == "POST":
        email = request.form["email"]
        data = vectorizer.transform([email])
        prediction = model.predict(data)
        prob = model.predict_proba(data)[0]

        confidence = round(max(prob) * 100, 2)

        # Suspicious words
        suspicious_words = ["bank", "password", "urgent", "verify", "click"]

        highlighted_text = email

        for word in suspicious_words:
            highlighted_text = re.sub(
                f"({word})",
                r"<span style='color:red;font-weight:bold;'>\1</span>",
                highlighted_text,
                flags=re.IGNORECASE
            )

        # URL detection
        urls = re.findall(r'https?://\S+|www\.\S+', email)

        if urls:
            result = "⚠️ Suspicious Links Detected"

        elif any(word in email.lower() for word in suspicious_words):
            result = "⚠️ High Risk Phishing Email"

        else:
            if prediction[0] == 1:
                result = "⚠️ Phishing Email Detected"
            else:
                result = "✅ Safe Email"

    return render_template(
        "index.html",
        result=result,
        confidence=confidence,
        highlighted_text=highlighted_text
    )

# Run app
if __name__ == "__main__":
    app.run(debug=True)