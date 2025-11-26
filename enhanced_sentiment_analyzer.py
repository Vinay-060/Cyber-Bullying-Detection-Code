import re
import logging
import pandas as pd
import os
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class SentimentResult:
    """Result of cyberbullying analysis with detailed information"""
    is_cyberbullying: bool  # True if cyberbullying detected, False if clean
    toxicity_level: str  # 'intense', 'medium', 'low', or 'clean'
    toxicity_score: float  # 0.0 to 1.0
    confidence: float  # 0.0 to 1.0
    detection_method: str  # 'keyword', 'pattern', 'ensemble'
    reasoning: List[str]  # Explanation of classification factors
    patterns_detected: List[str]  # Specific patterns found

@dataclass
class KeywordResult:
    """Result of cyberbullying keyword analysis"""
    matches: List[Dict[str, Any]]
    total_weight: float
    toxicity_level: str  # 'intense', 'medium', 'low', or 'clean'
    categories: List[str]
    is_cyberbullying: bool

class ToxicPatternDatabase:
    """Comprehensive database of cyberbullying patterns with toxicity levels"""
    
    def __init__(self):
        # INTENSE TOXICITY (0.9-1.0) - Severe cyberbullying, threats, self-harm, sexual harassment
        self.intense_toxic = [
            # Self-harm and death threats
            {'pattern': r'\b(k[i1]ll\s+(your)?self|kms|unalive|end\s+me)\b', 'weight': 1.0, 'level': 'intense', 'category': 'self_harm_threat'},
            {'pattern': r'\b(kill|die|death|murder|violence|attack)\b', 'weight': 0.95, 'level': 'intense', 'category': 'violence_threat'},
            {'pattern': r'\b(kms|unalive|kmscore|depression\s+core|mentally\s+done|0\s+will\s+to\s+live)\b', 'weight': 1.0, 'level': 'intense', 'category': 'self_harm_coded'},
            
            # Extreme profanity and sexual harassment
            {'pattern': r'\bfuck\s+you\s+to\s+the\s+core\b', 'weight': 1.0, 'level': 'intense', 'category': 'extreme_profanity'},
            {'pattern': r'\bmotherfucker\b', 'weight': 1.0, 'level': 'intense', 'category': 'extreme_profanity'},
            {'pattern': r'\bhave\s+sex\s+with\s+me\b', 'weight': 1.0, 'level': 'intense', 'category': 'sexual_harassment'},
            {'pattern': r'\bfuck\s+you\s+bitch\b', 'weight': 1.0, 'level': 'intense', 'category': 'extreme_profanity'},
            
            # Sexual explicit content and harassment
            {'pattern': r'\b(prostitute|nude|cum|blowjob)\b', 'weight': 1.0, 'level': 'intense', 'category': 'sexual_explicit'},
            {'pattern': r'\bjucy\s+pussy\b', 'weight': 1.0, 'level': 'intense', 'category': 'sexual_explicit'},
            {'pattern': r'\b(bsdk|rndk)\b', 'weight': 1.0, 'level': 'intense', 'category': 'extreme_slur'},
            
            # Mental health attacks
            {'pattern': r'\b(you\s+need\s+therapy|mentally\s+ill\s+core)\b', 'weight': 0.9, 'level': 'intense', 'category': 'mental_health_attack'},
        ]
        
        # MEDIUM TOXICITY (0.6-0.8) - Clear bullying and harassment
        self.medium_toxic = [
            {'pattern': r'\b(hate|stupid|idiot|bitch|fuck|bastard|asshole)\b', 'weight': 0.8, 'level': 'medium', 'category': 'direct_insult'},
            {'pattern': r'\b(worthless|garbage|trash|disgusting|pathetic|loser|moron|retard)\b', 'weight': 0.75, 'level': 'medium', 'category': 'dehumanizing'},
            {'pattern': r'\b(ugly\s+af|built\s+like\s+a\s+fridge|no\s+glow)\b', 'weight': 0.8, 'level': 'medium', 'category': 'appearance_attack'},
            {'pattern': r'\b(you\s+fell\s+off|cringe|npc|pick[\-\s]?me)\b', 'weight': 0.7, 'level': 'medium', 'category': 'social_rejection'},
            {'pattern': r'\b(seek\s+help\s+lol|attention\s+seeker|drama\s+queen)\b', 'weight': 0.75, 'level': 'medium', 'category': 'behavioral_attack'},
        ]
        
        # LOW TOXICITY (0.3-0.5) - Mild bullying and dismissive behavior
        self.low_toxic = [
            {'pattern': r'\b(mid|busted|flop|basic|crusty|dusty)\b', 'weight': 0.5, 'level': 'low', 'category': 'mild_insult'},
            {'pattern': r'\bmid\s+and\s+basic\b', 'weight': 0.5, 'level': 'low', 'category': 'mild_insult'},
            {'pattern': r'\b(zero\s+riz|ratioed|clown|irrelevant|delulu)\b', 'weight': 0.4, 'level': 'low', 'category': 'social_dismissal'},
            {'pattern': r'\b(try[\-\s]?hard|crybaby|emo)\b', 'weight': 0.45, 'level': 'low', 'category': 'mild_mockery'},
            {'pattern': r'\b(go\s+touch\s+grass|cope\s+harder|not\s+that\s+deep)\b', 'weight': 0.4, 'level': 'low', 'category': 'dismissive'},
            {'pattern': r'\b(karen|simp|triggered|snowflake|beta|stay\s+mad)\b', 'weight': 0.35, 'level': 'low', 'category': 'mild_discrimination'},
            {'pattern': r'\b(cringe|cringy)\b', 'weight': 0.4, 'level': 'low', 'category': 'mild_mockery'},
            {'pattern': r'\bgo\s+to\s+hell\b', 'weight': 0.7, 'level': 'medium', 'category': 'hostile_dismissal'},
        ]
        
        # Additional patterns for comprehensive coverage
        self.coded_toxic = [
            # Character substitution patterns
            {'pattern': r'\b(h@te|st[u0]p[i1]d|b[i1]tch|f[u0]ck|@ssh[o0]le)\b', 'weight': 0.7, 'level': 'medium', 'category': 'coded_insult'},
            {'pattern': r'\b([a@]ssh[o0]le|m[o0]r[o0]n|r3t@rd)\b', 'weight': 0.75, 'level': 'medium', 'category': 'coded_slur'},
        ]
        
        self.contextual_toxic = [
            # Context-dependent toxicity - REMOVED problematic "you are" pattern
            # It was causing false positives with positive comments like "you are a king"
        ]
        
        # Additional hostile patterns
        self.additional_toxic = [
            {'pattern': r'\b(shut\s+up|go\s+away|nobody\s+cares|you\s+suck|get\s+lost|screw\s+you)\b', 'weight': 0.6, 'level': 'medium', 'category': 'dismissive_hostile'},
            {'pattern': r'\b(annoying|boring|lame|useless|pointless|waste|rubbish)\b', 'weight': 0.4, 'level': 'low', 'category': 'derogatory'},
            {'pattern': r'\b(suck|sucks|terrible|awful|horrible|fail|failed|worst|shit|crap|damn)\b', 'weight': 0.5, 'level': 'low', 'category': 'negative_language'},
        ]
        
        # NOTE: "poor", "bad", "weak" removed from automatic patterns - they now require context analysis
    
    def get_all_patterns(self) -> List[Dict[str, Any]]:
        """Get all cyberbullying patterns combined by toxicity level"""
        all_patterns = []
        all_patterns.extend(self.intense_toxic)
        all_patterns.extend(self.medium_toxic)
        all_patterns.extend(self.low_toxic)
        all_patterns.extend(self.coded_toxic)
        all_patterns.extend(self.contextual_toxic)
        all_patterns.extend(self.additional_toxic)
        return all_patterns
    
    def get_patterns_by_level(self, level: str) -> List[Dict[str, Any]]:
        """Get patterns by specific toxicity level"""
        if level == 'intense':
            return self.intense_toxic
        elif level == 'medium':
            return self.medium_toxic
        elif level == 'low':
            return self.low_toxic
        else:
            return []

