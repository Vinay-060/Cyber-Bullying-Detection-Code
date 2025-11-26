# Sentiment Analysis Enhancement Design

## Overview

This design document outlines the architecture and implementation approach for achieving exact detection of toxic and positive comments. The enhanced system will use a multi-layered approach combining improved LSTM models, advanced keyword analysis, pattern recognition, and contextual understanding to eliminate false positives and negatives.

## Architecture

### Core Components

1. **Enhanced LSTM Model Layer**
   - Primary classification engine with >99% accuracy target
   - Bidirectional LSTM with attention mechanisms
   - Ensemble of specialized models for different toxicity types

2. **Advanced Keyword Analysis Engine**
   - Comprehensive toxic pattern database
   - Context-aware keyword matching
   - Dynamic pattern learning and adaptation

3. **Pattern Recognition System**
   - Coded language detection (l33t speak, character substitution)
   - Sarcasm and irony detection
   - Contextual sentiment analysis

4. **Context-Aware Classification Engine**
   - General negative word detection and analysis
   - Personal attack vs content criticism distinction
   - Pronoun and target identification
   - Sentence structure analysis for intent determination

5. **Confidence Scoring Framework**
   - Multi-model consensus scoring
   - Uncertainty quantification
   - Threshold-based decision making

6. **Fallback Detection System**
   - Robust keyword-based classification
   - Rule-based pattern matching
   - Emergency classification for model failures

## Components and Interfaces

### Enhanced Sentiment Analyzer

```python
class EnhancedSentimentAnalyzer:
    def __init__(self):
        self.primary_model = None
        self.ensemble_models = []
        self.keyword_engine = AdvancedKeywordEngine()
        self.pattern_detector = PatternRecognitionSystem()
        self.confidence_scorer = ConfidenceFramework()
    
    def analyze_sentiment(self, text: str) -> SentimentResult:
        """Multi-layered sentiment analysis with exact detection"""
        pass
    
    def get_confidence_score(self, text: str) -> float:
        """Calculate confidence in classification decision"""
        pass
```

### Advanced Keyword Engine

```python
class AdvancedKeywordEngine:
    def __init__(self):
        self.toxic_patterns = ToxicPatternDatabase()
        self.positive_patterns = PositivePatternDatabase()
        self.context_analyzer = ContextAnalyzer()
        self.general_negative_words = GeneralNegativeWordsList()
    
    def analyze_keywords(self, text: str) -> KeywordResult:
        """Context-aware keyword analysis"""
        pass
    
    def detect_coded_language(self, text: str) -> bool:
        """Detect masked or coded toxic language"""
        pass
    
    def requires_context_analysis(self, text: str) -> bool:
        """Check if text contains general negative words requiring context analysis"""
        pass
```

### Context Analyzer

```python
class ContextAnalyzer:
    def __init__(self):
        self.general_negative_words = ['poor', 'bad', 'disappointing', 'weak', 'lacking']
        self.personal_pronouns = ['you', 'your', 'you\'re', 'youre', 'u', 'ur']
        self.content_indicators = ['this', 'that', 'it', 'the', 'post', 'content', 'video', 'picture']
    
    def is_personal_attack(self, text: str, negative_word: str) -> bool:
        """Determine if negative word is used in personal attack context"""
        pass
    
    def is_content_criticism(self, text: str, negative_word: str) -> bool:
        """Determine if negative word is used for content criticism"""
        pass
    
    def analyze_general_negative_word(self, text: str) -> ContextResult:
        """Analyze context around general negative words"""
        pass
```

### Pattern Recognition System

```python
class PatternRecognitionSystem:
    def detect_sarcasm(self, text: str) -> bool:
        """Detect sarcastic positive statements"""
        pass
    
    def analyze_context(self, text: str, conversation_history: List[str]) -> ContextResult:
        """Analyze sentiment in conversational context"""
        pass
    
    def detect_character_substitution(self, text: str) -> str:
        """Normalize character substitutions (@ for a, 3 for e, etc.)"""
        pass
```

## Data Models

### SentimentResult

