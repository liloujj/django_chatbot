from rest_framework.decorators import api_view
from rest_framework.response import Response
from transformers import pipeline
from langdetect import detect, DetectorFactory

# Fixer le seed de langdetect pour une détection stable
DetectorFactory.seed = 0

# Charger les modèles une seule fois
translator_en_fr = pipeline("translation", model="Helsinki-NLP/opus-mt-en-fr")
translator_fr_en = pipeline("translation", model="Helsinki-NLP/opus-mt-fr-en")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# ✅ Listes de mots connus pour corriger la détection des petits mots
ENGLISH_WORDS = {"hi", "hello", "hey", "thanks", "thank", "ok", "good", "bye", "yes", "no"}
FRENCH_WORDS = {"bonjour", "salut", "merci", "oui", "non", "ça va", "bien", "bonsoir", "ok"}

def detect_language(text: str) -> str:
    """Détecte la langue avec correction pour les petits mots."""
    text_lower = text.strip().lower()

    # 🔹 Vérification des petits mots
    if any(word in text_lower for word in ENGLISH_WORDS):
        return "en"
    if any(word in text_lower for word in FRENCH_WORDS):
        return "fr"

    # 🔹 Si le texte est très court, on suppose anglais
    if len(text_lower.split()) <= 2:
        return "en"

    # 🔹 Sinon, utilise langdetect
    try:
        return detect(text_lower)
    except:
        return "unknown"

def translate_text_logic(text: str) -> str:
    """Effectue la traduction entre français et anglais."""
    lang = detect_language(text)

    if lang == "fr":
        result = translator_fr_en(text, max_length=200)
        return result[0]["translation_text"].strip()
    elif lang == "en":
        result = translator_en_fr(text, max_length=200)
        return result[0]["translation_text"].strip()
    else:
        return f"❌ Unsupported or unknown language detected: {lang}"

# ================== Vues Django ==================

@api_view(["POST"])
def translate_api(request):
    """Endpoint principal pour la traduction"""
    text = request.data.get("text", "").strip()
    if not text:
        return Response({"error": "Missing text"}, status=400)

    try:
        translation = translate_text_logic(text)
        return Response({"translation": translation})
    except Exception as e:
        return Response({"translation": f"❌ Translation failed: {str(e)}"})

@api_view(["POST"])
def summarize_text(request):
    """Endpoint pour le résumé"""
    text = request.data.get("text", "").strip()
    if not text:
        return Response({"error": "No text provided."}, status=400)

    try:
        result = summarizer(text, max_length=130, min_length=30, do_sample=False)
        return Response({"summary": result[0]["summary_text"]})
    except Exception as e:
        return Response({"summary": f"❌ Summarization failed: {str(e)}"})

@api_view(["GET"])
def health_check(request):
    """Endpoint pour vérifier si le service fonctionne"""
    return Response({
        "status": "ok",
        "service": "chatbot",
        "message": "Healthy and ready 🚀"
    })
