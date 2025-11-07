import nltk
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class NLPProcessor:
    def __init__(self):
        self.vectorizer = None
        self.intent_patterns = self._load_intent_patterns()
        self.setup_nlp()
        
    def setup_nlp(self):
        """Initialisation des ressources NLP"""
        try:
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            self._train_intent_classifier()
            print("✅ NLP initialisé avec succès")
        except Exception as e:
            print(f"❌ Erreur initialisation NLP: {e}")
    
    def _load_intent_patterns(self):
        """Définition des patterns d'intentions"""
        return {
            "solde": [
                "solde", "montant compte", "argent compte", "reste compte",
                "combien reste", "solde actuel", "consultation solde"
            ],
            "transaction": [
                "transaction", "opération", "mouvement compte", "historique",
                "dernières opérations", "virement", "paiement"
            ],
            "carte": [
                "carte bancaire", "carte credit", "cb", "mastercard", "visa",
                "bloquer carte", "perte carte", "vol carte", "nouvelle carte"
            ],
            "pret": [
                "prêt", "credit", "emprunt", "financement", "taux intérêt",
                "remboursement", "mensualité"
            ],
            "fraude": [
                "fraude", "arnaque", "vol", "piratage", "transaction suspecte",
                "opération non reconnue", "carte volée", "compte piraté"
            ],
            "compte": [
                "ouvrir compte", "fermer compte", "créer compte", "compte bancaire",
                "type compte", "changer compte"
            ],
            "virement": [
                "virement", "transfert argent", "envoyer argent", "bénéficiaire",
                "virement instantané", "virement permanent"
            ]
        }
    
    def _get_french_stopwords(self):
        """Liste de stopwords français"""
        return ['le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'ou', 
                'mais', 'donc', 'or', 'ni', 'car', 'à', 'au', 'aux', 'avec', 
                'dans', 'en', 'pour', 'par', 'sur', 'sous', 'chez', 'est', 
                'sont', 'son', 'ses', 'mon', 'ton', 'notre', 'votre', 'leur']
    
    def _train_intent_classifier(self):
        """Entraînement du classifieur d'intentions"""
        documents = []
        labels = []
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                documents.append(pattern)
                labels.append(intent)
        
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words=self._get_french_stopwords(),
            ngram_range=(1, 2)
        )
        
        if documents:
            self.training_vectors = self.vectorizer.fit_transform(documents)
            self.training_labels = labels
    
    def process_message(self, message):
        """Traite un message et retourne l'intention détectée"""
        # Nettoyage du message
        cleaned_message = self._clean_text(message)
        
        # Détection d'intention
        intent, confidence = self._detect_intent(cleaned_message)
        
        # Détection de fraude
        fraud_alert = self.detect_fraud(message)
        
        return intent, confidence, {}
    
    def _clean_text(self, text):
        """Nettoie le texte"""
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)
        return text
    
    def _detect_intent(self, message):
        """Détecte l'intention du message"""
        if not hasattr(self, 'training_vectors') or self.vectorizer is None:
            return "default", 0.0
        
        try:
            # Transformation du message
            message_vector = self.vectorizer.transform([message])
            
            # Calcul de similarité
            similarities = cosine_similarity(message_vector, self.training_vectors)
            max_similarity = np.max(similarities)
            max_index = np.argmax(similarities)
            
            if max_similarity > 0.3:  # Seuil de confiance
                return self.training_labels[max_index], max_similarity
            else:
                return "default", max_similarity
                
        except Exception as e:
            print(f"Erreur détection intention: {e}")
            return "default", 0.0
    
    def detect_fraud(self, message):
        """Détecte les signes de fraude"""
        fraud_keywords = [
            'fraude', 'arnaque', 'volé', 'volée', 'piratage', 'piraté',
            'transaction non reconnue', 'opération suspecte', 'carte perdue',
            'carte volée', 'compte hacké', 'argent disparu'
        ]
        
        message_lower = message.lower()
        for keyword in fraud_keywords:
            if keyword in message_lower:
                return True
        
        return False