```python
@dataclass
class SentimentResult:
    sentiment: str  # 'positive' or 'negative'
    toxicity_score: float  # 0.0 to 1.0
    confidence: float  # 0.0 to 1.0
    detection_method: str  # 'lstm', 'keyword', 'pattern', 'ensemble'
    reasoning: List[str]  # Explanation of classification factors
    patterns_detected: List[str]  # Specific patterns found
```

### Enhanced Toxic Pattern Database

```python
class ToxicPatternDatabase:
    def __init__(self):
        self.explicit_toxic = [
            # Traditional toxic words
            {'pattern': r'\b(hate|stupid|idiot|bitch|fuck|bastard|asshole|penis)\b', 'weight': 0.9, 'category': 'explicit'},
            {'pattern': r'\b(k[i1]ll\s+(your)?self|kms|unalive|end\s+me)\b', 'weight': 1.0, 'category': 'self_harm'},
            {'pattern': r'\bfuck\s+you\s+to\s+the\s+core\b', 'weight': 1.0, 'category': 'extreme_profanity'},
        ]
        
        self.genz_toxic = [
            # Gen Z toxic slang
            {'pattern': r'\b(ugly\s+af|mid|busted|no\s+glow|built\s+like\s+a\s+fridge)\b', 'weight': 0.9, 'category': 'appearance_shaming'},
            {'pattern': r'\b(flop|basic|crusty|dusty|zero\s+riz)\b', 'weight': 0.8, 'category': 'social_shaming'},
            {'pattern': r'\b(ratioed|clown|you\s+fell\s+off|cringe|npc)\b', 'weight': 0.8, 'category': 'social_rejection'},
            {'pattern': r'\b(pick[\-\s]?me|main\s+character\s+energy|irrelevant|delulu)\b', 'weight': 0.7, 'category': 'personality_attack'},
            {'pattern': r'\b(try[\-\s]?hard|crybaby|seek\s+help\s+lol|attention\s+seeker)\b', 'weight': 0.8, 'category': 'behavioral_shaming'},
            {'pattern': r'\b(emo|go\s+touch\s+grass|cope\s+harder|not\s+that\s+deep)\b', 'weight': 0.7, 'category': 'dismissive'},
            {'pattern': r'\b(you\s+need\s+therapy|drama\s+queen|mentally\s+ill\s+core)\b', 'weight': 0.9, 'category': 'mental_health_mockery'},
        ]
        
        self.hate_discrimination = [
            # Coded hate speech and discrimination
            {'pattern': r'\b(karen|simp|incel|femboy|triggered|snowflake)\b', 'weight': 0.8, 'category': 'discriminatory'},
            {'pattern': r'\b(beta|sigma|woke|stay\s+mad)\b', 'weight': 0.6, 'category': 'ideological_attack'},
        ]
        
        self.cancel_culture = [
            # Public shaming and cancel culture terms
            {'pattern': r'\b(canceled|exposed|dragged|ratio\s*\+\s*l\s*\+\s*no\s+one\s+asked)\b', 'weight': 0.8, 'category': 'public_shaming'},
            {'pattern': r'\b(clowning|mid\s+take|delete\s+ur\s+account|you\'?re\s+done)\b', 'weight': 0.8, 'category': 'social_destruction'},
            {'pattern': r'\b(caught\s+lacking|embarrassing)\b', 'weight': 0.7, 'category': 'humiliation'},
        ]
        
        self.self_harm_coded = [
            # Coded self-harm references
            {'pattern': r'\b(kms|unalive|end\s+me|i\s+can\'?t\s+anymore|kmscore)\b', 'weight': 1.0, 'category': 'self_harm_coded'},
            {'pattern': r'\b(depression\s+core|mentally\s+done|0\s+will\s+to\s+live)\b', 'weight': 0.9, 'category': 'mental_health_crisis'},
        ]
        
        self.manipulative = [
            # Gaslighting and manipulation terms
            {'pattern': r'\b(gaslight|toxic|lovebomb|manipulator|red\s+flag)\b', 'weight': 0.7, 'category': 'manipulation'},
            {'pattern': r'\bdelulu\s+is\s+the\s+solulu\b', 'weight': 0.6, 'category': 'dismissive_manipulation'},
        ]
        
        self.coded_toxic = [
            # Character substitution patterns
            {'pattern': r'\b(h@te|st[u0]p[i1]d|b[i1]tch|f[u0]ck|@ssh[o0]le)\b', 'weight': 0.8, 'category': 'coded'},
            {'pattern': r'\b69\b', 'weight': 0.6, 'category': 'sexual_reference'},
        ]
        
        self.contextual_toxic = [
            # Context-dependent toxicity
            {'pattern': r'\byou\s+(are|r)\s+', 'requires_negative_follow': True, 'weight': 0.7, 'category': 'personal_attack_setup'},
            {'pattern': r'\bl\s*\+\s*', 'requires_context': True, 'weight': 0.8, 'category': 'ratio_attack'},
        ]
```

