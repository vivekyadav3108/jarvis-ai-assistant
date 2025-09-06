#!/usr/bin/env python3
"""
Advanced Memory and Context Management Module
Handles persistent memory, vector database, RAG, and learning
"""

import asyncio
import json
import sqlite3
import numpy as np
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
import pickle

# Vector database
try:
    import faiss
    from sentence_transformers import SentenceTransformer
    VECTOR_DB_AVAILABLE = True
except ImportError:
    VECTOR_DB_AVAILABLE = False

# Alternative vector database
try:
    import chromadb
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False

class MemoryContext:
    """Advanced Memory and Context Management System"""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Memory settings
        self.vector_db_type = config['memory']['vector_db']
        self.max_context_length = config['memory']['max_context_length']
        self.retention_days = config['memory']['memory_retention_days']
        self.learning_enabled = config['memory']['learning_enabled']
        
        # Database connections
        self.sqlite_db = None
        self.vector_db = None
        self.sentence_model = None
        self.chroma_client = None
        
        # Memory caches
        self.short_term_memory = []
        self.context_cache = {}
        self.user_preferences = {}
        self.learned_patterns = {}
        
        # Memory types
        self.memory_types = {
            'conversation': 'conversations',
            'task': 'tasks',
            'preference': 'preferences',
            'fact': 'facts',
            'reminder': 'reminders',
            'goal': 'goals'
        }
    
    async def initialize(self):
        """Initialize memory and context system"""
        try:
            # Initialize SQLite database
            await self.init_sqlite_db()
            
            # Initialize vector database
            if VECTOR_DB_AVAILABLE and self.vector_db_type == 'faiss':
                await self.init_faiss_db()
            elif CHROMA_AVAILABLE and self.vector_db_type == 'chroma':
                await self.init_chroma_db()
            
            # Load existing memories
            await self.load_memories()
            
            self.logger.info("✅ Memory and context system initialized")
            
        except Exception as e:
            self.logger.error(f"Memory system initialization failed: {e}")
    
    async def init_sqlite_db(self):
        """Initialize SQLite database for structured memory"""
        try:
            db_path = Path("memory/jarvis_memory.db")
            db_path.parent.mkdir(exist_ok=True)
            
            self.sqlite_db = sqlite3.connect(str(db_path), check_same_thread=False)
            cursor = self.sqlite_db.cursor()
            
            # Create tables
            tables = {
                'conversations': '''
                    CREATE TABLE IF NOT EXISTS conversations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        user_input TEXT NOT NULL,
                        assistant_response TEXT NOT NULL,
                        context TEXT,
                        emotion TEXT,
                        importance INTEGER DEFAULT 1
                    )
                ''',
                'tasks': '''
                    CREATE TABLE IF NOT EXISTS tasks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT,
                        status TEXT DEFAULT 'pending',
                        priority INTEGER DEFAULT 1,
                        created_at TEXT NOT NULL,
                        due_date TEXT,
                        completed_at TEXT,
                        context TEXT
                    )
                ''',
                'preferences': '''
                    CREATE TABLE IF NOT EXISTS preferences (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT NOT NULL,
                        key TEXT NOT NULL,
                        value TEXT NOT NULL,
                        confidence REAL DEFAULT 1.0,
                        learned_at TEXT NOT NULL,
                        UNIQUE(category, key)
                    )
                ''',
                'facts': '''
                    CREATE TABLE IF NOT EXISTS facts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fact TEXT NOT NULL,
                        category TEXT,
                        source TEXT,
                        confidence REAL DEFAULT 1.0,
                        learned_at TEXT NOT NULL,
                        verified BOOLEAN DEFAULT FALSE
                    )
                ''',
                'reminders': '''
                    CREATE TABLE IF NOT EXISTS reminders (
                        id INTEGER PRIMARY KEY AUTO
                    CREATE TABLE IF NOT EXISTS reminders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT,
                        reminder_time TEXT NOT NULL,
                        repeat_pattern TEXT,
                        status TEXT DEFAULT 'active',
                        created_at TEXT NOT NULL,
                        triggered_at TEXT
                    )
                ''',
                'goals': '''
                    CREATE TABLE IF NOT EXISTS goals (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT,
                        category TEXT,
                        target_date TEXT,
                        progress REAL DEFAULT 0.0,
                        status TEXT DEFAULT 'active',
                        created_at TEXT NOT NULL,
                        completed_at TEXT
                    )
                '''
            }
            
            for table_name, create_sql in tables.items():
                cursor.execute(create_sql)
            
            self.sqlite_db.commit()
            self.logger.info("✅ SQLite database initialized")
            
        except Exception as e:
            self.logger.error(f"SQLite initialization failed: {e}")
    
    async def init_faiss_db(self):
        """Initialize FAISS vector database"""
        try:
            # Load sentence transformer model
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Initialize FAISS index
            dimension = 384  # Dimension of all-MiniLM-L6-v2 embeddings
            self.vector_db = faiss.IndexFlatIP(dimension)  # Inner product for similarity
            
            # Load existing index if available
            index_path = Path("memory/faiss_index.bin")
            if index_path.exists():
                self.vector_db = faiss.read_index(str(index_path))
            
            self.logger.info("✅ FAISS vector database initialized")
            
        except Exception as e:
            self.logger.error(f"FAISS initialization failed: {e}")
    
    async def init_chroma_db(self):
        """Initialize ChromaDB vector database"""
        try:
            self.chroma_client = chromadb.PersistentClient(path="memory/chroma_db")
            
            # Get or create collection
            self.vector_collection = self.chroma_client.get_or_create_collection(
                name="jarvis_memory",
                metadata={"description": "Jarvis memory and context storage"}
            )
            
            self.logger.info("✅ ChromaDB vector database initialized")
            
        except Exception as e:
            self.logger.error(f"ChromaDB initialization failed: {e}")
    
    async def load_memories(self):
        """Load existing memories from database"""
        try:
            if not self.sqlite_db:
                return
            
            cursor = self.sqlite_db.cursor()
            
            # Load recent conversations for context
            cursor.execute('''
                SELECT user_input, assistant_response, context, timestamp
                FROM conversations
                WHERE timestamp > datetime('now', '-7 days')
                ORDER BY timestamp DESC
                LIMIT 50
            ''')
            
            recent_conversations = cursor.fetchall()
            self.short_term_memory = [
                {
                    'type': 'conversation',
                    'user_input': row[0],
                    'assistant_response': row[1],
                    'context': json.loads(row[2]) if row[2] else {},
                    'timestamp': row[3]
                }
                for row in recent_conversations
            ]
            
            # Load user preferences
            cursor.execute('SELECT category, key, value, confidence FROM preferences')
            preferences = cursor.fetchall()
            
            for category, key, value, confidence in preferences:
                if category not in self.user_preferences:
                    self.user_preferences[category] = {}
                self.user_preferences[category][key] = {
                    'value': value,
                    'confidence': confidence
                }
            
            self.logger.info(f"Loaded {len(recent_conversations)} recent conversations and {len(preferences)} preferences")
            
        except Exception as e:
            self.logger.error(f"Error loading memories: {e}")
    
    async def store_conversation(self, user_input: str, assistant_response: str, 
                               context: Dict = None, emotion: str = None, importance: int = 1):
        """Store conversation in memory"""
        try:
            if not self.sqlite_db:
                return
            
            cursor = self.sqlite_db.cursor()
            cursor.execute('''
                INSERT INTO conversations (timestamp, user_input, assistant_response, context, emotion, importance)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now().isoformat(),
                user_input,
                assistant_response,
                json.dumps(context) if context else None,
                emotion,
                importance
            ))
            
            self.sqlite_db.commit()
            
            # Add to short-term memory
            self.short_term_memory.append({
                'type': 'conversation',
                'user_input': user_input,
                'assistant_response': assistant_response,
                'context': context or {},
                'timestamp': datetime.now().isoformat(),
                'emotion': emotion,
                'importance': importance
            })
            
            # Limit short-term memory size
            if len(self.short_term_memory) > 100:
                self.short_term_memory = self.short_term_memory[-100:]
            
            # Store in vector database for semantic search
            if self.vector_db is not None or self.chroma_client is not None:
                await self.store_in_vector_db(user_input, assistant_response, context)
            
        except Exception as e:
            self.logger.error(f"Error storing conversation: {e}")
    
    async def store_in_vector_db(self, user_input: str, assistant_response: str, context: Dict = None):
        """Store conversation in vector database for semantic search"""
        try:
            # Combine input and response for embedding
            text_to_embed = f"User: {user_input}\nAssistant: {assistant_response}"
            
            if self.vector_db is not None and self.sentence_model is not None:
                # FAISS storage
                embedding = self.sentence_model.encode([text_to_embed])
                self.vector_db.add(embedding)
                
                # Save updated index
                index_path = Path("memory/faiss_index.bin")
                index_path.parent.mkdir(exist_ok=True)
                faiss.write_index(self.vector_db, str(index_path))
                
            elif self.chroma_client is not None:
                # ChromaDB storage
                doc_id = f"conv_{datetime.now().timestamp()}"
                self.vector_collection.add(
                    documents=[text_to_embed],
                    metadatas=[{
                        'type': 'conversation',
                        'timestamp': datetime.now().isoformat(),
                        'context': json.dumps(context) if context else '{}'
                    }],
                    ids=[doc_id]
                )
            
        except Exception as e:
            self.logger.error(f"Error storing in vector database: {e}")
    
    async def store_task(self, title: str, description: str = None, priority: int = 1, 
                        due_date: str = None, context: Dict = None):
        """Store task in memory"""
        try:
            if not self.sqlite_db:
                return
            
            cursor = self.sqlite_db.cursor()
            cursor.execute('''
                INSERT INTO tasks (title, description, priority, created_at, due_date, context)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                title,
                description,
                priority,
                datetime.now().isoformat(),
                due_date,
                json.dumps(context) if context else None
            ))
            
            self.sqlite_db.commit()
            return cursor.lastrowid
            
        except Exception as e:
            self.logger.error(f"Error storing task: {e}")
            return None
    
    async def store_preference(self, category: str, key: str, value: str, confidence: float = 1.0):
        """Store or update user preference"""
        try:
            if not self.sqlite_db:
                return
            
            cursor = self.sqlite_db.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO preferences (category, key, value, confidence, learned_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                category,
                key,
                value,
                confidence,
                datetime.now().isoformat()
            ))
            
            self.sqlite_db.commit()
            
            # Update cache
            if category not in self.user_preferences:
                self.user_preferences[category] = {}
            self.user_preferences[category][key] = {
                'value': value,
                'confidence': confidence
            }
            
        except Exception as e:
            self.logger.error(f"Error storing preference: {e}")
    
    async def store_fact(self, fact: str, category: str = None, source: str = None, 
                        confidence: float = 1.0, verified: bool = False):
        """Store learned fact"""
        try:
            if not self.sqlite_db:
                return
            
            cursor = self.sqlite_db.cursor()
            cursor.execute('''
                INSERT INTO facts (fact, category, source, confidence, learned_at, verified)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                fact,
                category,
                source,
                confidence,
                datetime.now().isoformat(),
                verified
            ))
            
            self.sqlite_db.commit()
            return cursor.lastrowid
            
        except Exception as e:
            self.logger.error(f"Error storing fact: {e}")
            return None
    
    async def store_reminder(self, title: str, description: str = None, 
                           reminder_time: str = None, repeat_pattern: str = None):
        """Store reminder"""
        try:
            if not self.sqlite_db:
                return
            
            cursor = self.sqlite_db.cursor()
            cursor.execute('''
                INSERT INTO reminders (title, description, reminder_time, repeat_pattern, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                title,
                description,
                reminder_time,
                repeat_pattern,
                datetime.now().isoformat()
            ))
            
            self.sqlite_db.commit()
            return cursor.lastrowid
            
        except Exception as e:
            self.logger.error(f"Error storing reminder: {e}")
            return None
    
    async def semantic_search(self, query: str, limit: int = 5) -> List[Dict]:
        """Perform semantic search in memory"""
        try:
            results = []
            
            if self.vector_db is not None and self.sentence_model is not None:
                # FAISS semantic search
                query_embedding = self.sentence_model.encode([query])
                distances, indices = self.vector_db.search(query_embedding, limit)
                
                # Get corresponding conversations
                cursor = self.sqlite_db.cursor()
                cursor.execute('''
                    SELECT user_input, assistant_response, context, timestamp
                    FROM conversations
                    ORDER BY timestamp DESC
                    LIMIT ?
                ''', (self.vector_db.ntotal,))
                
                conversations = cursor.fetchall()
                
                for i, idx in enumerate(indices[0]):
                    if idx < len(conversations):
                        conv = conversations[idx]
                        results.append({
                            'user_input': conv[0],
                            'assistant_response': conv[1],
                            'context': json.loads(conv[2]) if conv[2] else {},
                            'timestamp': conv[3],
                            'similarity': float(distances[0][i])
                        })
            
            elif self.chroma_client is not None:
                # ChromaDB semantic search
                search_results = self.vector_collection.query(
                    query_texts=[query],
                    n_results=limit
                )
                
                for i, doc in enumerate(search_results['documents'][0]):
                    metadata = search_results['metadatas'][0][i]
                    results.append({
                        'document': doc,
                        'metadata': metadata,
                        'distance': search_results['distances'][0][i] if 'distances' in search_results else 0
                    })
            
            return results
            
        except Exception as e:
            self.logger.error(f"Semantic search error: {e}")
            return []
    
    async def get_relevant_context(self, query: str, max_tokens: int = None) -> str:
        """Get relevant context for a query using RAG"""
        try:
            max_tokens = max_tokens or self.max_context_length
            
            # Perform semantic search
            relevant_memories = await self.semantic_search(query, limit=10)
            
            # Build context string
            context_parts = []
            token_count = 0
            
            # Add recent short-term memory
            for memory in self.short_term_memory[-5:]:
                if memory['type'] == 'conversation':
                    context_part = f"Previous: User: {memory['user_input']}\nAssistant: {memory['assistant_response']}\n"
                    if token_count + len(context_part.split()) < max_tokens:
                        context_parts.append(context_part)
                        token_count += len(context_part.split())
            
            # Add semantically relevant memories
            for memory in relevant_memories:
                if 'user_input' in memory:
                    context_part = f"Relevant: User: {memory['user_input']}\nAssistant: {memory['assistant_response']}\n"
                    if token_count + len(context_part.split()) < max_tokens:
                        context_parts.append(context_part)
                        token_count += len(context_part.split())
            
            # Add user preferences
            if self.user_preferences:
                prefs_part = "User Preferences:\n"
                for category, prefs in self.user_preferences.items():
                    for key, pref_data in prefs.items():
                        prefs_part += f"- {category}.{key}: {pref_data['value']}\n"
                
                if token_count + len(prefs_part.split()) < max_tokens:
                    context_parts.append(prefs_part)
            
            return "\n".join(context_parts)
            
        except Exception as e:
            self.logger.error(f"Error getting relevant context: {e}")
            return ""
    
    async def learn_from_interaction(self, user_input: str, assistant_response: str, 
                                   feedback: str = None, context: Dict = None):
        """Learn patterns from user interactions"""
        try:
            if not self.learning_enabled:
                return
            
            # Extract potential preferences
            await self.extract_preferences(user_input, context)
            
            # Learn from feedback
            if feedback:
                await self.process_feedback(user_input, assistant_response, feedback)
            
            # Update learned patterns
            await self.update_patterns(user_input, assistant_response, context)
            
        except Exception as e:
            self.logger.error(f"Learning error: {e}")
    
    async def extract_preferences(self, user_input: str, context: Dict = None):
        """Extract user preferences from input"""
        try:
            user_input_lower = user_input.lower()
            
            # Time preferences
            if any(word in user_input_lower for word in ['morning', 'evening', 'night']):
                if 'morning' in user_input_lower:
                    await self.store_preference('time', 'preferred_time', 'morning', 0.7)
                elif 'evening' in user_input_lower:
                    await self.store_preference('time', 'preferred_time', 'evening', 0.7)
                elif 'night' in user_input_lower:
                    await self.store_preference('time', 'preferred_time', 'night', 0.7)
            
            # Communication style preferences
            if any(word in user_input_lower for word in ['formal', 'casual', 'professional']):
                if 'formal' in user_input_lower or 'professional' in user_input_lower:
                    await self.store_preference('communication', 'style', 'formal', 0.8)
                elif 'casual' in user_input_lower:
                    await self.store_preference('communication', 'style', 'casual', 0.8)
            
            # App preferences
            apps = ['chrome', 'safari', 'firefox', 'vscode', 'terminal', 'finder']
            for app in apps:
                if app in user_input_lower and 'open' in user_input_lower:
                    await self.store_preference('apps', 'preferred_browser' if app in ['chrome', 'safari', 'firefox'] else 'preferred_editor', app, 0.6)
            
        except Exception as e:
            self.logger.error(f"Preference extraction error: {e}")
    
    async def process_feedback(self, user_input: str, assistant_response: str, feedback: str):
        """Process user feedback to improve responses"""
        try:
            feedback_lower = feedback.lower()
            
            # Positive feedback
            if any(word in feedback_lower for word in ['good', 'great', 'perfect', 'correct', 'right']):
                # Increase confidence in similar responses
                await self.store_fact(
                    f"User liked response '{assistant_response}' for input '{user_input}'",
                    category='feedback',
                    confidence=0.8,
                    verified=True
                )
            
            # Negative feedback
            elif any(word in feedback_lower for word in ['bad', 'wrong', 'incorrect', 'no']):
                # Store negative feedback
                await self.store_fact(
                    f"User disliked response '{assistant_response}' for input '{user_input}'",
                    category='feedback',
                    confidence=0.8,
                    verified=True
                )
            
        except Exception as e:
            self.logger.error(f"Feedback processing error: {e}")
    
    async def update_patterns(self, user_input: str, assistant_response: str, context: Dict = None):
        """Update learned patterns from interactions"""
        try:
            # Simple pattern learning - could be enhanced with ML
            pattern_key = user_input.lower()[:50]  # Use first 50 chars as key
            
            if pattern_key not in self.learned_patterns:
                self.learned_patterns[pattern_key] = {
                    'count': 1,
                    'responses': [assistant_response],
                    'contexts': [context] if context else []
                }
            else:
                self.learned_patterns[pattern_key]['count'] += 1
                self.learned_patterns[pattern_key]['responses'].append(assistant_response)
                if context:
                    self.learned_patterns[pattern_key]['contexts'].append(context)
            
            # Save patterns periodically
            if len(self.learned_patterns) % 10 == 0:
                await self.save_patterns()
            
        except Exception as e:
            self.logger.error(f"Pattern update error: {e}")
    
    async def save_patterns(self):
        """Save learned patterns to disk"""
        try:
            patterns_path = Path("memory/learned_patterns.pkl")
            patterns_path.parent.mkdir(exist_ok=True)
            
            with open(patterns_path, 'wb') as f:
                pickle.dump(self.learned_patterns, f)
            
        except Exception as e:
            self.logger.error(f"Pattern saving error: {e}")
    
    async def load_patterns(self):
        """Load learned patterns from disk"""
        try:
            patterns_path = Path("memory/learned_patterns.pkl")
            if patterns_path.exists():
                with open(patterns_path, 'rb') as f:
                    self.learned_patterns = pickle.load(f)
            
        except Exception as e:
            self.logger.error(f"Pattern loading error: {e}")
    
    async def get_tasks(self, status: str = None, limit: int = 10) -> List[Dict]:
        """Get tasks from memory"""
        try:
            if not self.sqlite_db:
                return []
            
            cursor = self.sqlite_db.cursor()
            
            if status:
                cursor.execute('''
                    SELECT id, title, description, status, priority, created_at, due_date
                    FROM tasks
                    WHERE status = ?
                    ORDER BY priority DESC, created_at DESC
                    LIMIT ?
                ''', (status, limit))
            else:
                cursor.execute('''
                    SELECT id, title, description, status, priority, created_at, due_date
                    FROM tasks
                    ORDER BY priority DESC, created_at DESC
                    LIMIT ?
                ''', (limit,))
            
            tasks = []
            for row in cursor.fetchall():
                tasks.append({
                    'id': row[0],
                    'title': row[1],
                    'description': row[2],
                    'status': row[3],
                    'priority': row[4],
                    'created_at': row[5],
                    'due_date': row[6]
                })
            
            return tasks
            
        except Exception as e:
            self.logger.error(f"Error getting tasks: {e}")
            return []
    
    async def update_task_status(self, task_id: int, status: str):
        """Update task status"""
        try:
            if not self.sqlite_db:
                return False
            
            cursor = self.sqlite_db.cursor()
            
            if status == 'completed':
                cursor.execute('''
                    UPDATE tasks
                    SET status = ?, completed_at = ?
                    WHERE id = ?
                ''', (status, datetime.now().isoformat(), task_id))
            else:
                cursor.execute('''
                    UPDATE tasks
                    SET status = ?
                    WHERE id = ?
                ''', (status, task_id))
            
            self.sqlite_db.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            self.logger.error(f"Error updating task status: {e}")
            return False
    
    async def get_reminders(self, active_only: bool = True) -> List[Dict]:
        """Get reminders from memory"""
        try:
            if not self.sqlite_db:
                return []
            
            cursor = self.sqlite_db.cursor()
            
            if active_only:
                cursor.execute('''
                    SELECT id, title, description, reminder_time, repeat_pattern, status
                    FROM reminders
                    WHERE status = 'active'
                    ORDER BY reminder_time ASC
                ''')
            else:
                cursor.execute('''
                    SELECT id, title, description, reminder_time, repeat_pattern, status
                    FROM reminders
                    ORDER BY reminder_time ASC
                ''')
            
            reminders = []
            for row in cursor.fetchall():
                reminders.append({
                    'id': row[0],
                    'title': row[1],
                    'description': row[2],
                    'reminder_time': row[3],
                    'repeat_pattern': row[4],
                    'status': row[5]
                })
            
            return reminders
            
        except Exception as e:
            self.logger.error(f"Error getting reminders: {e}")
            return []
    
    async def get_recent_context(self, limit: int = 5) -> List[Dict]:
        """Get recent context for conversation"""
        return self.short_term_memory[-limit:] if self.short_term_memory else []
    
    async def update_context(self, context: Dict):
        """Update current context"""
        self.context_cache.update(context)
    
    async def cleanup_old_context(self):
        """Clean up old context and memories"""
        try:
            if not self.sqlite_db:
                return
            
            # Remove old conversations beyond retention period
            cutoff_date = (datetime.now() - timedelta(days=self.retention_days)).isoformat()
            
            cursor = self.sqlite_db.cursor()
            cursor.execute('DELETE FROM conversations WHERE timestamp < ?', (cutoff_date,))
            
            # Clean up completed tasks older than 30 days
            task_cutoff = (datetime.now() - timedelta(days=30)).isoformat()
            cursor.execute('''
                DELETE FROM tasks 
                WHERE status = 'completed' AND completed_at < ?
            ''', (task_cutoff,))
            
            # Clean up triggered reminders older than 7 days
            reminder_cutoff = (datetime.now() - timedelta(days=7)).isoformat()
            cursor.execute('''
                DELETE FROM reminders 
                WHERE status = 'triggered' AND triggered_at < ?
            ''', (reminder_cutoff,))
            
            self.sqlite_db.commit()
            
        except Exception as e:
            self.logger.error(f"Context cleanup error: {e}")
    
    async def store(self, key: str, value: Any, memory_type: str = 'fact'):
        """Generic store method for different memory types"""
        try:
            if memory_type == 'conversation':
                await self.store_conversation(key, value)
            elif memory_type == 'task':
                await self.store_task(key, value)
            elif memory_type == 'preference':
                category, pref_key = key.split('.', 1) if '.' in key else ('general', key)
                await self.store_preference(category, pref_key, str(value))
            elif memory_type == 'fact':
                await self.store_fact(f"{key}: {value}")
            elif memory_type == 'reminder':
                await self.store_reminder(key, str(value))
            
        except Exception as e:
            self.logger.error(f"Generic store error: {e}")
    
    async def retrieve(self, key: str, memory_type: str = None) -> Any:
        """Generic retrieve method for different memory types"""
        try:
            if memory_type == 'preference':
                category, pref_key = key.split('.', 1) if '.' in key else ('general', key)
                return self.user_preferences.get(category, {}).get(pref_key, {}).get('value')
            elif memory_type == 'task':
                tasks = await self.get_tasks()
                return [task for task in tasks if key.lower() in task['title'].lower()]
            else:
                # Semantic search for general queries
                results = await self.semantic_search(key, limit=1)
                return results[0] if results else None
            
        except Exception as e:
            self.logger.error(f"Generic retrieve error: {e}")
            return None
    
    async def shutdown(self):
        """Shutdown memory system"""
        try:
            # Save patterns
            await self.save_patterns()
            
            # Close database connections
            if self.sqlite_db:
                self.sqlite_db.close()
            
            self.logger.info("Memory system shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Memory system shutdown error: {e}")
