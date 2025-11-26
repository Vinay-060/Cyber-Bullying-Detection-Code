# Design Document

## Overview

The Instagram-like webapp will be built using Flask (Python) for the backend API, SQLite for database storage, and HTML/CSS/JavaScript for the frontend. The core feature is an LSTM model trained on multiple toxicity datasets to analyze user comments and dynamically adjust reputation scores.

## Architecture

```
Frontend (HTML/CSS/JS) 
    ↓ HTTP Requests
Backend (Flask API)
    ↓ Database Operations
SQLite Database
    ↓ ML Processing
LSTM Model (TensorFlow/Keras)
```

### Technology Stack
- **Backend**: Flask (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **ML Framework**: TensorFlow/Keras for LSTM model
- **Frontend**: HTML, CSS, JavaScript
- **Authentication**: Flask-Login
- **File Upload**: Flask-Upload for images

## Components and Interfaces

### 1. LSTM Model Component
- **Purpose**: Analyze comment sentiment/toxicity
- **Input**: Text string (comment)
- **Output**: Toxicity score (0-1) and sentiment classification
- **Training Data**: All provided CSV datasets
- **Target Accuracy**: >97%

### 2. Authentication System
- **Routes**: `/signup`, `/login`, `/logout`
- **Features**: Password hashing, session management
- **Security**: CSRF protection, input validation

### 3. User Management
- **Profile Management**: View/edit profiles
- **Reputation System**: Dynamic score calculation
- **Initial Score**: 10.0/10.0 for new users

### 4. Post System
- **Features**: Create posts, image upload, view feed
- **Routes**: `/create_post`, `/feed`, `/profile/<username>`

### 5. Comment System
- **Features**: Add comments, real-time analysis
- **Integration**: LSTM model for sentiment analysis
- **Reputation Impact**: Immediate score updates

## Data Models

### User Model
```python
class User:
    id: Integer (Primary Key)
    username: String (Unique)
    email: String (Unique)
    password_hash: String
    reputation_score: Float (default=10.0)
    created_at: DateTime
    posts: Relationship to Post
    comments: Relationship to Comment
```

### Post Model
```python
class Post:
    id: Integer (Primary Key)
    user_id: Integer (Foreign Key)
    content: Text
    image_path: String (Optional)
    created_at: DateTime
    comments: Relationship to Comment
```

### Comment Model
```python
class Comment:
    id: Integer (Primary Key)
    user_id: Integer (Foreign Key)
    post_id: Integer (Foreign Key)
    content: Text
    toxicity_score: Float
    sentiment: String
    created_at: DateTime
```

## LSTM Model Design

### Data Preprocessing
1. Combine all CSV datasets into unified training set
2. Text cleaning: lowercase, remove special characters
3. Tokenization and sequence padding
4. Train/validation split (80/20)

### Model Architecture
```python
model = Sequential([
    Embedding(vocab_size, 128, input_length=max_length),
    LSTM(64, dropout=0.5, recurrent_dropout=0.5),
    Dense(32, activation='relu'),
    Dropout(0.5),
    Dense(1, activation='sigmoid')  # Binary classification
])
```

### Reputation Scoring Algorithm
```python
def update_reputation(current_score, toxicity_score):
    if toxicity_score > 0.7:  # High toxicity
        penalty = min(1.0, toxicity_score * 2)
        new_score = max(0.0, current_score - penalty)
    elif toxicity_score < 0.3:  # Low toxicity (positive)
        bonus = min(0.5, (1 - toxicity_score) * 0.5)
        new_score = min(10.0, current_score + bonus)
    else:  # Neutral
        new_score = current_score
    return round(new_score, 1)
```

## Error Handling

### Model Errors
- Fallback to neutral sentiment if model fails
- Logging for model prediction errors
- Graceful degradation without blocking comments

### Database Errors
- Transaction rollbacks for failed operations
- Connection retry logic
- Data validation before database operations

### User Input Validation
- XSS prevention for comments and posts
- File type validation for image uploads
- Rate limiting for comment submissions

## Testing Strategy

### Unit Tests
- Model accuracy validation (>97% requirement)
- Reputation calculation logic
- Database operations
- Authentication functions

### Integration Tests
- End-to-end comment flow with reputation update
- User registration and login flow
- Post creation and display

### Performance Tests
- Model inference speed (<100ms per comment)
- Database query optimization
- Concurrent user handling