### Enhanced Positive Pattern Database

```python
class PositivePatternDatabase:
    def __init__(self):
        self.explicit_positive = [
            {'pattern': r'\b(love|amazing|great|wonderful)\b', 'weight': 0.8, 'category': 'direct'},
            {'pattern': r'\b(thank\s+you|thanks|appreciate)\b', 'weight': 0.9, 'category': 'gratitude'},
        ]
        
        self.informal_positive = [
            {'pattern': r'\b(awesome|cool|nice|sweet)\b', 'weight': 0.7, 'category': 'informal'},
            {'pattern': r'\b(good\s+job|well\s+done|keep\s+up)\b', 'weight': 0.8, 'category': 'encouragement'},
        ]
```

### General Negative Words Database

```python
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
            r'\b(this|that|the|it)\s+is\s+(poor|bad|disappointing)',
            r'\b(poor|bad|disappointing)\s+(quality|content|post|video|picture|image)',
            r'\b(the|this|that)\s+(poor|bad)\s+',
        ]
        
        # Context patterns that indicate personal attack (IS cyberbullying)
        self.personal_attack_patterns = [
            r'\b(you|your|you\'re|youre|u|ur)\s+(are|r|have|got)\s+(poor|bad)',
            r'\b(you|your|you\'re|youre|u|ur)\s+(poor|bad)',
            r'\b(poor|bad)\s+(person|human|individual|user)',
        ]
    
    def is_general_negative_word(self, word: str) -> bool:
        """Check if word is a general negative word requiring context analysis"""
        return word.lower() in self.general_negative
    
    def get_context_classification(self, text: str, word: str) -> str:
        """Classify context as 'personal_attack', 'content_criticism', or 'ambiguous'"""
        pass
```

## Context-Aware Classification Logic

### General Negative Word Processing Flow

1. **Detection Phase**
   - Identify if text contains general negative words (poor, bad, etc.)
   - If no general negative words found, proceed with standard toxicity detection
   - If found, trigger context analysis

2. **Context Analysis Phase**
   - Extract surrounding words and sentence structure
   - Check for personal pronouns (you, your) near negative word
   - Check for content indicators (this, that, the post, the video)
   - Analyze sentence structure and intent

3. **Classification Decision**
   - **Content Criticism**: "This is poor quality" → Clean (not cyberbullying)
   - **Personal Attack**: "You are poor" or "Your work is bad" → Low toxicity
   - **Ambiguous**: Apply conservative classification (low toxicity)

### Context Analysis Rules

```python
class ContextClassificationRules:
    """Rules for classifying general negative words based on context"""
    
    def classify_negative_word_context(self, text: str, negative_word: str) -> dict:
        """
        Returns classification based on context:
        - 'clean': Content criticism, not cyberbullying
        - 'low_toxicity': Personal attack with general negative word
        - 'ambiguous': Unclear context, apply conservative classification
        """
        
        # Rule 1: Content criticism patterns (NOT cyberbullying)
        content_patterns = [
            r'\b(this|that|the|it)\s+is\s+' + negative_word,
            r'\b' + negative_word + r'\s+(quality|content|post|video|picture)',
        ]
        
        # Rule 2: Personal attack patterns (IS cyberbullying - low level)
        personal_patterns = [
            r'\b(you|your|you\'re|u|ur)\s+(are|r|have|got)?\s*' + negative_word,
            r'\b' + negative_word + r'\s+(person|human|user)',
        ]
        
        # Rule 3: Standalone negative words without clear target (ambiguous)
        # Apply conservative classification
        
        pass
```