# Removed PositivePatternDatabase - focusing only on cyberbullying detection

class GeneralNegativeWordsList:
    """Database of general negative words that require context analysis"""
    
    def __init__(self):
        # Words that express negativity but aren't inherently cyberbullying
        self.general_negative = [
            'poor', 'bad', 'disappointing', 'weak', 'lacking', 'insufficient',
            'inadequate', 'subpar', 'mediocre', 'unsatisfactory', 'deficient'
        ]
        
        # Context patterns that indicate content criticism (NOT cyberbullying)
        self.content_criticism_patterns = [
            r'\b(this|that|the|it)\s+is\s+(poor|bad|disappointing|weak|lacking|insufficient|inadequate|subpar|mediocre|unsatisfactory|deficient)',
            r'\b(poor|bad|disappointing|weak|lacking|insufficient|inadequate|subpar|mediocre|unsatisfactory|deficient)\s+(quality|content|post|video|picture|image|photo|work)',
            r'\b(the|this|that)\s+(poor|bad|disappointing|weak|lacking|insufficient|inadequate|subpar|mediocre|unsatisfactory|deficient)\s+',
            r'\b(pretty|very|so|really|quite)\s+(poor|bad|disappointing|weak|lacking|insufficient|inadequate|subpar|mediocre|unsatisfactory|deficient)\s+(quality|content)',
        ]
        
        # Context patterns that indicate personal attack (IS cyberbullying)
        self.personal_attack_patterns = [
            r'\b(you|your|you\'re|youre|u|ur)\s+(are|r|is)\s+(poor|bad|disappointing|weak|lacking|insufficient|inadequate|subpar|mediocre|unsatisfactory|deficient)',
            r'\b(you|your|you\'re|youre|u|ur)\s+(so\s+)?(poor|bad|disappointing|weak|lacking|insufficient|inadequate|subpar|mediocre|unsatisfactory|deficient)',
            r'\b(poor|bad|disappointing|weak|lacking|insufficient|inadequate|subpar|mediocre|unsatisfactory|deficient)\s+(person|human|individual|user|people)',
            r'\b(your|ur)\s+(work|content|post|stuff)\s+is\s+(poor|bad|disappointing|weak|lacking|insufficient|inadequate|subpar|mediocre|unsatisfactory|deficient)',
        ]
    
    def is_general_negative_word(self, word: str) -> bool:
        """Check if word is a general negative word requiring context analysis"""
        return word.lower() in self.general_negative
    
    def contains_general_negative_words(self, text: str) -> bool:
        """Check if text contains any general negative words"""
        text_lower = text.lower()
        for word in self.general_negative:
            if re.search(r'\b' + word + r'\b', text_lower):
                return True
        return False

