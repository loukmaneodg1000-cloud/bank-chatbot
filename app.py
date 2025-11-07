from flask import Flask, render_template, request, jsonify, session
from nlp_processor import NLPProcessor
from database import DatabaseManager
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'votre_cle_secrete_ici'

# Initialisation des composants
nlp_processor = NLPProcessor()
db_manager = DatabaseManager()

# Base de connaissances des questions fréquentes
FAQ_RESPONSES = {
    "solde": "Pour consulter votre solde, veuillez fournir votre numéro de compte.",
    "transaction": "Je peux vous aider avec vos transactions. Dernières transactions ou problème spécifique?",
    "carte": "Service cartes bancaires. Blocage, remplacement ou question générale?",
    "pret": "Informations sur les prêts. Prêt personnel, immobilier ou renseignement?",
    "fraude": "URGENT: Si vous suspectez une fraude, contactez immédiatement le 0 800 123 456",
    "compte": "Création, fermeture ou modification de compte?",
    "chequier": "Commande de chéquier ou problème lié aux chèques?",
    "virement": "Effectuer un virement ou problème de virement?",
    "default": "Je n'ai pas bien compris. Pouvez-vous reformuler votre question?"
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat')
def chat():
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def chat_api():
    try:
        user_message = request.json.get('message', '')
        user_id = session.get('user_id', 'anonymous')
        
        # Traitement NLP du message
        intent, confidence, entities = nlp_processor.process_message(user_message)
        
        # Détection de fraude
        fraud_alert = nlp_processor.detect_fraud(user_message)
        
        # Génération de la réponse
        if fraud_alert:
            response = "🚨 ALERTE FRAUDE DÉTECTÉE 🚨\n" + FAQ_RESPONSES["fraude"]
            escalation = True
        elif confidence > 0.7:
            response = FAQ_RESPONSES.get(intent, FAQ_RESPONSES["default"])
            escalation = False
        else:
            response = "Je ne suis pas sûr de comprendre. Pouvez-vous préciser votre demande? Sinon, je peux vous mettre en relation avec un conseiller."
            escalation = True
        
        # Sauvegarde dans la base de données
        db_manager.save_interaction(
            user_id=user_id,
            user_message=user_message,
            bot_response=response,
            intent=intent,
            confidence=confidence,
            fraud_detected=fraud_alert
        )
        
        return jsonify({
            'response': response,
            'escalation': escalation,
            'intent': intent,
            'confidence': round(confidence, 2)
        })
        
    except Exception as e:
        return jsonify({
            'response': 'Désolé, une erreur est survenue. Veuillez réessayer.',
            'escalation': True,
            'error': str(e)
        }), 500

@app.route('/api/escalate', methods=['POST'])
def escalate_to_human():
    """Escalade vers un conseiller humain"""
    user_message = request.json.get('message', '')
    user_id = session.get('user_id', 'anonymous')
    
    # Sauvegarde de la demande d'escalade
    db_manager.save_escalation(user_id, user_message)
    
    return jsonify({
        'response': 'Un conseiller vous contactera dans les plus brefs délais. Merci de votre patience.',
        'escalated': True
    })

if __name__ == '__main__':
    # Initialisation de la base de données
    db_manager.init_db()
    # Téléchargement des modèles NLP
    nlp_processor.setup_nlp()
    
    app.run(debug=True, host='0.0.0.0', port=5000)