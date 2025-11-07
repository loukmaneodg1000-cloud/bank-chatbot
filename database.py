import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

class DatabaseManager:
    def __init__(self, db_path=None):
        self.db_path = db_path or 'bank_chatbot.db'
    
    @contextmanager
    def get_connection(self):
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            yield conn
        except Exception as e:
            print(f"❌ Erreur connexion BD: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()
    
    def init_db(self):
        try:
            with self.get_connection() as conn:
                cur = conn.cursor()
                
                # Table des interactions
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS interactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id VARCHAR(100) NOT NULL,
                        user_message TEXT NOT NULL,
                        bot_response TEXT NOT NULL,
                        intent VARCHAR(50),
                        confidence FLOAT,
                        fraud_detected BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Table des escalades
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS escalations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id VARCHAR(100) NOT NULL,
                        message TEXT NOT NULL,
                        status VARCHAR(20) DEFAULT 'pending',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                print("✅ Base de données SQLite initialisée avec succès")
                
        except Exception as e:
            print(f"❌ Erreur initialisation BD: {e}")
    
    def save_interaction(self, user_id, user_message, bot_response, intent, confidence, fraud_detected):
        try:
            with self.get_connection() as conn:
                cur = conn.cursor()
                cur.execute('''
                    INSERT INTO interactions 
                    (user_id, user_message, bot_response, intent, confidence, fraud_detected)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (user_id, user_message, bot_response, intent, confidence, fraud_detected))
                conn.commit()
        except Exception as e:
            print(f"❌ Erreur sauvegarde interaction: {e}")
    
    def save_escalation(self, user_id, message):
        try:
            with self.get_connection() as conn:
                cur = conn.cursor()
                cur.execute('''
                    INSERT INTO escalations (user_id, message)
                    VALUES (?, ?)
                ''', (user_id, message))
                conn.commit()
        except Exception as e:
            print(f"❌ Erreur sauvegarde escalade: {e}")
    
    def get_interaction_stats(self, user_id=None):
        """Récupère les statistiques d'utilisation"""
        try:
            with self.get_connection() as conn:
                cur = conn.cursor()
                if user_id:
                    cur.execute('''
                        SELECT COUNT(*) as total, 
                               AVG(confidence) as avg_confidence,
                               SUM(CASE WHEN fraud_detected THEN 1 ELSE 0 END) as fraud_cases
                        FROM interactions 
                        WHERE user_id = ?
                    ''', (user_id,))
                else:
                    cur.execute('''
                        SELECT COUNT(*) as total, 
                               AVG(confidence) as avg_confidence,
                               SUM(CASE WHEN fraud_detected THEN 1 ELSE 0 END) as fraud_cases
                        FROM interactions
                    ''')
                
                result = cur.fetchone()
                return {
                    'total_interactions': result[0] or 0,
                    'avg_confidence': float(result[1] or 0),
                    'fraud_cases': result[2] or 0
                }
                    
        except Exception as e:
            print(f"❌ Erreur récupération stats: {e}")
            return {'total_interactions': 0, 'avg_confidence': 0, 'fraud_cases': 0}