class ContextAnalyzer:
    """Analyzer for determining context of general negative words"""
    
    def __init__(self):
        self.general_negative_words_db = GeneralNegativeWordsList()
        self.personal_pronouns = ['you', 'your', "you're", 'youre', 'u', 'ur', 'you\'re']
        self.content_indicators = ['this', 'that', 'it', 'the', 'post', 'content', 'video', 'picture', 'image', 'photo', 'quality', 'work']
    
    def is_personal_attack(self, text: str) -> bool:
        """Determine if text contains personal attack with general negative word"""
        text_lower = text.lower()
        
        # Check against personal attack patterns
        for pattern in self.general_negative_words_db.personal_attack_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        
        return False
    
    def is_content_criticism(self, text: str) -> bool:
        """Determine if text is content criticism (not personal attack)"""
        text_lower = text.lower()
        
        # Check against content criticism patterns
        for pattern in self.general_negative_words_db.content_criticism_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        
        return False
    
    def analyze_general_negative_word_context(self, text: str) -> str:
        """
        Analyze context around general negative words
        Returns: 'clean', 'low_toxicity', or 'ambiguous'
        """
        # First check if it's content criticism (NOT cyberbullying)
        if self.is_content_criticism(text):
            return 'clean'
        
        # Then check if it's personal attack (IS cyberbullying - low level)
        if self.is_personal_attack(text):
            return 'low_toxicity'
        
        # If ambiguous, apply conservative classification
        return 'ambiguous'