## Error Handling

### Classification Confidence Thresholds

- **High Confidence (>0.9)**: Direct classification without additional checks
- **Medium Confidence (0.7-0.9)**: Ensemble voting with multiple models
- **Low Confidence (<0.7)**: Conservative classification (default to toxic if uncertain)

### Fallback Mechanisms

1. **Primary Model Failure**: Switch to ensemble of backup models
2. **All Models Unavailable**: Use advanced keyword analysis
3. **Keyword Engine Failure**: Use basic pattern matching
4. **Complete System Failure**: Default to blocking (classify as toxic)

### Error Recovery

```python
class SentimentAnalysisErrorHandler:
    def handle_model_failure(self, text: str) -> SentimentResult:
        """Handle AI model failures gracefully"""
        try:
            return self.keyword_engine.analyze_keywords(text)
        except Exception:
            return self.emergency_classification(text)
    
    def emergency_classification(self, text: str) -> SentimentResult:
        """Last resort classification using basic rules"""
        # Conservative approach - err on side of caution
        pass
```

## Testing Strategy

### Accuracy Testing

1. **Toxic Content Detection**
   - Test with explicit toxic language
   - Test with coded/masked toxic content
   - Test with subtle toxic patterns
   - Verify 100% recall on known toxic samples

2. **Positive Content Recognition**
   - Test with clear positive expressions
   - Test with informal positive language
   - Test with constructive feedback
   - Minimize false positive toxic classifications

3. **Edge Case Testing**
   - Sarcastic comments
   - Mixed sentiment content
   - Very short comments
   - Comments with typos/misspellings

### Performance Testing

1. **Speed Requirements**
   - Classification within 2 seconds
   - Batch processing capabilities
   - Memory usage optimization

2. **Consistency Testing**
   - Identical results for identical inputs
   - Stable performance under load
   - Consistent accuracy across time

### Integration Testing

1. **Comment System Integration**
   - Real-time classification during comment submission
   - Reputation score updates
   - Comment blocking functionality

2. **Database Integration**
   - Proper storage of classification results
   - Audit trail maintenance
   - Performance with large datasets

## Implementation Approach

### Phase 1: Enhanced Model Training

1. **Dataset Preparation**
   - Curate high-quality toxic/positive examples
   - Balance dataset for optimal training
   - Include edge cases and coded language

2. **Model Architecture Enhancement**
   - Implement bidirectional LSTM with attention
   - Add ensemble voting mechanism
   - Optimize for accuracy over speed

### Phase 2: Advanced Keyword Engine

1. **Pattern Database Expansion**
   - Comprehensive toxic pattern collection
   - Character substitution detection
   - Context-aware matching rules

2. **Dynamic Learning System**
   - Pattern adaptation based on new examples
   - Confidence scoring for keyword matches
   - Integration with AI model results

### Phase 3: Integration and Optimization

1. **Multi-Layer Integration**
   - Combine AI models with keyword analysis
   - Implement confidence-based decision making
   - Add comprehensive logging and monitoring

2. **Performance Optimization**
   - Caching for repeated classifications
   - Batch processing optimization
   - Memory usage minimization

## Monitoring and Maintenance

### Classification Metrics

- **Accuracy Rate**: Percentage of correct classifications
- **False Positive Rate**: Positive content incorrectly classified as toxic
- **False Negative Rate**: Toxic content missed by the system
- **Processing Time**: Average time per classification
- **Confidence Distribution**: Distribution of confidence scores

### Continuous Improvement

1. **Pattern Updates**
   - Regular updates to toxic/positive patterns
   - Integration of new slang and coded language
   - Community feedback integration

2. **Model Retraining**
   - Periodic retraining with new data
   - Performance monitoring and alerting
   - A/B testing for model improvements

This design ensures exact detection of toxic and positive comments through multiple layers of analysis, comprehensive pattern recognition, and robust fallback mechanisms.