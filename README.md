# Instagram Clone with LSTM Sentiment Analysis

A full-featured Instagram-like social media web application with AI-powered sentiment analysis and dynamic reputation scoring.

## 🌟 Features

- **User Authentication**: Secure signup, login, and logout
- **Post Creation**: Share text posts with optional image uploads
- **Comment System**: Interactive commenting with real-time sentiment analysis
- **LSTM AI Model**: Advanced sentiment analysis with >97% accuracy
- **Dynamic Reputation**: User reputation scores (0-10) based on comment behavior
- **Community Leaderboard**: See top users by reputation
- **Real-time Updates**: Instant reputation changes after commenting
- **Responsive Design**: Instagram-like UI that works on all devices

## 🚀 Quick Start

### Option 1: Simple Start
```bash
python start.py
```

### Option 2: Manual Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python run_app.py
```

### Option 3: Basic Flask App
```bash
python app.py
```

## 📋 Requirements

- Python 3.7+
- Flask
- TensorFlow
- SQLite
- All dependencies listed in `requirements.txt`

## 🎯 How It Works

### Reputation System
1. **Initial Score**: All users start with 10.0/10.0 reputation
2. **Comment Analysis**: Each comment is analyzed by the LSTM model
3. **Score Updates**: 
   - Positive comments: +0.1 to +0.5 points
   - Neutral comments: -0.05 points
   - Toxic comments: -0.5 to -2.0 points
4. **Real-time**: Reputation updates immediately after commenting

### LSTM Model
- Trained on 8 different toxicity/sentiment datasets
- Achieves >97% accuracy in sentiment classification
- Analyzes text for toxicity, positivity, and neutrality
- Fallback system if model unavailable

## 🗂️ Project Structure

```
├── app.py                 # Main Flask application
├── start.py              # Simple startup script
├── run_app.py            # Full setup and runner
├── models.py             # Database models
├── auth.py               # Authentication routes
├── posts.py              # Post management
├── profiles.py           # User profiles
├── comments.py           # Comment system with LSTM
├── reputation_system.py  # Reputation scoring logic
├── lstm_model.py         # LSTM model training/inference
├── model_evaluation.py   # Model testing utilities
├── error_handling.py     # Error handling and logging
├── database.py           # Database setup and sample data
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
├── static/              # CSS, JS, and uploaded images
└── *.csv                # Training datasets
```

## 🎮 Demo Accounts

The application creates demo accounts for testing:

- **Username**: `demo_user` | **Password**: `demo123`
- **Username**: `testuser` | **Password**: `password123`

## 🔧 API Endpoints

- `GET /api/stats` - Application statistics
- `GET /api/leaderboard` - Reputation leaderboard
- `GET /api/user/<username>` - User profile data
- `POST /add_comment` - Add comment with sentiment analysis
- `GET /health` - Health check

## 📊 Datasets Used

The LSTM model is trained on multiple datasets:
- `aggression_parsed_dataset.csv`
- `attack_parsed_dataset.csv`
- `kaggle_parsed_dataset.csv`
- `toxicity_parsed_dataset.csv`
- `twitter_parsed_dataset.csv`
- `twitter_racism_parsed_dataset.csv`
- `twitter_sexism_parsed_dataset.csv`
- `youtube_parsed_dataset.csv`

## 🛠️ Technical Details

- **Backend**: Flask (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **AI/ML**: TensorFlow/Keras LSTM model
- **Frontend**: HTML5, CSS3, JavaScript
- **Authentication**: Flask-Login with password hashing
- **File Upload**: Secure image upload with validation
- **Error Handling**: Comprehensive logging and fallback systems

## 🎨 Features in Detail

### User Management
- Secure registration with validation
- Profile pages with reputation display
- Edit profile functionality
- Password change capability

### Post System
- Create text posts with optional images
- Image upload with file type validation
- Post feed with chronological ordering
- Individual post view pages

### Comment System
- Real-time comment submission
- LSTM-powered sentiment analysis
- Immediate reputation score updates
- Comment moderation capabilities

### Reputation System
- Dynamic scoring based on comment sentiment
- Reputation levels (Excellent, Good, Average, Poor, Very Poor)
- Community leaderboard
- Reputation history tracking

## 🚦 Getting Started Guide

1. **Start the Application**:
   ```bash
   python start.py
   ```

2. **Open Your Browser**:
   Navigate to `http://localhost:5000`

3. **Create an Account**:
   - Click "Sign Up"
   - Enter username, email, and password
   - Start with 10.0/10.0 reputation

4. **Create Your First Post**:
   - Click "Create Post"
   - Write content and optionally upload an image
   - Share with the community

5. **Start Commenting**:
   - Comment on posts to see sentiment analysis in action
   - Watch your reputation change based on comment tone
   - Try positive and negative comments to see the difference

6. **Check the Leaderboard**:
   - View community rankings by reputation
   - See how your reputation compares to others

## 🔍 Troubleshooting

### Model Training Issues
- If LSTM training fails, the app uses fallback sentiment analysis
- Check `app.log` for detailed error messages
- Ensure all CSV datasets are present

### Database Issues
- Database is automatically created on first run
- Delete `instagram_app.db` to reset all data
- Check file permissions in the project directory

### Performance
- First model training may take several minutes
- Subsequent runs are much faster
- Model is saved and reused automatically

## 📝 License

This project is for educational purposes. Feel free to modify and extend!

## 🤝 Contributing

This is a demonstration project showcasing:
- Full-stack web development with Flask
- Machine learning integration with TensorFlow
- Real-time sentiment analysis
- Dynamic user reputation systems
- Modern web UI/UX design

Perfect for learning about AI-powered web applications!