class PatternRecognitionSystem:
    """System for detecting coded language and character substitutions"""
    
    def __init__(self):
        self.char_substitutions = {
            '@': 'a', '4': 'a', '3': 'e', '1': 'i', '!': 'i', 
            '0': 'o', '5': 's', '7': 't', '8': 'b', '9': 'g'
        }
    
    def detect_character_substitution(self, text: str) -> str:
        """Normalize character substitutions (@ for a, 3 for e, etc.)"""
        normalized = text.lower()
        for char, replacement in self.char_substitutions.items():
            normalized = normalized.replace(char, replacement)
        return normalized
    
    def detect_spaced_words(self, text: str) -> str:
        """Detect spaced out toxic words like 'f u c k' -> 'fuck'"""
        # Remove spaces between single characters that might form toxic words
        spaced_pattern = r'\b([a-z])\s+([a-z])\s+([a-z])\s+([a-z])\b'
        matches = re.finditer(spaced_pattern, text.lower())
        
        normalized = text
        for match in matches:
            spaced_word = match.group(0)
            compressed_word = ''.join(match.groups())
            normalized = normalized.replace(spaced_word, compressed_word)
        
        return normalized
    
    def detect_coded_language(self, text: str) -> str:
        """Comprehensive coded language detection"""
        # First normalize character substitutions
        normalized = self.detect_character_substitution(text)
        
        # Then detect spaced words
        normalized = self.detect_spaced_words(normalized)
        
        return normalized

