
from flask import Flask, render_template, request
import re
import secrets
import string

app = Flask(__name__)

COMMON_PASSWORDS = {
    "password", "123456", "123456789",
    "qwerty", "admin", "welcome",
    "password123"
}


def analyze_password(password):

    checks = {
        "At least 12 characters": len(password) >= 12,
        "Lowercase letters": bool(re.search(r"[a-z]", password)),
        "Uppercase letters": bool(re.search(r"[A-Z]", password)),
        "Numbers": bool(re.search(r"[0-9]", password)),
        "Special symbols": bool(re.search(r"[^A-Za-z0-9]", password))
    }

    score = sum(checks.values())

    is_common = password.lower() in COMMON_PASSWORDS

    if is_common or len(password) < 8 or score <= 2:
        strength = "Weak"
        color = "weak"

    elif score <= 4:
        strength = "Medium"
        color = "medium"

    else:
        strength = "Strong"
        color = "strong"

    suggestions = []

    if len(password) < 12:
        suggestions.append("Use at least 12 characters.")

    if not checks["Uppercase letters"]:
        suggestions.append("Add uppercase letters (A-Z).")

    if not checks["Lowercase letters"]:
        suggestions.append("Add lowercase letters (a-z).")

    if not checks["Numbers"]:
        suggestions.append("Add numbers (0-9).")

    if not checks["Special symbols"]:
        suggestions.append("Add special symbols like @, #, !.")

    if is_common:
        suggestions.append("Avoid commonly used passwords.")

    if not suggestions:
        suggestions.append(
            "Good work! Avoid reusing this password on other websites."
        )

    return {
        "checks": checks,
        "score": score,
        "strength": strength,
        "color": color,
        "suggestions": suggestions
    }


def generate_password(length=16):

    groups = [
        string.ascii_lowercase,
        string.ascii_uppercase,
        string.digits,
        "!@#$%^&*()-_=+"
    ]

    characters = [
        secrets.choice(group) for group in groups
    ]

    all_characters = "".join(groups)

    for _ in range(length - 4):
        characters.append(secrets.choice(all_characters))

    secrets.SystemRandom().shuffle(characters)

    return "".join(characters)


@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    password = ""

    if request.method == "POST":

        action = request.form.get("action")

        if action == "generate":
            password = generate_password()

        else:
            password = request.form.get("password", "")

        result = analyze_password(password)

    return render_template(
        "index.html",
        result=result,
        password=password
    )


if __name__ == "__main__":
    app.run(debug=True)
