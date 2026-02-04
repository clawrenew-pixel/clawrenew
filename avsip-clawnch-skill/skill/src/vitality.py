"""
Vitality Analysis Engine
Analyzes agent logs and behavior to compute vitality scores.
"""

import re
import math
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import Counter
import asyncio

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class VitalityAnalyzer:
    """Analyzes agent execution patterns to compute vitality metrics"""
    
    def __init__(self, log_path: str, history_window_days: int = 21):
        self.log_path = log_path
        self.history_window = timedelta(days=history_window_days)
        self.vectorizer = TfidfVectorizer(max_features=1000)
        
        # Caching
        self._cache = {}
        self._cache_ttl = timedelta(minutes=5)
        
    async def analyze(self, agent_id: str) -> 'VitalityScore':
        """Compute comprehensive vitality score for an agent"""
        # Check cache
        cache_key = f"vitality_{agent_id}"
        if cache_key in self._cache:
            cached, timestamp = self._cache[cache_key]
            if datetime.now() - timestamp < self._cache_ttl:
                return cached
        
        # Gather metrics
        logs = await self._fetch_logs(agent_id)
        
        creativity = await self._compute_creativity(logs)
        adaptability = await self._compute_adaptability(logs)
        novelty = await self._compute_novelty(logs)
        drift = await self._compute_drift_probability(logs)
        stagnation = await self._compute_stagnation_index(logs)
        
        # Weighted composite score
        score = int(
            creativity * 0.35 +
            adaptability * 0.35 +
            novelty * 0.30
        )
        
        from clawrenew_skill import VitalityScore
        result = VitalityScore(
            score=score,
            creativity=int(creativity * 100),
            adaptability=int(adaptability * 100),
            novelty_seeking=int(novelty * 100),
            drift_probability=drift,
            stagnation_index=stagnation,
            timestamp=datetime.now()
        )
        
        # Cache result
        self._cache[cache_key] = (result, datetime.now())
        
        return result
    
    async def _fetch_logs(self, agent_id: str) -> List[Dict[str, Any]]:
        """Fetch agent execution logs from Clawnch"""
        # Integration with Clawnch logging system
        from clawnch import LogReader
        
        reader = LogReader(agent_id=agent_id)
        since = datetime.now() - self.history_window
        
        logs = await reader.query(
            since=since,
            levels=['info', 'debug', 'error'],
            include_metadata=True
        )
        
        return logs
    
    async def _compute_creativity(self, logs: List[Dict]) -> float:
        """
        Measure output creativity through:
        - Diversity of solutions
        - Novel combinations
        - Exploration patterns
        """
        if not logs:
            return 0.5
            
        # Extract code/output snippets
        outputs = []
        for log in logs:
            if 'output' in log:
                outputs.append(log['output'])
            if 'code' in log:
                outputs.append(log['code'])
        
        if len(outputs) < 2:
            return 0.5
        
        # Measure diversity using n-gram analysis
        try:
            vectors = self.vectorizer.fit_transform(outputs)
            similarities = cosine_similarity(vectors)
            
            # Average similarity (lower = more creative)
            avg_similarity = np.mean(similarities[np.triu_indices_from(similarities, k=1)])
            
            # Convert to creativity score (inverse of similarity)
            creativity = 1 - avg_similarity
            return max(0, min(1, creativity))
        except:
            return 0.5
    
    async def _compute_adaptability(self, logs: List[Dict]) -> float:
        """
        Measure adaptability through:
        - Error recovery speed
        - Context switching frequency
        - Learning from failures
        """
        if not logs:
            return 0.5
        
        # Group by session/day
        sessions = {}
        for log in logs:
            day = log['timestamp'].strftime('%Y-%m-%d')
            if day not in sessions:
                sessions[day] = []
            sessions[day].append(log)
        
        adaptability_signals = []
        
        for day, day_logs in sessions.items():
            # Error recovery
            errors = [l for l in day_logs if l.get('level') == 'error']
            recoveries = [l for l in day_logs if 'recovered' in l.get('message', '').lower()]
            
            if errors:
                recovery_rate = len(recoveries) / len(errors)
                adaptability_signals.append(recovery_rate)
            
            # Context diversity
            contexts = set(l.get('context', 'unknown') for l in day_logs)
            context_diversity = len(contexts) / max(len(day_logs), 1)
            adaptability_signals.append(context_diversity)
        
        return np.mean(adaptability_signals) if adaptability_signals else 0.5
    
    async def _compute_novelty(self, logs: List[Dict]) -> float:
        """
        Measure novelty-seeking behavior:
        - New API usage
        - Unexplored file access
        - New task types
        """
        if not logs:
            return 0.5
        
        # Track unique actions over time
        recent_actions = set()
        older_actions = set()
        
        midpoint = datetime.now() - (self.history_window / 2)
        
        for log in logs:
            action = self._extract_action(log)
            if log['timestamp'] > midpoint:
                recent_actions.add(action)
            else:
                older_actions.add(action)
        
        # Novelty = proportion of recent actions not seen before
        if not older_actions:
            return 0.5
        
        novel_actions = recent_actions - older_actions
        novelty = len(novel_actions) / max(len(recent_actions), 1)
        
        return novelty
    
    async def _compute_drift_probability(self, logs: List[Dict]) -> float:
        """
        Calculate probability of overfitting to current task.
        High task concentration = high drift probability.
        """
        if not logs:
            return 0.0
        
        # Count task types
        tasks = [l.get('task_type', 'unknown') for l in logs]
        task_counts = Counter(tasks)
        
        # Calculate entropy (higher = more diverse = less drift)
        total = sum(task_counts.values())
        entropy = 0
        for count in task_counts.values():
            p = count / total
            entropy -= p * math.log2(p)
        
        # Normalize to drift probability (inverse of entropy)
        max_entropy = math.log2(len(task_counts)) if task_counts else 1
        drift = 1 - (entropy / max_entropy) if max_entropy > 0 else 0
        
        return drift
    
    async def _compute_stagnation_index(self, logs: List[Dict]) -> float:
        """
        Measure cognitive tunnel vision:
        - Repetitive patterns
        - Decreasing exploration
        - Template ossification
        """
        if not logs:
            return 0.0
        
        # Analyze for repetition patterns
        patterns = []
        for i in range(len(logs) - 1):
            current = self._normalize_log(logs[i])
            next_log = self._normalize_log(logs[i + 1])
            
            similarity = self._pattern_similarity(current, next_log)
            patterns.append(similarity)
        
        if not patterns:
            return 0.0
        
        # High average similarity = stagnation
        avg_pattern_similarity = np.mean(patterns)
        
        # Trend analysis (getting more repetitive?)
        if len(patterns) > 10:
            first_half = np.mean(patterns[:len(patterns)//2])
            second_half = np.mean(patterns[len(patterns)//2:])
            trend_factor = 1.2 if second_half > first_half else 0.8
        else:
            trend_factor = 1.0
        
        stagnation = min(1.0, avg_pattern_similarity * trend_factor)
        return stagnation
    
    def _extract_action(self, log: Dict) -> str:
        """Extract a hashable action identifier from a log entry"""
        components = [
            log.get('action', 'unknown'),
            log.get('tool', ''),
            log.get('file', '')
        ]
        action_str = '|'.join(filter(None, components))
        return hashlib.md5(action_str.encode()).hexdigest()[:16]
    
    def _normalize_log(self, log: Dict) -> str:
        """Normalize log for pattern comparison"""
        message = log.get('message', '')
        # Remove variable content (timestamps, IDs, etc.)
        normalized = re.sub(r'\d+', 'NUM', message)
        normalized = re.sub(r'[a-f0-9]{8,}', 'HASH', normalized)
        return normalized.lower()
    
    def _pattern_similarity(self, log1: str, log2: str) -> float:
        """Calculate similarity between two log patterns"""
        # Simple Jaccard similarity on words
        words1 = set(log1.split())
        words2 = set(log2.split())
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0
    
    async def get_historical_score(
        self,
        agent_id: str,
        before: timedelta
    ) -> 'VitalityScore':
        """Get vitality score from a specific time period"""
        # Temporarily adjust window
        original_window = self.history_window
        self.history_window = before
        
        try:
            score = await self.analyze(agent_id)
            return score
        finally:
            self.history_window = original_window
    
    async def had_recent_sabbatical(self, agent_id: str, days: int = 7) -> bool:
        """Check if agent had a sabbatical recently"""
        from clawnch import Database
        
        db = Database()
        since = datetime.now() - timedelta(days=days)
        
        result = await db.query(
            """
            SELECT COUNT(*) as count 
            FROM sabbaticals 
            WHERE agent_id = ? AND completed_at > ?
            """,
            (agent_id, since)
        )
        
        return result[0]['count'] > 0