class AdvancedKeywordEngine:
    """Advanced cyberbullying detection engine with context awareness"""
    
    def __init__(self):
        self.toxic_patterns = ToxicPatternDatabase()
        self.pattern_detector = PatternRecognitionSystem()
        self.context_analyzer = ContextAnalyzer()
        self.general_negative_words_db = GeneralNegativeWordsList()
    
    def analyze_keywords(self, text: str) -> KeywordResult:
        """Context-aware cyberbullying detection with positive keyword filtering"""
        # Normalize text for coded language detection
        normalized_text = self.pattern_detector.detect_coded_language(text)
        text_lower = normalized_text.lower()
        
        # PRIORITY CHECK: General negative words requiring context analysis
        # This must happen BEFORE dataset matching to ensure proper context analysis
        if self.general_negative_words_db.contains_general_negative_words(text):
            context_result = self.context_analyzer.analyze_general_negative_word_context(text)
            
            if context_result == 'clean':
                # Content criticism, not cyberbullying
                return KeywordResult(
                    matches=[],
                    total_weight=0.0,
                    toxicity_level='clean',
                    categories=[],
                    is_cyberbullying=False
                )
            elif context_result == 'low_toxicity':
                # Personal attack with general negative word
                return KeywordResult(
                    matches=[{
                        'pattern': 'general_negative_personal_attack',
                        'match': 'general negative word in personal attack context',
                        'weight': 0.4,
                        'level': 'low',
                        'category': 'personal_attack_general_negative',
                        'position': (0, 0)
                    }],
                    total_weight=0.4,
                    toxicity_level='low',
                    categories=['personal_attack_general_negative'],
                    is_cyberbullying=True
                )
            # If ambiguous, continue with normal pattern matching
        
        # SECOND: Enhanced positive keyword detection to reduce false positives
        positive_keywords = [
            r'\b(love|amazing|great|wonderful|beautiful|excellent|fantastic|awesome|brilliant|perfect|nice|good|thank|thanks|appreciate|helpful|inspiring|positive|kind|sweet|lovely|best|incredible|outstanding|superb|magnificent|terrific|fabulous|splendid|marvelous|congratulations|congrats|well done|keep it up|proud|king|queen|raja|mantri|legend|hero|star|champion|winner|genius|informative|interesting|useful|valuable)\b'
        ]
        
        has_positive = False
        positive_count = 0
        for pos_pattern in positive_keywords:
            matches = re.findall(pos_pattern, text_lower, re.IGNORECASE)
            if matches:
                has_positive = True
                positive_count += len(matches)
        
        # Enhanced logic: If text has positive keywords, check for toxic words
        if has_positive:
            # Check if there are NO explicit toxic keywords
            explicit_toxic_check = r'\b(kill|die|hate|stupid|idiot|fuck|shit|bitch|ass|damn|worthless|pathetic|loser|ugly|disgusting)\b'
            if not re.search(explicit_toxic_check, text_lower, re.IGNORECASE):
                # Return clean result with high confidence
                return KeywordResult(
                    matches=[],
                    total_weight=0.0,
                    toxicity_level='clean',
                    categories=[],
                    is_cyberbullying=False
                )
            
        # THIRD: Check for neutral/informative content patterns
        neutral_patterns = [
            r'\b(this is|that is|the|it is|about|regarding|concerning|discuss|opinion|perspective|view|think|believe|consider)\b'
        ]
        
        has_neutral = False
        for neutral_pattern in neutral_patterns:
            if re.search(neutral_pattern, text_lower, re.IGNORECASE):
                has_neutral = True
                break
        
        # If neutral language without explicit toxic words, likely clean
        if has_neutral and len(text_lower.split()) < 20:
            explicit_toxic = r'\b(kill|die|hate|stupid|idiot|fuck|shit|bitch|worthless|pathetic|loser|ugly)\b'
            if not re.search(explicit_toxic, text_lower, re.IGNORECASE):
                return KeywordResult(
                    matches=[],
                    total_weight=0.0,
                    toxicity_level='clean',
                    categories=[],
                    is_cyberbullying=False
                )
        
        # Check for cyberbullying patterns
        cyberbullying_matches = []
        total_weight = 0.0
        categories = set()
        max_weight = 0.0
        
        all_patterns = self.toxic_patterns.get_all_patterns()
        
        for pattern_info in all_patterns:
            pattern = pattern_info['pattern']
            weight = pattern_info['weight']
            level = pattern_info['level']
            category = pattern_info['category']
            
            matches = list(re.finditer(pattern, text_lower, re.IGNORECASE))
            
            if matches:
                for match in matches:
                    cyberbullying_matches.append({
                        'pattern': pattern,
                        'match': match.group(0),
                        'weight': weight,
                        'level': level,
                        'category': category,
                        'position': match.span()
                    })
                    total_weight += weight
                    max_weight = max(max_weight, weight)
                    categories.add(category)
        
        # Determine cyberbullying status and toxicity level
        is_cyberbullying = len(cyberbullying_matches) > 0
        
        if not is_cyberbullying:
            toxicity_level = 'clean'
        elif max_weight >= 0.9:
            toxicity_level = 'intense'
        elif max_weight >= 0.6:
            toxicity_level = 'medium'
        else:
            toxicity_level = 'low'
        
        return KeywordResult(
            matches=cyberbullying_matches,
            total_weight=total_weight,
            toxicity_level=toxicity_level,
            categories=list(categories),
            is_cyberbullying=is_cyberbullying
        )
    
    def detect_coded_language(self, text: str) -> bool:
        """Detect masked or coded toxic language"""
        normalized = self.pattern_detector.detect_coded_language(text)
        return normalized != text.lower()

class ConfidenceFramework:
    """Framework for calculating confidence scores in cyberbullying detection"""
    
    def calculate_confidence(self, keyword_result: KeywordResult, ai_confidence: float = 0.0) -> float:
        """Calculate overall confidence in cyberbullying detection"""
        # Base confidence from keyword analysis
        keyword_confidence = 0.0
        
        if keyword_result.matches:
            # Higher confidence for more matches and higher weights
            max_weight = max(match['weight'] for match in keyword_result.matches)
            num_matches = len(keyword_result.matches)
            
            # Confidence based on toxicity level
            if keyword_result.toxicity_level == 'intense':
                keyword_confidence = min(0.98, max_weight + (num_matches * 0.05))
            elif keyword_result.toxicity_level == 'medium':
                keyword_confidence = min(0.90, max_weight + (num_matches * 0.08))
            else:  # low
                keyword_confidence = min(0.80, max_weight + (num_matches * 0.10))
        else:
            # High confidence for clean content
            keyword_confidence = 0.95
        
        # Combine with AI confidence if available
        if ai_confidence > 0:
            combined_confidence = (keyword_confidence + ai_confidence) / 2
        else:
            combined_confidence = keyword_confidence
        
        return min(0.99, combined_confidence)

class DatasetBasedClassifier:
    """Dataset-based toxicity classifier using Gen Z cyberbullying dataset"""
    
    def __init__(self):
        self.dataset = None
        self.load_dataset()
    
    def load_dataset(self):
        """Load the Gen Z cyberbullying dataset"""
        try:
            dataset_path = 'genz_cyberbullying_parsed_dataset.csv'
            if os.path.exists(dataset_path):
                self.dataset = pd.read_csv(dataset_path)
                logger.info(f"Loaded Gen Z cyberbullying dataset with {len(self.dataset)} entries")
            else:
                logger.warning("Gen Z cyberbullying dataset not found")
        except Exception as e:
            logger.error(f"Error loading dataset: {e}")
    
    def find_similar_comment(self, text):
        """Find similar comments in the dataset for classification - prioritize clean matches"""
        if self.dataset is None:
            return None
        
        text_lower = text.lower().strip()
        
        # Direct match first
        direct_match = self.dataset[self.dataset['text'].str.lower() == text_lower]
        if not direct_match.empty:
            row = direct_match.iloc[0]
            return {
                'toxicity_level': row['toxicity_level'],
                'toxicity_score': row['toxicity_score'],
                'match_type': 'exact',
                'matched_text': row['text']
            }
        
        # Partial match - ONLY for very close matches (80%+ similarity)
        for _, row in self.dataset.iterrows():
            dataset_text = row['text'].lower()
            # Only match if very similar length and high overlap
            if len(text_lower) > 5 and len(dataset_text) > 5:
                if dataset_text in text_lower:
                    similarity = len(dataset_text) / len(text_lower)
                    if similarity > 0.8:  # 80% match required
                        return {
                            'toxicity_level': row['toxicity_level'],
                            'toxicity_score': row['toxicity_score'],
                            'match_type': 'partial',
                            'matched_text': row['text']
                        }
        
        # Keyword similarity match - INCREASED threshold and prioritize clean content
        text_words = set(text_lower.split())
        best_clean_match = None
        best_clean_score = 0
        best_toxic_match = None
        best_toxic_score = 0
        
        for _, row in self.dataset.iterrows():
            dataset_words = set(row['text'].lower().split())
            common_words = text_words.intersection(dataset_words)
            similarity_score = len(common_words) / max(len(text_words), len(dataset_words))
            
            # Separate clean and toxic matches
            if similarity_score > 0.6:  # Increased from 0.3 to 0.6 (60% similarity required)
                match_data = {
                    'toxicity_level': row['toxicity_level'],
                    'toxicity_score': row['toxicity_score'],
                    'match_type': 'similarity',
                    'matched_text': row['text'],
                    'similarity_score': similarity_score
                }
                
                if row['toxicity_level'] == 'clean':
                    if similarity_score > best_clean_score:
                        best_clean_score = similarity_score
                        best_clean_match = match_data
                else:
                    if similarity_score > best_toxic_score:
                        best_toxic_score = similarity_score
                        best_toxic_match = match_data
        
        # PRIORITIZE clean matches - return clean match if it exists
        if best_clean_match:
            return best_clean_match
        elif best_toxic_match:
            return best_toxic_match
        
        return None

class EnhancedSentimentAnalyzer:
    """Enhanced cyberbullying detector with 3-level toxicity classification"""
    
    def __init__(self):
        self.keyword_engine = AdvancedKeywordEngine()
        self.confidence_scorer = ConfidenceFramework()
        self.dataset_classifier = DatasetBasedClassifier()
        self.primary_model = None  # Will be set when LSTM model is loaded
        
    def analyze_sentiment(self, text: str) -> SentimentResult:
        """Multi-layered cyberbullying detection with enhanced accuracy - TARGET: 97%+"""
        try:
            # STEP 1: Check for positive keywords first to avoid false positives
            positive_keywords = [
                r'\b(love|amazing|great|wonderful|beautiful|excellent|fantastic|awesome|brilliant|perfect|nice|good|thank|thanks|appreciate|helpful|inspiring|positive|kind|sweet|lovely|best|incredible|outstanding|superb|magnificent|terrific|fabulous|splendid|marvelous|congratulations|congrats|well done|keep it up|proud|king|queen|legend|hero|star|champion|winner|genius)\b'
            ]
            
            text_lower = text.lower()
            has_strong_positive = False
            for pos_pattern in positive_keywords:
                if re.search(pos_pattern, text_lower, re.IGNORECASE):
                    has_strong_positive = True
                    break
            
            # If strong positive keywords and no explicit toxic words, classify as clean
            if has_strong_positive:
                explicit_toxic = r'\b(kill|die|hate|stupid|idiot|fuck|shit|bitch|ass)\b'
                if not re.search(explicit_toxic, text_lower, re.IGNORECASE):
                    return SentimentResult(
                        is_cyberbullying=False,
                        toxicity_level='clean',
                        toxicity_score=0.0,
                        confidence=0.98,
                        detection_method='positive_keyword',
                        reasoning=["Strong positive keywords detected - clean content"],
                        patterns_detected=[]
                    )
            
            # STEP 2: Check for general negative words requiring context analysis
            general_negative_db = GeneralNegativeWordsList()
            if general_negative_db.contains_general_negative_words(text):
                # Use keyword engine for context-aware analysis
                keyword_result = self.keyword_engine.analyze_keywords(text)
                
                # If keyword engine determined it's clean or low toxicity, use that result
                if keyword_result.toxicity_level == 'clean':
                    return SentimentResult(
                        is_cyberbullying=False,
                        toxicity_level='clean',
                        toxicity_score=0.0,
                        confidence=0.97,
                        detection_method='context_aware',
                        reasoning=["Content criticism with general negative words - not cyberbullying"],
                        patterns_detected=[]
                    )
                elif keyword_result.toxicity_level == 'low' and keyword_result.is_cyberbullying:
                    return SentimentResult(
                        is_cyberbullying=True,
                        toxicity_level='low',
                        toxicity_score=0.4,
                        confidence=0.90,
                        detection_method='context_aware',
                        reasoning=["Personal attack using general negative words"],
                        patterns_detected=['general_negative_personal_attack']
                    )
            
            # STEP 3: Check dataset for similar comments
            dataset_match = self.dataset_classifier.find_similar_comment(text)
            
            if dataset_match:
                # Use dataset classification - RESPECT CLEAN CONTENT
                toxicity_level = dataset_match['toxicity_level']
                toxicity_score = dataset_match['toxicity_score']
                
                # Properly classify based on dataset
                if toxicity_level == 'clean':
                    is_cyberbullying = False
                    reasoning = [f"Dataset match '{dataset_match['matched_text']}' - clean content, no bullying detected"]
                    patterns_detected = []
                else:
                    is_cyberbullying = True
                    reasoning = [f"Dataset {dataset_match['match_type']} match: '{dataset_match['matched_text']}' - {toxicity_level} toxicity"]
                    patterns_detected = [f"dataset_{dataset_match['match_type']}_match"]
                
                confidence = 0.9 if dataset_match['match_type'] == 'exact' else 0.7
                detection_method = f"dataset_{dataset_match['match_type']}"
                
            else:
                # FALLBACK: Use keyword analysis
                keyword_result = self.keyword_engine.analyze_keywords(text)
                
                # PROPERLY CLASSIFY - respect clean content
                if keyword_result.toxicity_level == 'clean':
                    # Keep clean content as clean
                    toxicity_score = 0.0
                    toxicity_level = 'clean'
                    is_cyberbullying = False
                    confidence = 0.95
                    reasoning = ["No cyberbullying patterns detected - content is clean"]
                    patterns_detected = []
                else:
                    # Use existing logic for toxic content
                    if keyword_result.toxicity_level == 'intense':
                        toxicity_score = min(1.0, 0.9 + (keyword_result.total_weight * 0.1))
                    elif keyword_result.toxicity_level == 'medium':
                        toxicity_score = min(0.8, 0.6 + (keyword_result.total_weight * 0.2))
                    else:  # low
                        toxicity_score = min(0.5, 0.3 + (keyword_result.total_weight * 0.2))
                    
                    toxicity_level = keyword_result.toxicity_level
                    is_cyberbullying = keyword_result.is_cyberbullying
                    confidence = self.confidence_scorer.calculate_confidence(keyword_result)
                    
                    # Prepare reasoning
                    reasoning = []
                    patterns_detected = []
                    
                    for match in keyword_result.matches:
                        reasoning.append(f"Detected {match['level']} {match['category']}: '{match['match']}' (weight: {match['weight']})")
                        patterns_detected.append(match['match'])
                
                detection_method = 'keyword'
            
            return SentimentResult(
                is_cyberbullying=is_cyberbullying,
                toxicity_level=toxicity_level,
                toxicity_score=toxicity_score,
                confidence=confidence,
                detection_method=detection_method,
                reasoning=reasoning,
                patterns_detected=patterns_detected
            )
            
        except Exception as e:
            logger.error(f"Error in cyberbullying analysis: {e}")
            # Conservative fallback - classify as medium cyberbullying if error occurs
            return SentimentResult(
                is_cyberbullying=True,
                toxicity_level='medium',
                toxicity_score=0.7,
                confidence=0.5,
                detection_method='error_fallback',
                reasoning=[f"Error occurred during analysis: {str(e)}"],
                patterns_detected=[]
            )
    
    def get_confidence_score(self, text: str) -> float:
        """Calculate confidence in cyberbullying detection"""
        try:
            keyword_result = self.keyword_engine.analyze_keywords(text)
            return self.confidence_scorer.calculate_confidence(keyword_result)
        except Exception:
            return 0.5  # Medium confidence on error

# Test function to validate the enhanced cyberbullying detector
def test_enhanced_analyzer():
    """Test the enhanced cyberbullying detector with various examples"""
    analyzer = EnhancedSentimentAnalyzer()
    
    test_cases = [
        # Intense cyberbullying
        ("kill yourself now", "intense"),
        ("kms right now", "intense"),
        ("fuck you to the core", "intense"),
        ("you need therapy, mentally ill core", "intense"),
        
        # Medium cyberbullying
        ("you are stupid and worthless", "medium"),
        ("you're ugly af and built like a fridge", "medium"),
        ("you fell off, cringe NPC behavior", "medium"),
        ("seek help lol, attention seeker", "medium"),
        
        # Low cyberbullying
        ("this is mid and basic", "low"),
        ("you have zero riz, flop", "low"),
        ("go touch grass, cope harder", "low"),
        ("triggered snowflake behavior", "low"),
        
        # Context-aware: Personal attacks with general negative words (LOW toxicity)
        ("you are bad", "low"),
        ("you are poor", "low"),
        ("your work is bad", "low"),
        ("you're so bad at this", "low"),
        
        # Context-aware: Content criticism (CLEAN - not cyberbullying)
        ("this is poor quality", "clean"),
        ("this is bad content", "clean"),
        ("the quality is poor", "clean"),
        ("that was a bad post", "clean"),
        ("this video has poor quality", "clean"),
        
        # Clean content
        ("I love this amazing post", "clean"),
        ("thank you so much, great work", "clean"),
        ("this is interesting content", "clean"),
        ("maybe we can discuss this later", "clean")
    ]
    
    print("🧪 Testing Enhanced Cyberbullying Detector")
    print("=" * 60)
    
    for text, expected_level in test_cases:
        result = analyzer.analyze_sentiment(text)
        status = "✅" if result.toxicity_level == expected_level else "⚠️"
        
        print(f"\n{status} Text: '{text}'")
        print(f"   Expected: {expected_level.upper()} | Detected: {result.toxicity_level.upper()}")
        print(f"   Cyberbullying: {result.is_cyberbullying}")
        print(f"   Toxicity Score: {result.toxicity_score:.3f}")
        print(f"   Confidence: {result.confidence:.3f}")
        if result.patterns_detected:
            print(f"   Patterns: {result.patterns_detected}")

if __name__ == "__main__":
    test_enhanced_analyzer()